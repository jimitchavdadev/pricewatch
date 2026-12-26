# PriceWatch — Essential Goods Price Intelligence

PriceWatch (`F07`) tracks essential commodity prices across regions and sources, normalizes units, detects price outliers with scikit-learn `IsolationForest` + robust MAD scoring, computes source confidence, and exports CSV reports with formula-injection neutralization.

## Technology Stack

- **Frontend**: SvelteKit 2, Svelte 5, TypeScript, Vite 6, Playwright
- **Backend**: FastAPI, Python 3.14, SQLAlchemy 2, Pandas, scikit-learn, Plotly JSON telemetry, Pytest
- **Database**: PostgreSQL 16 + TimescaleDB hypertable (`price_observations`)

## Auth & RBAC
- `POST /api/auth/login` issues HS256 JWT tokens backed by PBKDF2-HMAC-SHA256 salted password hashes in `users`.
- `OPERATOR` & `ADMIN`: `POST /api/prices/ingest`
- `ADMIN` only: `POST /api/prices/detect-outliers`
- Seeded demo accounts (when `SEED_DEMO_ON_START=true`): `operator` / `OperatorPass123!`, `admin` / `AdminPass123!`.

## Quick Start

1. Start TimescaleDB (with host-network override for sandboxed Docker):
   ```bash
   cp .env.example .env
   docker compose -f docker-compose.yml -f docker-compose.host.yml up -d
   ```
2. Run the FastAPI backend (`http://127.0.0.1:14207`):
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r backend/requirements.txt
   set -a && source .env && set +a
   uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 14207
   ```
3. Run the SvelteKit frontend (`http://127.0.0.1:13207`):
   ```bash
   cd frontend && npm install && npm run build && npm run preview
   ```
