"""
Application configuration for StockPilot AI.

IMPORTANT: This application is a SIMULATED PAPER TRADING system only.
It never connects to a real brokerage, never places real orders, and
never handles real money. All prices, news, and signals are generated
locally for demonstration purposes.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load a local .env file if present (see .env.example for supported keys).
load_dotenv(Path(__file__).parent / ".env")

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")

    app_name: str = "StockPilot AI"
    environment: str = os.environ.get("ENVIRONMENT", "development")

    # Networking. PORT is injected by the Replit workflow at runtime.
    port: int = int(os.environ.get("PORT", "8080"))
    host: str = "0.0.0.0"

    # Storage
    database_path: str = os.environ.get(
        "DATABASE_PATH", str(BASE_DIR / "data" / "stockpilot.db")
    )

    # Paper trading account
    starting_balance: float = float(os.environ.get("STARTING_BALANCE", "100000"))

    # Universe of symbols monitored on startup
    monitored_symbols: list[str] = os.environ.get(
        "MONITORED_SYMBOLS", "AAPL,MSFT,NVDA,SPY,QQQ"
    ).split(",")

    # Background job cadence (seconds)
    market_data_interval_seconds: int = int(
        os.environ.get("MARKET_DATA_INTERVAL_SECONDS", "8")
    )
    news_interval_seconds: int = int(os.environ.get("NEWS_INTERVAL_SECONDS", "45"))
    signal_interval_seconds: int = int(
        os.environ.get("SIGNAL_INTERVAL_SECONDS", "20")
    )

    # Risk management limits enforced on every simulated order
    max_position_pct_of_equity: float = float(
        os.environ.get("MAX_POSITION_PCT_OF_EQUITY", "0.20")
    )
    max_order_value: float = float(os.environ.get("MAX_ORDER_VALUE", "20000"))
    max_open_positions: int = int(os.environ.get("MAX_OPEN_POSITIONS", "5"))

    # CORS - the frontend is served from the same Replit project through the
    # shared proxy, but we keep this permissive for local development.
    cors_allow_origins: list[str] = ["*"]


settings = Settings()

# Safety constants surfaced directly to the frontend so the UI cannot drift
# from the backend's compliance posture.
DISCLAIMER = (
    "Simulated paper trading only. No real brokerage is connected and no "
    "real orders are ever placed. Predicted confidence values are model "
    "estimates, not guarantees of future performance. Historical accuracy "
    "reflects only past simulated signals and does not guarantee future "
    "results."
)
