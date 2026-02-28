# src/trailing.py
import time
from datetime import datetime

class TrailingManager:
    def __init__(self, mt5=None, simulator=None, cfg=None, logger=None):
        self.mt5 = mt5
        self.simulator = simulator
        self.cfg = cfg
        self.last_update_time = {}  # ticket -> timestamp
        self.last_sl = {}  # ticket -> last_sl
        self.logger = logger

    def _now(self):
        return time.time()

    def get_positions(self):
        if self.simulator:
            # simulator positions use different keys
            return self.simulator.get_positions()
        if self.mt5:
            return self.mt5.get_positions()
        return []

    def current_price_for_pos(self, pos):
        # uniform accessor: pos may be simulator dict or MT5 position dict
        if self.simulator:
            # in simulator we don't have market feed; user should call simulator.step_price_move_and_check externally
            return None
        # MT5 pos: type, symbol
        symbol = pos.get('symbol')
        tick = self.mt5.get_tick(symbol)
        if not tick:
            return None
        # For BUY use bid to measure current exit price? We'll use bid for BUY and ask for SELL to be conservative
        if pos.get('type') in (0, 'BUY'):  # mt5.ORDER_TYPE_BUY == 0
            return tick.bid
        else:
            return tick.ask

    def should_update(self, ticket):
        last = self.last_update_time.get(ticket, 0)
        return (self._now() - last) >= self.cfg['trailing']['min_update_interval_s']

    def update_sl_for_pos(self, pos):
        """
        pos: either simulator pos or MT5 pos. For MT5 pos, use fields: ticket/position, volume, entry, sl, side/type
        We'll follow activation ratio and trailing_step_usd
        """
        if self.simulator:
            # simulator will be handled by simulation loop externally
            return
        # MT5 pos structure:
        ticket = pos.get('ticket') or pos.get('position')
        entry = pos.get('price_open') or pos.get('entry_price')
        sl = pos.get('sl') or 0.0
        side = 'BUY' if pos.get('type') in (0, 'BUY') else 'SELL'
        current_price = self.current_price_for_pos(pos)
        if current_price is None:
            return
        sl_dist = abs(entry - sl) if sl else None
        if not sl_dist or sl_dist <= 0:
            return
        profit = (current_price - entry) if side == 'BUY' else (entry - current_price)
        if profit <= 0:
            return
        if profit < (self.cfg['trailing']['activation_ratio'] * sl_dist):
            return
        if not self.should_update(ticket):
            return
        last_sl = self.last_sl.get(ticket, sl)
        step = self.cfg['trailing']['trailing_step_usd']
        # compute candidate
        if side == 'BUY':
            candidate = current_price - step
            # ensure candidate > last_sl
            if candidate > last_sl + 1e-9:
                # modify on MT5
                try:
                    self.mt5.modify_position_sltp(ticket, new_sl=candidate)
                    self.last_update_time[ticket] = time.time()
                    self.last_sl[ticket] = candidate
                    if self.logger:
                        self.logger.info(f"Trailing: moved SL for {ticket} -> {candidate}")
                except Exception as e:
                    if self.logger:
                        self.logger.error(f"Trailing modify failed for {ticket}: {e}")
        else:
            candidate = current_price + step
            if candidate < last_sl - 1e-9:
                try:
                    self.mt5.modify_position_sltp(ticket, new_sl=candidate)
                    self.last_update_time[ticket] = time.time()
                    self.last_sl[ticket] = candidate
                    if self.logger:
                        self.logger.info(f"Trailing: moved SL for {ticket} -> {candidate}")
                except Exception as e:
                    if self.logger:
                        self.logger.error(f"Trailing modify failed for {ticket}: {e}")

    def run_once(self):
        positions = self.get_positions()
        for pos in positions:
            try:
                self.update_sl_for_pos(pos)
            except Exception as e:
                if self.logger:
                    self.logger.error(f"Error in trailing update: {e}")