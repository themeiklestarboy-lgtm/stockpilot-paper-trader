---
name: Converting a Node artifact to a Python service
description: How to repurpose a Node/pnpm-scaffolded artifact.toml so it runs a Python (e.g. FastAPI) service instead, within a pnpm monorepo workspace.
---

When a project needs a Python backend but the workspace only offers a Node
"api" artifact scaffold via `createArtifact`, it's viable to keep the
existing artifact registration (id, kind, previewPath, proxy `paths`) and
swap only the run commands:

- Delete the Node-specific files (`src/`, `package.json`, `tsconfig.json`,
  build scripts, `node_modules/`, `.tsbuildinfo`) from the artifact directory.
- Edit `artifact.toml` only via `verifyAndReplaceArtifactToml` (never by
  hand). Set `services.development.run` and `services.production.run.args`
  to invoke `python3 <entrypoint>.py` directly (simplest: have the Python
  entrypoint itself read `PORT` from the environment and call
  `uvicorn.run(...)`, mirroring how the old Node `index.ts` read `PORT`).
- **Run commands execute with the artifact's own directory as cwd**, not
  the repo root — use a bare relative filename (`python3 main.py`), not a
  path prefixed with the artifact's own directory again, or the process
  will fail with "no such file or directory" on a doubled path.
- Module-level side effects that touch the database (e.g. an eager
  "seed on import" call) must not run before `init_db()`/schema creation,
  which normally happens in the FastAPI `lifespan` startup hook. Importing
  such a module before startup runs raises `sqlite3.OperationalError: no
  such table`. Keep DB writes out of module import time; only run them
  inside the startup hook or lazily on first real request/job tick.
- The shared Replit proxy only forwards the path prefixes listed in
  `artifact.toml`'s `paths` array (e.g. `/api`), so a bare `GET /health`
  route is not externally reachable — mount health (and everything else
  meant for the frontend) under that prefix (`/api/health`), and optionally
  keep a bare `/health` too for local/direct curl checks only.

**Why:** this avoids fighting the monorepo's artifact/workflow system while
still getting a real FastAPI/Python service wired into the existing proxy,
health checks, and production build/run lifecycle.
