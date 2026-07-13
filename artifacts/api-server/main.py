"""
StockPilot AI - API server entry point.

SIMULATED PAPER TRADING ONLY.
- No real brokerage connection.
- No real orders are ever placed.
- No production trading credentials are used anywhere in this project.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import mock_broker
import news_service
import scheduler
import strategy
import trading_engine
from config import DISCLAIMER, settings
from database import get_state, init_db
from models import (
    AccountResponse,
    AutomationActionResponse,
    DataFreshness,
    EmergencyStopResponse,
    HealthResponse,
    NewsItemResponse,
    OrderResponse,
    PositionResponse,
    SignalResponse,
    StatusResponse,
    StrategyPerformanceResponse,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("stockpilot.main")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    scheduler.start_scheduler()
    logger.info("StockPilot AI API server ready (paper trading simulation only)")
    yield
    scheduler.shutdown_scheduler()


app = FastAPI(
    title="StockPilot AI API",
    description="Simulated paper-trading dashboard backend. No real brokerage "
    "connection. No real orders are ever placed.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# The shared Replit proxy only routes the "/api" path prefix to this
# service, so every route intended for the frontend is mounted under /api.
# A bare /health is also exposed for local/direct health checks.
@app.get("/health", response_model=HealthResponse, tags=["health"])
def root_health() -> HealthResponse:
    return HealthResponse()


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()


@app.get("/api/status", response_model=StatusResponse, tags=["status"])
def get_status() -> StatusResponse:
    performance = strategy.get_strategy_performance()
    return StatusResponse(
        app_name=settings.app_name,
        broker_connected=mock_broker.is_connected(),
        broker_name=mock_broker.BROKER_NAME,
        automation_running=trading_engine.is_automation_running(),
        emergency_stop_active=trading_engine.is_emergency_stop_active(),
        monitored_symbols=settings.monitored_symbols,
        data_freshness=DataFreshness(
            market_data_updated_at=get_state("market_data_updated_at") or None,
            news_updated_at=get_state("news_updated_at") or None,
            signals_updated_at=get_state("signals_updated_at") or None,
        ),
        strategy_performance=StrategyPerformanceResponse(**performance),
        server_time=datetime.now(timezone.utc).isoformat(),
        disclaimer=DISCLAIMER,
    )


@app.get("/api/account", response_model=AccountResponse, tags=["account"])
def get_account() -> AccountResponse:
    return AccountResponse(**mock_broker.get_account())


@app.get("/api/positions", response_model=list[PositionResponse], tags=["account"])
def get_positions() -> list[PositionResponse]:
    return [PositionResponse(**p) for p in mock_broker.get_positions()]


@app.get("/api/orders", response_model=list[OrderResponse], tags=["orders"])
def get_orders(limit: int = 25) -> list[OrderResponse]:
    return [OrderResponse(**o) for o in mock_broker.get_orders(limit=limit)]


@app.get("/api/signals", response_model=list[SignalResponse], tags=["signals"])
def get_signals(limit: int = 25) -> list[SignalResponse]:
    rows = strategy.get_recent_signals(limit=limit)
    return [
        SignalResponse(
            id=row["id"],
            symbol=row["symbol"],
            action=row["action"],
            confidence=row["confidence"],
            historical_accuracy=row["historical_accuracy"],
            rationale=row["rationale"],
            price_at_signal=row["price_at_signal"],
            generated_at=row["generated_at"],
            resolved=bool(row["resolved"]),
            resolved_correct=(
                bool(row["resolved_correct"])
                if row["resolved_correct"] is not None
                else None
            ),
        )
        for row in rows
    ]


@app.get("/api/news", response_model=list[NewsItemResponse], tags=["news"])
def get_news(limit: int = 25) -> list[NewsItemResponse]:
    return [NewsItemResponse(**n) for n in news_service.get_recent_news(limit=limit)]


@app.post(
    "/api/automation/start", response_model=AutomationActionResponse, tags=["automation"]
)
def start_automation() -> AutomationActionResponse:
    return AutomationActionResponse(**trading_engine.start_automation())


@app.post(
    "/api/automation/stop", response_model=AutomationActionResponse, tags=["automation"]
)
def stop_automation() -> AutomationActionResponse:
    return AutomationActionResponse(**trading_engine.stop_automation())


@app.post(
    "/api/emergency-stop", response_model=EmergencyStopResponse, tags=["automation"]
)
def emergency_stop() -> EmergencyStopResponse:
    return EmergencyStopResponse(**trading_engine.emergency_stop())


if __name__ == "__main__":
    import uvicorn

    raw_port = settings.port
    if not raw_port or raw_port <= 0:
        raise HTTPException(status_code=500, detail=f"Invalid PORT value: {raw_port}")

    uvicorn.run(app, host=settings.host, port=raw_port)
