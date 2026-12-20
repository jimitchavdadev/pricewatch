# Development and Setup — PriceWatch: Essential Goods Price Intelligence (F07)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Environment Variables (`.env.example`)
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `DATABASE_URL`
- `API_PORT`
- `WEB_PORT`
- `PUBLIC_API_URL`

## 2. Setup Instructions (from `README.md`)
# PriceWatch — Essential Goods Price Intelligence

PriceWatch (`F07`) tracks essential commodity prices across regions and sources, normalizes units, detects price outliers with scikit-learn `IsolationForest` + robust MAD scoring, computes source confidence, and exports CSV/Plotly reports.

## Technology Stack

- **Frontend**: SvelteKit, Svelte 5, TypeScript, Vite, Playwright
- **Backend**: FastAPI, Python 3.14, SQLAlchemy, Scrapy, Pandas, scikit-learn, Plotly, Pytest
- **Database**: PostgreSQL 16 + TimescaleDB hypertable (`price_observations`)

## Quick Start

1. Start TimescaleDB (with host-network override for sandboxed Docker):
   ```bash
   cp .env.example .env
   docker compose -f docker-compose.yml -f docker-compose.host.yml up -d
   ```
2. Install & run the FastAPI backend (`http://127.0.0.1:14207`):
   ```bash
   python3 -m venv /tmp/pricewatch-venv
   source /tmp/pricewatch-venv/bin/activate
   pip install -r backend/requirements.txt
   set -a && source .env && set +a
   uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 14207
   ```
3. Install & run the SvelteKit frontend (`http://127.0.0.1:13207`):
   ```bash
   cd frontend
   npm install
   npm run build && npm run preview
   ```

