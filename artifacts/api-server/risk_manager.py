"""
Risk management guardrails applied to every simulated paper order before
it is allowed to execute. These are intentionally conservative demo rules,
not production risk controls.
"""

from __future__ import annotations

from dataclasses import dataclass

from config import settings


@dataclass
class RiskCheckResult:
    allowed: bool
    reason: str | None = None


def check_order(
    *,
    side: str,
    quantity: float,
    price: float,
    emergency_stop_active: bool,
    equity: float,
    cash: float,
    open_position_count: int,
    existing_quantity: float,
) -> RiskCheckResult:
    if emergency_stop_active:
        return RiskCheckResult(False, "Emergency stop is active. No orders can be placed.")

    if quantity <= 0:
        return RiskCheckResult(False, "Order quantity must be positive.")

    order_value = quantity * price

    if order_value > settings.max_order_value:
        return RiskCheckResult(
            False,
            f"Order value ${order_value:,.2f} exceeds the max order value "
            f"of ${settings.max_order_value:,.2f}.",
        )

    if side == "BUY":
        if order_value > cash:
            return RiskCheckResult(False, "Insufficient simulated cash for this order.")

        if equity > 0 and (order_value / equity) > settings.max_position_pct_of_equity:
            return RiskCheckResult(
                False,
                f"Order would exceed the max position size of "
                f"{settings.max_position_pct_of_equity:.0%} of equity.",
            )

        is_new_position = existing_quantity <= 0
        if is_new_position and open_position_count >= settings.max_open_positions:
            return RiskCheckResult(
                False,
                f"Max open positions ({settings.max_open_positions}) reached.",
            )

    if side == "SELL" and quantity > existing_quantity:
        return RiskCheckResult(
            False, "Cannot sell more shares than are currently held (no shorting)."
        )

    return RiskCheckResult(True, None)
