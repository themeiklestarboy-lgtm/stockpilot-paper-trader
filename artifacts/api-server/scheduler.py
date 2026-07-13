"""
Background job scheduler.

Runs three periodic jobs against the SIMULATED environment only:
- refresh fake market prices
- refresh fake news sentiment
- generate strategy signals, resolve past ones, and (only while automation
  is running and emergency stop is not active) place simulated paper orders
"""

from __future__ import annotations

import logging

from apscheduler.schedulers.background import BackgroundScheduler

import market_data
import news_service
import strategy
import trading_engine
from config import settings

logger = logging.getLogger("stockpilot.scheduler")

_scheduler: BackgroundScheduler | None = None


def _signal_tick() -> None:
    try:
        strategy.generate_signals()
        strategy.resolve_pending_signals()
        trading_engine.process_signals(strategy.get_recent_signals(limit=50))
    except Exception:  # pragma: no cover - defensive background job guard
        logger.exception("Signal tick failed")


def _market_data_tick() -> None:
    try:
        market_data.refresh_prices()
    except Exception:  # pragma: no cover
        logger.exception("Market data tick failed")


def _news_tick() -> None:
    try:
        news_service.refresh_news()
    except Exception:  # pragma: no cover
        logger.exception("News tick failed")


def start_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(
        _market_data_tick,
        "interval",
        seconds=settings.market_data_interval_seconds,
        id="market_data_tick",
    )
    scheduler.add_job(
        _news_tick,
        "interval",
        seconds=settings.news_interval_seconds,
        id="news_tick",
    )
    scheduler.add_job(
        _signal_tick,
        "interval",
        seconds=settings.signal_interval_seconds,
        id="signal_tick",
    )
    scheduler.start()
    _scheduler = scheduler
    logger.info("Scheduler started")
    return scheduler


def shutdown_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
