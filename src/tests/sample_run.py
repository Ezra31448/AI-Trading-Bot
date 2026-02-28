# src/tests/sample_run.py
import time
from config_loader import load_config
from db import init_db
from simulator import SimpleSimulator
from order_manager import OrderManager
from ai_client import AIClient

def fake_signal_buy():
    return {"signal": "BUY", "confidence": 0.8, "reason": "fake-buy", "suggested_entry": 2000.0, "model":"glm4.7"}

def main():
    cfg = load_config()
    init_db()
    sim = SimpleSimulator(initial_balance=100.0, contract_size=cfg['contract_size'])
    om = OrderManager(cfg, mt5=None, simulator=sim)

    # simulate one buy
    s = fake_signal_buy()
    account = sim.get_account_info()
    res = om.evaluate_and_place(s, account_balance=account['balance'])
    print("Place res:", res)
    # simulate price moves to hit TP
    # position ticket:
    tickets = [p['ticket'] for p in sim.get_positions()]
    if tickets:
        t = tickets[0]
        # move price up gradually to TP
        while True:
            pos = sim.positions[t]
            tp = pos['tp']
            current = pos['entry_price']
            current += 0.2
            r = sim.step_price_move_and_check(t, current)
            print("Price moved to", current, "step result:", r)
            if r:
                print("Position closed:", r)
                break
            time.sleep(0.1)

if __name__ == "__main__":
    main()