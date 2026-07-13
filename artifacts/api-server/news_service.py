"""
FAKE news sentiment generator.

No real news API is called. Headlines are assembled from templates purely
to exercise the "news sentiment" surface of the dashboard.
"""

from __future__ import annotations

import random
from datetime import datetime, timezone

from config import settings
from database import execute, fetch_all, set_state

_SOURCES = ["MarketPulse Wire", "Ticker Daily", "StreetSignal", "Quiet Analyst"]

_TEMPLATES: list[tuple[str, str, float]] = [
    ("{symbol} shares climb after analyst day optimism", "positive", 0.6),
    ("{symbol} beats quiet expectations in sector checkup", "positive", 0.4),
    ("Investors shrug as {symbol} trades in a tight range", "neutral", 0.0),
    ("{symbol} holds steady ahead of upcoming earnings window", "neutral", 0.05),
    ("{symbol} slips as broader sector rotation weighs on shares", "negative", -0.4),
    ("Some caution emerges around {symbol} valuation, analysts say", "negative", -0.3),
    ("{symbol} sees renewed interest from momentum traders", "positive", 0.5),
    ("{symbol} volatility ticks up amid mixed macro signals", "neutral", -0.05),
]

_MAX_NEWS_ROWS = 60


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def refresh_news() -> None:
    """Generate 1-2 fake news items for random monitored symbols."""
    symbols = random.sample(
        settings.monitored_symbols, k=min(2, len(settings.monitored_symbols))
    )
    for symbol in symbols:
        headline_template, sentiment, base_score = random.choice(_TEMPLATES)
        headline = headline_template.format(symbol=symbol)
        score = round(max(-1.0, min(1.0, base_score + random.uniform(-0.15, 0.15))), 2)
        summary = (
            f"Simulated news item for {symbol} generated for demo purposes. "
            f"This does not reflect real reporting or real market events."
        )
        execute(
            "INSERT INTO news (symbol, headline, summary, source, sentiment, "
            "sentiment_score, published_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                symbol,
                headline,
                summary,
                random.choice(_SOURCES),
                sentiment,
                score,
                _now_iso(),
            ),
        )

    # Keep the table small.
    rows = fetch_all("SELECT id FROM news ORDER BY id DESC")
    if len(rows) > _MAX_NEWS_ROWS:
        stale_ids = [row["id"] for row in rows[_MAX_NEWS_ROWS:]]
        placeholders = ",".join("?" for _ in stale_ids)
        execute(f"DELETE FROM news WHERE id IN ({placeholders})", tuple(stale_ids))

    set_state("news_updated_at", _now_iso())


def get_recent_news(limit: int = 25) -> list[dict]:
    rows = fetch_all(
        "SELECT * FROM news ORDER BY published_at DESC, id DESC LIMIT ?", (limit,)
    )
    return [dict(row) for row in rows]
