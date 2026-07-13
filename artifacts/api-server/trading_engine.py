"""
Trading engine: turns simulated signals into simulated paper orders, but
ONLY while automation is running and ONLY if the risk manager approves.

Nothing in this module ever touches a real brokerage. "Automation" here
means "the scheduler is allowed to call mock_broker on our behalf" -
signals are generated regardless of automation state so the dashboard
always has a live feed to show.
"""

from __future__ import annotations

import market_data
import mock_broker
import risk_manager
from config import settings
from database import get_state, set_state

_ORDER_DOLLAR_SIZE = 2000  # fixed simulated order size per BUY signal


def is_automation_running() -> bool:
    return get_state("automation_running") == "1"


def is_emergency_stop_active() -> bool:
    return get_state("emergency_stop_active") == "1"


def start_automation() -> dict:
    if is_emergency_stop_active():
        # Starting automation again is treated as the operator's explicit
        # acknowledgement to resume after an emergency stop.
        set_state("emergency_stop_active", "0")
    set_state("automation_running", "1")
    return {
        "automation_running": True,
        "emergency_stop_active": is_emergency_stop_active(),
        "message": "Automated paper trading started. All activity remains simulated.",
    }


def stop_automation() -> dict:
    set_state("automation_running", "0")
    return {
        "automation_running": False,
        "emergency_stop_active": is_emergency_stop_active(),
        "message": "Automated paper trading stopped.",
    }


def emergency_stop() -> dict:
    set_state("automation_running", "0")
    set_state("emergency_stop_active", "1")
    return {
        "automation_running": False,
        "emergency_stop_active": True,
        # The mock broker only ever places instantly-filled market orders,
        # so there are never any resting open orders to cancel - reported
        # explicitly for clarity.
        "open_orders_cancelled": 0,
        "message": "Emergency stop engaged. Automation halted and no further "
        "simulated orders will be placed until automation is restarted.",
    }


def _attempt_trade(symbol: str, side: str) -> None:
    price = market_data.get_price(symbol)
    account = mock_broker.get_account()
    position = mock_broker.get_position(symbol)
    existing_quantity = position["quantity"] if position else 0.0
    quantity = round(_ORDER_DOLLAR_SIZE / price, 4) if side == "BUY" else existing_quantity

    if quantity <= 0:
        return

    result = risk_manager.check_order(
        side=side,
        quantity=quantity,
        price=price,
        emergency_stop_active=is_emergency_stop_active(),
        equity=account["equity"],
        cash=account["cash"],
        open_position_count=len(mock_broker.get_positions()),
        existing_quantity=existing_quantity,
    )

    if result.allowed:
        mock_broker.fill_paper_order(symbol, side, quantity, price)
    else:
        mock_broker.reject_order(symbol, side, quantity, price, result.reason or "Rejected")


def process_signals(signals: list[dict]) -> None:
    """Act on the most recent signal per symbol, if automation is running."""
    if not is_automation_running() or is_emergency_stop_active():
        return

    latest_by_symbol: dict[str, dict] = {}
    for signal in signals:
        latest_by_symbol.setdefault(signal["symbol"], signal)

    for symbol in settings.monitored_symbols:
        signal = latest_by_symbol.get(symbol)
        if not signal or signal["action"] == "HOLD":
            continue
        _attempt_trade(symbol, signal["action"])
