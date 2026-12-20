# Business Logic and Workflows — PriceWatch: Essential Goods Price Intelligence (F07)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Core Domain Workflows
```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as Backend API
    participant DB as Database
    U->>FE: Submit domain action / query
    FE->>API: HTTP Request (JSON)
    API->>API: Validate & compute domain rules
    API->>DB: Persist / Query state
    DB-->>API: Rows / Result
    API-->>FE: JSON Response
    FE-->>U: Updated UI state
```

## 2. Implemented Feature Summary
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

