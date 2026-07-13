"""
FAKE market data generator.

There is no real market data feed here. Prices are seeded with plausible
starting values and then evolve with a small random walk on every refresh
tick, purely to make the dashboard feel alive during development.
"""

from __future__ import annotations

import random
from datetime import datetime, timezone

from config import settings
from database import set_state

_SEED_PRICES: dict[str, float] = {
    "AAPL": 214.50,
    "MSFT": 428.30,
    "NVDA": 138.20,
    "SPY": 561.80,
    "QQQ": 486.40,
}

# In-memory "live" prices and rolling history used by the strategy module.
_prices: dict[str, float] = {
    symbol: _SEED_PRICES.get(symbol, 100.0) for symbol in settings.monitored_symbols
}
_history: dict[str, list[float]] = {symbol: [price] for symbol, price in _prices.items()}
_last_updated: str | None = None

_MAX_HISTORY = 200


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def refresh_prices() -> None:
    """Advance every monitored symbol's fake price by a small random walk."""
    global _last_updated
    for symbol in settings.monitored_symbols:
        current = _prices.get(symbol, _SEED_PRICES.get(symbol, 100.0))
        drift = random.uniform(-0.006, 0.006)
        new_price = max(0.01, round(current * (1 + drift), 2))
        _prices[symbol] = new_price
        history = _history.setdefault(symbol, [])
        history.append(new_price)
        if len(history) > _MAX_HISTORY:
            del history[: len(history) - _MAX_HISTORY]
    _last_updated = _now_iso()
    set_state("market_data_updated_at", _last_updated)


def get_price(symbol: str) -> float:
    return _prices.get(symbol, _SEED_PRICES.get(symbol, 100.0))


def get_all_prices() -> dict[str, float]:
    return dict(_prices)


def get_history(symbol: str) -> list[float]:
    return list(_history.get(symbol, []))


def get_last_updated() -> str | None:
    return _last_updated
