"""
Basic automated tests for StockPilot AI's simulated API.

These exercise the FastAPI app directly (no network, no real broker).
Run with: `pytest artifacts/api-server/tests` from the repo root, or
`pytest` from inside `artifacts/api-server`.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from database import init_db
from main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    # Use an isolated SQLite file per test run so tests never touch real data.
    import config as config_module
    import database as database_module

    db_path = tmp_path / "test_stockpilot.db"
    monkeypatch.setattr(config_module.settings, "database_path", str(db_path))
    monkeypatch.setattr(database_module.settings, "database_path", str(db_path))
    init_db()

    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_status_reports_paper_trading_only(client):
    response = client.get("/api/status")
    assert response.status_code == 200
    body = response.json()
    assert body["is_paper_trading"] is True
    assert body["broker_connected"] is True
    assert set(body["monitored_symbols"]) == {"AAPL", "MSFT", "NVDA", "SPY", "QQQ"}
    assert "simulated" in body["disclaimer"].lower()


def test_account_starts_with_100k_and_no_positions(client):
    account = client.get("/api/account").json()
    assert account["starting_balance"] == 100000
    assert account["cash"] == 100000
    assert account["buying_power"] == 100000
    assert account["is_paper"] is True

    positions = client.get("/api/positions").json()
    assert positions == []


def test_orders_and_signals_are_lists(client):
    assert client.get("/api/orders").json() == []
    signals = client.get("/api/signals").json()
    assert isinstance(signals, list)


def test_news_returns_a_list(client):
    news = client.get("/api/news").json()
    assert isinstance(news, list)


def test_automation_lifecycle(client):
    start = client.post("/api/automation/start").json()
    assert start["automation_running"] is True

    stop = client.post("/api/automation/stop").json()
    assert stop["automation_running"] is False


def test_emergency_stop_blocks_automation(client):
    client.post("/api/automation/start")
    stop = client.post("/api/emergency-stop").json()
    assert stop["emergency_stop_active"] is True
    assert stop["automation_running"] is False

    status = client.get("/api/status").json()
    assert status["emergency_stop_active"] is True
