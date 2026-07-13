"""Pydantic response/request models for the StockPilot AI API.

All data here describes a SIMULATED paper-trading environment: no real
brokerage account, no real orders, no real money.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Side = Literal["BUY", "SELL"]
SignalAction = Literal["BUY", "SELL", "HOLD"]
Sentiment = Literal["positive", "neutral", "negative"]


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class DataFreshness(BaseModel):
    market_data_updated_at: str | None
    news_updated_at: str | None
    signals_updated_at: str | None


class StrategyPerformanceResponse(BaseModel):
    strategy_name: str
    total_signals_generated: int
    resolved_signals: int
    historical_accuracy: float | None = Field(
        description="Verified accuracy of RESOLVED simulated signals only, 0-1. "
        "Null until enough signals have resolved."
    )
    win_rate: float | None
    disclaimer: str


class StatusResponse(BaseModel):
    app_name: str
    is_paper_trading: bool = True
    broker_connected: bool
    broker_name: str
    automation_running: bool
    emergency_stop_active: bool
    monitored_symbols: list[str]
    data_freshness: DataFreshness
    strategy_performance: StrategyPerformanceResponse
    server_time: str
    disclaimer: str


class AccountResponse(BaseModel):
    is_paper: bool = True
    currency: str = "USD"
    starting_balance: float
    cash: float
    buying_power: float
    positions_market_value: float
    equity: float
    total_pnl: float
    total_pnl_pct: float


class PositionResponse(BaseModel):
    symbol: str
    quantity: float
    avg_entry_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_pct: float


class OrderResponse(BaseModel):
    id: int
    symbol: str
    side: Side
    quantity: float
    price: float
    order_type: Literal["market"] = "market"
    status: Literal["filled", "rejected"]
    is_paper: bool = True
    created_at: str
    reason: str | None = None


class SignalResponse(BaseModel):
    id: int
    symbol: str
    action: SignalAction
    confidence: float = Field(
        description="Model-predicted confidence for THIS signal, 0-1. "
        "This is an estimate, not a guarantee, and is independent of "
        "historical_accuracy."
    )
    historical_accuracy: float | None = Field(
        description="Verified accuracy of past RESOLVED signals for this "
        "strategy, 0-1. Null until enough history exists. Never derived "
        "from confidence."
    )
    rationale: str
    price_at_signal: float
    generated_at: str
    resolved: bool
    resolved_correct: bool | None = None


class NewsItemResponse(BaseModel):
    id: int
    symbol: str
    headline: str
    summary: str
    source: str
    sentiment: Sentiment
    sentiment_score: float = Field(description="-1 (very negative) to 1 (very positive)")
    published_at: str


class AutomationActionResponse(BaseModel):
    automation_running: bool
    emergency_stop_active: bool
    message: str


class EmergencyStopResponse(BaseModel):
    automation_running: bool
    emergency_stop_active: bool
    open_orders_cancelled: int
    message: str
