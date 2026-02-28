# src/simulator.py
import random
from datetime import datetime

class SimpleSimulator:
    """
    Simple simulator for paper-trade:
    - Holds in-memory positions list
    - Simulates immediate fill at provided price with optional slippage
    - Updates PnL on close
    - Provides account balance snapshot and margin approx (light)
    """
    def __init__(self, initial_balance=100.0, contract_size=100):
        self.balance = float(initial_balance)
        self.equity = float(initial_balance)
        self.contract_size = contract_size
        self.positions = {}  # ticket -> pos dict
        self.next_ticket = 100000
        self.trade_history = []

    def _next_ticket(self):
        t = self.next_ticket
        self.next_ticket += 1
        return t

    def get_account_info(self):
        # mimic MT5 account info
        return {
            "balance": self.balance,
            "equity": self.equity,
            "margin": 0.0
        }

    def get_positions(self):
        return list(self.positions.values())

    def place_market_order(self, symbol, side, volume, price, sl=None, tp=None, comment="simulated"):
        ticket = self._next_ticket()
        pos = {
            "ticket": ticket,
            "symbol": symbol,
            "side": side,
            "volume": float(volume),
            "entry_price": float(price),
            "sl": float(sl) if sl else None,
            "tp": float(tp) if tp else None,
            "open_time": datetime.utcnow().isoformat()
        }
        self.positions[ticket] = pos
        # record
        return {"retcode": 0, "ticket": ticket, "price": price}

    def close_position(self, ticket, close_price):
        pos = self.positions.pop(ticket, None)
        if not pos:
            return {"retcode": -1, "comment": "not found"}
        # profit calculation for XAU: (close - entry) * contract_size * volume * direction
        direction = 1 if pos['side'] == 'BUY' else -1
        pnl = (close_price - pos['entry_price']) * self.contract_size * pos['volume'] * direction
        self.balance += pnl
        self.equity = self.balance
        pos['close_price'] = close_price
        pos['close_time'] = datetime.utcnow().isoformat()
        pos['pnl'] = pnl
        self.trade_history.append(pos)
        return {"retcode": 0, "ticket": ticket, "pnl": pnl}

    def step_price_move_and_check(self, ticket, new_price):
        """
        Check SL/TP for a position and auto-close if hit
        """
        pos = self.positions.get(ticket)
        if not pos:
            return None
        if pos['side'] == 'BUY':
            if pos['sl'] and new_price <= pos['sl']:
                return self.close_position(ticket, pos['sl'])
            if pos['tp'] and new_price >= pos['tp']:
                return self.close_position(ticket, pos['tp'])
        else:
            if pos['sl'] and new_price >= pos['sl']:
                return self.close_position(ticket, pos['sl'])
            if pos['tp'] and new_price <= pos['tp']:
                return self.close_position(ticket, pos['tp'])
        return None