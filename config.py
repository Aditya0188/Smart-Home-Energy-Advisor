"""
config.py
=========
Loads all environment variables from the .env file and exposes
a single `Config` object imported by the rest of the application.
"""

import os
from dotenv import load_dotenv

# Load .env from the same directory as this file
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


class Config:
    # ── Flask ──────────────────────────────────────────────
    SECRET_KEY         = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")
    DEBUG              = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    HOST               = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT               = int(os.getenv("FLASK_PORT", 5000))

    # ── IBM watsonx.ai ─────────────────────────────────────
    IBM_API_KEY        = os.getenv("IBM_API_KEY", "").strip()
    IBM_PROJECT_ID     = os.getenv("IBM_PROJECT_ID", "").strip()
    IBM_WATSONX_URL    = os.getenv("IBM_WATSONX_URL", "").strip()

    # ── Model Parameters ───────────────────────────────────
    MAX_TOKENS         = int(os.getenv("MAX_TOKENS", 1024))
    MODEL_TEMPERATURE  = float(os.getenv("MODEL_TEMPERATURE", 0.3))

    # ── Tariff / Billing ───────────────────────────────────
    TARIFF_RATE        = float(os.getenv("TARIFF_RATE_PER_KWH", 8.50))
    CURRENCY_SYMBOL    = os.getenv("CURRENCY_SYMBOL", "₹")
    CURRENCY_CODE      = os.getenv("CURRENCY_CODE", "INR")
    PEAK_MULTIPLIER    = float(os.getenv("PEAK_HOUR_MULTIPLIER", 1.5))
    OFF_PEAK_MULTIPLIER= float(os.getenv("OFF_PEAK_MULTIPLIER", 0.75))
    FIXED_CHARGE       = float(os.getenv("FIXED_MONTHLY_CHARGE", 100.0))

    # ── Session ────────────────────────────────────────────
    SESSION_TIMEOUT    = int(os.getenv("SESSION_TIMEOUT", 3600))
    SESSION_TYPE       = "filesystem"

    @classmethod
    def is_watsonx_configured(cls) -> bool:
        """Return True only when all three IBM credentials are non-empty."""
        return bool(cls.IBM_API_KEY and cls.IBM_PROJECT_ID and cls.IBM_WATSONX_URL)
