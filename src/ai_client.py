import os
import time
import json
import requests

class AIClient:
    def __init__(self, cfg):
        self.cfg = cfg
        self.model_pref = cfg.get("default_ai_model", "both")
        self.deepseek_key = cfg['env'].get('DEEPSEEK_API_KEY')
        self.glm47_key = cfg['env'].get('GLM47_API_KEY')

    def get_signal(self, input_json):
        """
        Returns: dict { signal: "BUY"/"SELL"/"HOLD", confidence: float, reason: str, suggested_entry: float|None }
        This is a stub: call real API endpoints in production; here we return HOLD to be safe.
        """
        # If both configured, you may call both APIs and reconcile
        # For starter, return HOLD (no trade). Implement actual calls per provider docs.
        return {
            "signal": "HOLD",
            "confidence": 0.0,
            "reason": "stub-mode: no action"
        }

    # Example small helper to call an HTTP API (not used in stub)
    def call_http_api(self, url, api_key, payload):
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        r = requests.post(url, headers=headers, json=payload, timeout=10)
        return r.json()