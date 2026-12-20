# PriceWatch (`F07`) — Project Status

- **Status**: COMPLETED
- **Category**: 3. Financial Infrastructure
- **Directory**: `F/pricewatch`

## Implemented Features

- **Backend (`backend/app/`)**:
  - `db.py`: SQLAlchemy models (`Commodity`, `PriceSource`, `PriceObservation`) with TimescaleDB hypertable setup.
  - `analytics.py`: Product/unit normalization, source confidence scoring, Pandas regional aggregation, `IsolationForest` + MAD outlier detection, Plotly chart JSON builder, and CSV export.
  - `scraper.py`: Scrapy `PriceFeedSpider` + feed normalization helper.
  - `main.py`: FastAPI REST API (`/api/health`, `/api/prices/overview`, `/api/prices/ingest`, `/api/prices/detect-outliers`, `/api/prices/export.csv`).
- **Frontend (`frontend/src/routes/+page.svelte`)**:
  - SvelteKit dashboard with regional filtering, KPI metrics, normalized comparison table, outlier alert cards, source confidence list, feed ingestion form, and CSV export.

## Verification

- Backend Pytest (`tests/test_pricewatch.py`): 3/3 passed against live TimescaleDB (`15607`).
- Frontend `vite build`: succeeded.
- Frontend Playwright E2E (`e2e/pricewatch.spec.ts`): 1/1 passed against live FastAPI (`14207`) and SvelteKit (`13207`).
