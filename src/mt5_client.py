# src/mt5_client.py
import MetaTrader5 as mt5
from datetime import datetime
import time

def init_mt5(terminal_path=None):
    """
    Initialize MT5. If terminal_path provided, mt5.initialize(terminal_path).
    Returns terminal_info or raises.
    """
    if terminal_path:
        ok = mt5.initialize(terminal_path)
    else:
        ok = mt5.initialize()
    if not ok:
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")
    return mt5.terminal_info()

def shutdown_mt5():
    try:
        mt5.shutdown()
    except Exception:
        pass

def get_tick(symbol):
    """
    Returns symbol_info_tick or None
    """
    return mt5.symbol_info_tick(symbol)

def get_account_info():
    info = mt5.account_info()
    return info._asdict() if info else None

def get_positions():
    res = mt5.positions_get()
    if res is None:
        return []
    return [p._asdict() for p in res]

def get_position_by_ticket(ticket):
    res = mt5.position_get(ticket=int(ticket))
    return res._asdict() if res else None

def close_position_by_ticket(ticket, deviation=5):
    pos = get_position_by_ticket(ticket)
    if not pos:
        return {"retcode": -1, "comment": "position not found"}
    symbol = pos['symbol']
    volume = pos['volume']
    side = "SELL" if pos['type'] == mt5.ORDER_TYPE_BUY else "BUY"  # reverse
    tick = get_tick(symbol)
    price = tick.bid if side == "SELL" else tick.ask
    order_type = mt5.ORDER_TYPE_SELL if side == "SELL" else mt5.ORDER_TYPE_BUY
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "position": int(ticket),
        "price": price,
        "deviation": int(deviation),
        "magic": int(pos.get('magic', 0)),
        "comment": "ai-scalper-close",
        "type_filling": mt5.ORDER_FILLING_IOC
    }
    result = mt5.order_send(request)
    # return as dict if possible
    try:
        return result._asdict()
    except Exception:
        return {"raw": result}

def send_market_order(symbol, side, volume, sl=None, tp=None, deviation=5, magic=123456):
    tick = get_tick(symbol)
    if not tick:
        return {"retcode": -1, "comment": "no tick"}
    price = tick.ask if side == "BUY" else tick.bid
    order_type = mt5.ORDER_TYPE_BUY if side == "BUY" else mt5.ORDER_TYPE_SELL
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": float(price),
        "sl": float(sl) if sl else 0.0,
        "tp": float(tp) if tp else 0.0,
        "deviation": int(deviation),
        "magic": int(magic),
        "comment": "ai-scalper",
        "type_filling": mt5.ORDER_FILLING_IOC
    }
    result = mt5.order_send(request)
    try:
        return result._asdict()
    except Exception:
        # fallback: result might be tuple-like
        return {"raw": result}