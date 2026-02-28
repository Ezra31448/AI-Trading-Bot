CREATE TABLE IF NOT EXISTS trades (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at_utc TEXT NOT NULL,
  symbol TEXT NOT NULL,
  side TEXT NOT NULL,
  entry_price REAL NOT NULL,
  stop_loss REAL,
  take_profit REAL,
  volume REAL,
  risk_amount REAL,
  rr_ratio REAL,
  status TEXT,
  close_price REAL,
  close_at_utc TEXT,
  pnl REAL,
  ai_model TEXT,
  ai_confidence REAL,
  ai_reason TEXT
);

CREATE TABLE IF NOT EXISTS account_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  recorded_at_utc TEXT NOT NULL,
  balance REAL NOT NULL,
  equity REAL,
  used_margin REAL
);

CREATE TABLE IF NOT EXISTS ai_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts_utc TEXT NOT NULL,
  model TEXT,
  input_json TEXT,
  output_json TEXT,
  reason_text TEXT
);

CREATE TABLE IF NOT EXISTS system_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts_utc TEXT NOT NULL,
  level TEXT,
  message TEXT
);