# src/order_manager.py
import time
from datetime import datetime
from db import record_trade, log_event
from risk import compute_lot_from_risk
from utils import get_utc_iso
from mt5_client import get_tick, send_market_order, get_account_info
# simulator injected when in simulate mode

def get_spread_points_from_tick(tick):
    # MT5 tick has ask and bid; compute spread in "points" as integer of (ask-bid)/point_size
    # For simplicity, return (ask-bid) * 100 (e.g., 0.30 USD -> 30 points)
    try:
        spread = abs(tick.ask - tick.bid)
        points = int(round(spread * 100))  # since 1 point = 0.01 USD on XAU assumption here
        return points
    except Exception:
        return 99999

class OrderManager:
    def __init__(self, cfg, mt5=None, simulator=None):
        self.cfg = cfg
        self.mt5 = mt5
        self.simulator = simulator
        self.symbol = cfg['symbol']
        self.max_open = cfg['concurrency']['max_open_trades']
        self.spread_threshold = cfg['market_filters']['spread_threshold_points']
        self.rr_ratio = cfg['rr']['ratio']
        self.min_lot = cfg['lot']['min_lot']
        self.lot_step = cfg['lot']['lot_step']
        self.max_lot = cfg['lot']['max_lot']
        # track open simulated tickets -> map to DB if needed
        self.open_tickets = set()

    def can_open_more(self):
        if self.simulator:
            return len(self.simulator.get_positions()) < self.max_open
        else:
            positions = self.mt5.get_positions()
            return len(positions) < self.max_open

    def evaluate_and_place(self, signal_dict, account_balance):
        """
        signal_dict: {signal: "BUY"/"SELL"/"HOLD", confidence: float, reason: str, suggested_entry: float|None}
        account_balance: current balance (USD)
        """
        sig = signal_dict.get('signal', 'HOLD')
        if sig not in ("BUY", "SELL"):
            log_event("INFO", f"No trade signal ({sig})")
            return None

        # check open count
        if not self.can_open_more():
            log_event("INFO", "Max open trades reached, skipping new entry")
            return None

        # get tick and spread check
        if self.simulator:
            # for simulate mode we need a price provider; here we assume entry given by signal or last known
            tick_price = signal_dict.get('suggested_entry') or 0.0
            class DummyTick: pass
            tick = DummyTick()
            tick.ask = tick_price
            tick.bid = tick_price
            spread_points = 0
        else:
            tick = get_tick(self.symbol)
            if not tick:
                log_event("ERROR", "No tick available")
                return None
            spread_points = get_spread_points_from_tick(tick)
        if spread_points > self.spread_threshold:
            log_event("INFO", f"Spread too wide ({spread_points} > {self.spread_threshold}), skipping")
            return None

        # Determine entry price — for market order use current tick price
        entry_price = tick.ask if sig == "BUY" else tick.bid

        # Determine SL using deterministic rule: use ATR-based or fixed distance.
        # For starter: use a simple fixed sl_distance = 0.5 USD or derive from volatility if available.
        # You should replace with ATR-based logic later.
        sl_distance = 0.5  # USD default SL distance (example). You can change to ATR-based.
        stop_price = entry_price - sl_distance if sig == "BUY" else entry_price + sl_distance

        # Compute lot from risk
        lot = compute_lot_from_risk(account_balance, self.cfg['risk']['percent_per_trade'],
                                    entry_price, stop_price,
                                    contract_size=self.cfg['contract_size'],
                                    min_lot=self.min_lot, lot_step=self.lot_step, max_lot=self.max_lot)
        if lot < self.min_lot:
            log_event("INFO", f"Computed lot ({lot}) < min_lot; skipping trade")
            return None

        # Compute TP from RR ratio
        tp_distance = sl_distance * self.rr_ratio
        take_price = entry_price + tp_distance if sig == "BUY" else entry_price - tp_distance

        # risk_amount for DB
        risk_amount = account_balance * self.cfg['risk']['percent_per_trade']

        trade_record = {
            "symbol": self.symbol,
            "side": sig,
            "entry_price": float(entry_price),
            "stop_loss": float(stop_price),
            "take_profit": float(take_price),
            "volume": float(lot),
            "risk_amount": float(risk_amount),
            "rr_ratio": float(self.rr_ratio),
            "status": "PENDING",
            "ai_model": signal_dict.get('model'),
            "ai_confidence": signal_dict.get('confidence'),
            "ai_reason": signal_dict.get('reason')
        }

        # Place order (simulate or real)
        if self.simulator:
            # place simulated market order (fills instantly at entry_price)
            res = self.simulator.place_market_order(self.symbol, sig, lot, price=entry_price, sl=stop_price, tp=take_price)
            if res.get('retcode') == 0:
                trade_record['status'] = 'OPEN'
                trade_record['volume'] = lot
                trade_record['entry_price'] = entry_price
                record_trade(trade_record)
                self.open_tickets.add(res['ticket'])
                log_event("INFO", f"Simulated order placed ticket={res['ticket']} {sig} {lot}@{entry_price}")
                return res
            else:
                log_event("ERROR", f"Simulated order failed: {res}")
                return res
        else:
            res = send_market_order(self.symbol, sig, lot, sl=stop_price, tp=take_price,
                                    deviation=self.cfg['market_filters']['slippage_deviation_points'])
            # parse result retcode
            if isinstance(res, dict):
                # MT5 returns retcode 10009/10004 etc for failures; success usually retcode == 10009? check docs
                # We'll assume 'retcode' key exists in dict
                rc = res.get('retcode', None)
                if rc == 10009 or rc == 0 or res.get('comment','').lower().find('done')!=-1:
                    # success — MT5's success codes vary by terminal; log raw result
                    trade_record['status'] = 'OPEN'
                    record_trade(trade_record)
                    log_event("INFO", f"Order sent to MT5: {res}")
                    return res
                else:
                    log_event("ERROR", f"MT5 order_send returned error: {res}")
                    return res
            else:
                log_event("ERROR", f"MT5 order_send unexpected result: {res}")
                return res