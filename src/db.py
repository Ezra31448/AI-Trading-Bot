import sqlite3
import os
from datetime import datetime, timezone

DB_PATH = os.getenv("BOT_DB_PATH", "bot.db")
MIGRATION_FILE = os.path.join(os.path.dirname(__file__), "..", "migrations", "init_sqlite.sql")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # load migration SQL
    with open(MIGRATION_FILE, "r", encoding="utf-8") as f:
        sql = f.read()
    c.executescript(sql)
    conn.commit()
    conn.close()

def record_trade(trade):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
      INSERT INTO trades (created_at_utc, symbol, side, entry_price, stop_loss, take_profit, volume, risk_amount, rr_ratio, status, ai_model, ai_confidence, ai_reason)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        datetime.utcnow().isoformat(),
        trade['symbol'],
        trade['side'],
        trade['entry_price'],
        trade.get('stop_loss'),
        trade.get('take_profit'),
        trade.get('volume'),
        trade.get('risk_amount'),
        trade.get('rr_ratio'),
        trade.get('status','OPEN'),
        trade.get('ai_model'),
        trade.get('ai_confidence'),
        trade.get('ai_reason')
    ))
    conn.commit()
    conn.close()

def log_event(level, message):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO system_events (ts_utc, level, message) VALUES (?, ?, ?)",
              (datetime.utcnow().isoformat(), level, message))
    conn.commit()
    conn.close()