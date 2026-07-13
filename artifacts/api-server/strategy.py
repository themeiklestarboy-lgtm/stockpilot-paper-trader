"""
Simulated trading strategy / signal generation.

This is a lightweight, deterministic-ish momentum heuristic used purely to
produce BUY / SELL / HOLD signals for the demo. It is NOT investment
advice and makes NO real predictions.

Two numbers matter and are kept strictly separate:

- `confidence`: a per-signal, model-estimated confidence score (0-1). This
  is generated at signal time and is always framed as an estimate.
- `historical_accuracy`: computed later, only from signals that have been
  resolved against subsequent (still simulated) price movement. It is a
  backward-looking, verified number and is NEVER copied from confidence.
"""

from __future__ import annotations

import random
import statistics
from datetime import datetime, timedelta, timezone

import market_data
from config import settings
from database import execute, fetch_all, fetch_one, set_state

STRATEGY_NAME = "Simulated Momentum Heuristic"
_RESOLVE_AFTER_SECONDS = 90


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _now_iso() -> str:
    return _now().isoformat()


def _decide(symbol: str) -> tuple[str, float, str]:
    """Return (action, confidence, rationale) from recent fake price history."""
    history = market_data.get_history(symbol)
    if len(history) < 5:
        return "HOLD", 0.5, "Not enough simulated price history yet."

    recent = history[-5:]
    short_avg = statistics.fmean(recent[-3:])
    long_avg = statistics.fmean(recent)
    momentum = (short_avg - long_avg) / long_avg if long_avg else 0.0

    # Add a little noise so signals don't feel robotic - this is a demo
    # heuristic, not a validated trading model.
    noise = random.uniform(-0.25, 0.25)
    score = momentum * 40 + noise

    if score > 0.18:
        action = "BUY"
        rationale = (
            f"Short-term average (${short_avg:.2f}) is running above the "
            f"recent average (${long_avg:.2f}) on simulated pricing."
        )
    elif score < -0.18:
        action = "SELL"
        rationale = (
            f"Short-term average (${short_avg:.2f}) has slipped below the "
            f"recent average (${long_avg:.2f}) on simulated pricing."
        )
    else:
        action = "HOLD"
        rationale = "Simulated price action is inside a neutral range."

    confidence = round(max(0.05, min(0.95, 0.5 + abs(score) / 2)), 2)
    return action, confidence, rationale


def generate_signals() -> None:
    for symbol in settings.monitored_symbols:
        action, confidence, rationale = _decide(symbol)
        price = market_data.get_price(symbol)
        generated_at = _now()
        resolve_after = generated_at + timedelta(seconds=_RESOLVE_AFTER_SECONDS)
        execute(
            "INSERT INTO signals (symbol, action, confidence, historical_accuracy, "
            "rationale, price_at_signal, generated_at, resolve_after, resolved, "
            "resolved_correct) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, NULL)",
            (
                symbol,
                action,
                confidence,
                get_strategy_performance_accuracy(),
                rationale,
                price,
                generated_at.isoformat(),
                resolve_after.isoformat(),
            ),
        )
    set_state("signals_updated_at", _now_iso())


def resolve_pending_signals() -> None:
    """Check signals whose resolution window has passed against the (fake)
    price movement that actually followed, and mark them correct/incorrect.
    This is what produces a verified historical_accuracy over time."""
    now = _now()
    pending = fetch_all(
        "SELECT * FROM signals WHERE resolved = 0 AND resolve_after <= ?",
        (now.isoformat(),),
    )
    for row in pending:
        current_price = market_data.get_price(row["symbol"])
        price_then = row["price_at_signal"]
        moved_up = current_price > price_then
        moved_down = current_price < price_then

        if row["action"] == "BUY":
            correct = moved_up
        elif row["action"] == "SELL":
            correct = moved_down
        else:  # HOLD is "correct" if price stayed roughly flat
            correct = abs(current_price - price_then) / price_then < 0.01

        execute(
            "UPDATE signals SET resolved = 1, resolved_correct = ? WHERE id = ?",
            (1 if correct else 0, row["id"]),
        )


def get_recent_signals(limit: int = 25) -> list[dict]:
    rows = fetch_all(
        "SELECT * FROM signals ORDER BY generated_at DESC, id DESC LIMIT ?", (limit,)
    )
    return [dict(row) for row in rows]


def get_strategy_performance_accuracy() -> float | None:
    row = fetch_one(
        "SELECT COUNT(*) AS total, SUM(resolved_correct) AS correct "
        "FROM signals WHERE resolved = 1"
    )
    if row is None or not row["total"]:
        return None
    return round((row["correct"] or 0) / row["total"], 3)


def get_strategy_performance() -> dict:
    total_row = fetch_one("SELECT COUNT(*) AS total FROM signals")
    resolved_row = fetch_one(
        "SELECT COUNT(*) AS resolved, SUM(resolved_correct) AS correct "
        "FROM signals WHERE resolved = 1"
    )
    total_signals = total_row["total"] if total_row else 0
    resolved = resolved_row["resolved"] if resolved_row else 0
    correct = (resolved_row["correct"] or 0) if resolved_row else 0

    accuracy = round(correct / resolved, 3) if resolved else None
    win_rate = accuracy  # in this simplified model, "win" == "correct direction"

    return {
        "strategy_name": STRATEGY_NAME,
        "total_signals_generated": total_signals or 0,
        "resolved_signals": resolved or 0,
        "historical_accuracy": accuracy,
        "win_rate": win_rate,
        "disclaimer": (
            "Historical accuracy reflects only resolved simulated signals "
            "from this demo strategy and is not a guarantee of future "
            "performance."
        ),
    }
