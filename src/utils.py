import logging
from datetime import datetime
import pytz

def get_utc_iso():
    return datetime.utcnow().isoformat()

def setup_logger():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    return logging.getLogger("ai-scalper")