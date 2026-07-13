"""
Mock paper-trading broker.

This module simulates a brokerage account. It never connects to any real
brokerage API and never places real orders - every "fill" here is fake and
only affects the local SQLite database.
"""

from __future__ import annotations

from datetime import datetime, timezone

import market_data
from config import settings
from database import execute, fetch_all, fetch_one

BROKER_NAME = "StockPilot Mock Broker (Paper)"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def is_connected() -> bool:
    # The mock broker is always "connected" - there is nothing external to
    # reach. Surfaced explicitly so the frontend can show broker status.
    return True


def get_cash() -> float:
    row = fetch_one("SELECT cash FROM account WHERE id = 1")
    return row["cash"] if row else settings.starting_balance


def get_starting_balance() -> float:
    row = fetch_one("SELECT starting_balance FROM account WHERE id = 1")
    return row["starting_balance"] if row else settings.starting_balance


def get_positions() -> list[dict]:
    rows = fetch_all("SELECT * FROM positions WHERE quantity > 0 ORDER BY symbol")
    positions = []
    for row in rows:
        current_price = market_data.get_price(row["symbol"])
        market_value = round(row["quantity"] * current_price, 2)
        cost_basis = row["quantity"] * row["avg_entry_price"]
        unrealized_pnl = round(market_value - cost_basis, 2)
        unrealized_pnl_pct = (
            round(unrealized_pnl / cost_basis * 100, 2) if cost_basis else 0.0
        )
        positions.append(
            {
                "symbol": row["symbol"],
                "quantity": row["quantity"],
                "avg_entry_price": row["avg_entry_price"],
                "current_price": current_price,
                "market_value": market_value,
                "unrealized_pnl": unrealized_pnl,
                "unrealized_pnl_pct": unrealized_pnl_pct,
            }
        )
    return positions


def get_position(symbol: str) -> dict | None:
    row = fetch_one("SELECT * FROM positions WHERE symbol = ?", (symbol,))
    if row is None:
        return None
    return dict(row)


def get_account() -> dict:
    cash = get_cash()
    starting_balance = get_starting_balance()
    positions = get_positions()
    positions_market_value = round(sum(p["market_value"] for p in positions), 2)
    equity = round(cash + positions_market_value, 2)
    total_pnl = round(equity - starting_balance, 2)
    total_pnl_pct = (
        round(total_pnl / starting_balance * 100, 2) if starting_balance else 0.0
    )
    return {
        "starting_balance": starting_balance,
        "cash": cash,
        # Simple cash paper account - no margin, so buying power == cash.
        "buying_power": cash,
        "positions_market_value": positions_market_value,
        "equity": equity,
        "total_pnl": total_pnl,
        "total_pnl_pct": total_pnl_pct,
    }


def get_orders(limit: int = 25) -> list[dict]:
    rows = fetch_all(
        "SELECT * FROM orders ORDER BY created_at DESC, id DESC LIMIT ?", (limit,)
    )
    return [dict(row) for row in rows]


def _record_order(
    symbol: str, side: str, quantity: float, price: float, status: str, reason: str | None
) -> dict:
    order_id = execute(
        "INSERT INTO orders (symbol, side, quantity, price, order_type, status, "
        "created_at) VALUES (?, ?, ?, ?, 'market', ?, ?)",
        (symbol, side, quantity, price, status, _now_iso()),
    )
    return {
        "id": order_id,
        "symbol": symbol,
        "side": side,
        "quantity": quantity,
        "price": price,
        "order_type": "market",
        "status": status,
        "is_paper": True,
        "created_at": _now_iso(),
        "reason": reason,
    }


def reject_order(symbol: str, side: str, quantity: float, price: float, reason: str) -> dict:
    return _record_order(symbol, side, quantity, price, "rejected", reason)


def fill_paper_order(symbol: str, side: str, quantity: float, price: float) -> dict:
    """Execute a simulated fill: update cash + positions, and record the order.
    Callers MUST run risk checks before calling this."""
    cash = get_cash()
    position = get_position(symbol)
    order_value = round(quantity * price, 2)

    if side == "BUY":
        new_cash = round(cash - order_value, 2)
        if position:
            total_qty = position["quantity"] + quantity
            new_avg_price = (
                (position["quantity"] * position["avg_entry_price"]) + order_value
            ) / total_qty
            execute(
                "UPDATE positions SET quantity = ?, avg_entry_price = ? WHERE symbol = ?",
                (total_qty, round(new_avg_price, 4), symbol),
            )
        else:
            execute(
                "INSERT INTO positions (symbol, quantity, avg_entry_price) "
                "VALUES (?, ?, ?)",
                (symbol, quantity, price),
            )
    else:  # SELL
        new_cash = round(cash + order_value, 2)
        remaining = (position["quantity"] if position else 0) - quantity
        if remaining <= 0:
            execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
        else:
            execute(
                "UPDATE positions SET quantity = ? WHERE symbol = ?",
                (remaining, symbol),
            )

    execute("UPDATE account SET cash = ? WHERE id = 1", (new_cash,))
    return _record_order(symbol, side, quantity, price, "filled", None)
