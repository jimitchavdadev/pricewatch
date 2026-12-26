# Code Quality Report — PriceWatch

## Modularity & 200-Line Compliance
All non-generated backend and frontend source files are strictly `<= 200` lines:
- Backend split into `main.py` (routes/lifespan), `auth.py` (JWT/PBKDF2/RBAC/rate-limit), `db.py` (ORM + TimescaleDB hypertable), `schemas.py` (Pydantic validation), `queries.py` (SQL aggregations), `services.py` (atomic ingest + outlier scoring), `analytics.py` (normalization, IsolationForest/MAD, CSV sanitization), `seed.py`.
- Frontend split into `+page.svelte`, `lib/types.ts`, `lib/api.ts`, `app.css`, and components `LoginPanel.svelte`, `KpiGrid.svelte`, `RegionalChart.svelte`, `ComparisonTable.svelte`, `IngestPanel.svelte`, `ObservationsFeed.svelte`.
- Dead `scraper.py` (`PriceFeedSpider`) and unused `scrapy` dependency removed.
