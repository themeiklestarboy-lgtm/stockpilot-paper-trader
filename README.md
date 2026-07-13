# StockPilot AI

StockPilot AI is a **simulated paper-trading dashboard**. It monitors a
fixed universe of stocks (AAPL, MSFT, NVDA, SPY, QQQ), generates fake
price/news/signal data, and lets a "mock broker" simulate BUY/SELL orders
against a $100,000 paper account.

> **This project never connects to a real brokerage, never places real
> orders, and never touches real money.** All prices, news, and trading
> signals are generated locally for demonstration purposes. Predicted
> signal confidence is always shown separately from verified historical
> accuracy — neither implies a guarantee of future results.

## Architecture

- **Backend** (`artifacts/api-server/`): Python 3.11 + FastAPI, SQLite
  storage (stdlib `sqlite3`, no ORM), APScheduler background jobs for
  price/news/signal generation. Served at the `/api` path prefix.
- **Frontend** (`artifacts/dashboard/`): React + TypeScript + Vite,
  React Query for polling, a hand-written typed API client at
  `src/lib/api.ts`. Served at `/`.
- **Canvas / mockup sandbox** (`artifacts/mockup-sandbox/`): scaffold-only,
  unused by this feature.

## Backend modules

| File | Responsibility |
| --- | --- |
| `main.py` | FastAPI app, route definitions, startup/shutdown lifecycle |
| `config.py` | Settings (env-driven), safety disclaimer text |
| `models.py` | Pydantic request/response schemas |
| `database.py` | SQLite schema + connection helpers |
| `mock_broker.py` | Simulated brokerage account, positions, fills |
| `market_data.py` | Fake price generation (random walk) |
| `news_service.py` | Fake news/sentiment generation |
| `strategy.py` | Signal generation + historical accuracy resolution |
| `risk_manager.py` | Pre-trade risk checks (position size, order size, no shorting) |
| `trading_engine.py` | Turns signals into simulated orders when automation is running |
| `scheduler.py` | APScheduler jobs wiring the above together |

## API

All routes are served under `/api` (required by the shared Replit proxy
routing for this artifact; a bare `/health` is also exposed for local
checks):

- `GET /api/health`
- `GET /api/status` — broker/automation/emergency status, monitored
  symbols, data freshness, strategy performance
- `GET /api/account` — simulated balance, buying power, equity, P&L
- `GET /api/positions`
- `GET /api/orders`
- `GET /api/signals` — BUY/SELL/HOLD signals with confidence + historical
  accuracy kept as separate fields
- `GET /api/news`
- `POST /api/automation/start` — also clears an active emergency stop
- `POST /api/automation/stop`
- `POST /api/emergency-stop` — halts automation and blocks new orders

## Running locally (outside Replit)

```bash
cd artifacts/api-server
pip install -r requirements.txt
python3 main.py   # reads PORT from the environment, defaults to 8080

cd ../dashboard
pnpm install
pnpm run dev
```

Copy `artifacts/api-server/.env.example` to `.env` to override defaults
(starting balance, monitored symbols, job intervals, risk limits).

## Tests

```bash
python3 -m pytest artifacts/api-server/tests -q
```

## Safety constraints honored

- Paper trading only — no real brokerage integration exists anywhere in
  this codebase.
- The agent never places real orders; all "fills" are local database
  writes against fake prices.
- No blockchain/Solidity/crypto code.
- No claim of guaranteed predictions — every signal confidence value is
  labeled as an estimate, and historical accuracy is a separately
  computed, backward-looking, verified number.
