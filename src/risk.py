import math

def compute_lot_from_risk(account_balance, risk_pct, entry_price, stop_price, contract_size=100, min_lot=0.01, lot_step=0.01, max_lot=5.0):
    """
    account_balance: USD
    risk_pct: e.g., 0.015
    entry_price/stop_price in same units as symbol price
    contract_size: 100 (1 lot = 100 oz)
    Returns quantized lot
    """
    risk_amount = account_balance * risk_pct
    stop_distance = abs(entry_price - stop_price)
    if stop_distance <= 0:
        return 0.0
    pip_value_per_lot = contract_size  # $1 move = contract_size USD per lot for XAU
    raw_lots = risk_amount / (stop_distance * pip_value_per_lot)
    quant = math.floor(raw_lots / lot_step) * lot_step
    lots = max(min_lot, quant) if quant > 0 else min_lot
    lots = min(lots, max_lot)
    # round to 2 decimals (since lot_step=0.01)
    return round(lots, 2)