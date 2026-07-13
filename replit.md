# StockPilot AI

A simulated stock-market paper-trading dashboard: fake prices/news/signals
drive a mock broker with a $100,000 paper account. No real brokerage, no
real orders, no real money — ever.

## Run & Operate

- Backend: `python3 artifacts/api-server/main.py` (reads `PORT` from env; the
  `artifacts/api-server: API Server` workflow does this automatically)
- Frontend: `pnpm --filter @workspace/dashboard run dev` (the
  `artifacts/dashboard: web` workflow does this automatically)
- Tests: `python3 -m pytest artifacts/api-server/tests -q`
- No required secrets/env vars — everything defaults sensibly. Optional
  overrides live in `artifacts/api-server/.env.example`.

## Stack

- pnpm workspaces monorepo; two independent services proxied by path:
  - `artifacts/api-server` — Python 3.11 + FastAPI + SQLite (stdlib
    `sqlite3`, no ORM) + APScheduler, mounted at `/api`
  - `artifacts/dashboard` — React + TypeScript + Vite + React Query,
    mounted at `/`
- The rest of the monorepo's Node/Postgres/Drizzle/Orval tooling
  (`lib/db`, `lib/api-spec`, `@workspace/api-client-react`) is unused by
  this feature; left in place but not wired up, since the backend is
  Python, not Node.

## Where things live

- Backend modules: `artifacts/api-server/{main,config,models,database,
  mock_broker,market_data,news_service,strategy,risk_manager,
  trading_engine,scheduler}.py` — see root `README.md` for a per-file
  responsibility table.
- Frontend API client (hand-written, not codegen'd):
  `artifacts/dashboard/src/lib/api.ts`.
- SQLite database file: `artifacts/api-server/data/stockpilot.db`
  (gitignored, created on first run).
- Tests: `artifacts/api-server/tests/test_api.py`.

## Architecture decisions

- **Python backend inside a Node-oriented artifact.** The `api-server`
  artifact's `artifact.toml` was reconfigured (via
  `verifyAndReplaceArtifactToml`) to run `python3 main.py` instead of the
  original pnpm/Node scaffold, because this project needed FastAPI, not
  Express. The Node `src/`, `package.json`, etc. were removed from that
  directory.
- **No OpenAPI/Orval codegen.** Since the backend is Python, the usual
  spec-first codegen pipeline doesn't apply. The frontend uses a
  hand-written typed client (`src/lib/api.ts`) instead of generated hooks.
- **Signals generate independently of automation.** The BUY/SELL/HOLD
  signal feed always runs on a schedule so the dashboard has a live
  analysis feed even when automation is stopped. Only actually placing
  simulated orders is gated on `automation_running`.
- **Confidence vs. historical accuracy are never conflated.** `confidence`
  is a per-signal, forward-looking estimate set at generation time.
  `historical_accuracy` is computed later, only from signals whose
  resolution window has passed, by checking realized (simulated) price
  movement. They are stored and returned as separate fields everywhere.
- **`/health` vs `/api/health`.** The shared Replit proxy only routes the
  `/api` path prefix to this service, so the user-requested `GET /health`
  is served at `/api/health` for real use; a bare `/health` also exists
  for local/direct checks but is not reachable through the proxy.

## Product

Single-page dashboard showing: broker/automation/emergency-stop status,
simulated account balance & buying power, open positions, monitored
symbols (AAPL, MSFT, NVDA, SPY, QQQ), recent BUY/SELL/HOLD signals with
separated confidence/historical-accuracy, recent paper orders, news
sentiment, data freshness, and strategy performance. A prominent "PAPER
TRADING ONLY" badge and an Emergency Stop control are always visible.

## User preferences

_None recorded yet._

## Gotchas

- Always restart `artifacts/api-server: API Server` after backend code
  changes — it does not hot-reload.
- `artifact.toml` for `api-server` must never be hand-edited directly;
  use `verifyAndReplaceArtifactToml`.
- The frontend must call the backend via `/api/...` (relative), never a
  hardcoded host — see `src/lib/api.ts`.

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
- See root `README.md` for the full API route list and how to run tests
