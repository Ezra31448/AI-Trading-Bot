# AI-Trading-Bot
AI XAU Scalper - Starter

1) การติดตั้ง (Windows)
- สร้าง virtualenv:
  python -m venv venv
  venv\Scripts\activate
- ติดตั้ง dependencies:
  pip install -r requirements.txt

2) เตรียม .env
- คัดลอก .env.example -> .env และใส่ API keys และ MT5 login (ถ้าใช้ส่งคำสั่งจริงไป MT5)

3) สร้าง DB
- Windows (sqlite3): sqlite3 bot.db < migrations/init_sqlite.sql
- หรือให้สคริปต์สร้างอัตโนมัติเมื่อรัน main.py

4) รัน bot (paper-trade default)
- python src\main.py

คำเตือน
- ตรวจสอบค่า min_lot/lot_step กับ EightCap ก่อน live
- อย่าใช้บัญชีจริงจนกว่าจะทดสอบเรียบร้อย