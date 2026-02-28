import yaml
import os
from dotenv import load_dotenv

load_dotenv()  # loads .env

def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    # Merge env vars if needed
    cfg['env'] = {
        'DEEPSEEK_API_KEY': os.getenv('DEEPSEEK_API_KEY'),
        'GLM47_API_KEY': os.getenv('GLM47_API_KEY'),
        'MT5_ACCOUNT_LOGIN': os.getenv('MT5_ACCOUNT_LOGIN'),
        'MT5_ACCOUNT_PASSWORD': os.getenv('MT5_ACCOUNT_PASSWORD'),
        'MT5_ACCOUNT_SERVER': os.getenv('MT5_ACCOUNT_SERVER'),
    }
    return cfg