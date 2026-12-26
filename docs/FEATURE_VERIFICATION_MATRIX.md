# Feature Verification Matrix — PriceWatch

| Feature | Requirement | UI | Backend | Database | Tests | Verification | Result | Evidence |
|---|---|---|---|---|---|---|---|---|
| **Health Telemetry** | `GET /api/health` returns DB-backed status / `503` on error | None | `main.py:52-60` | `SELECT 1` + count | `test_health_ok_and_degraded_503` | Live PG + mocked DB failure | **Pass** | Returns 200 ok / 503 error |
| **Auth & RBAC** | JWT login + `OPERATOR`/`ADMIN` roles + rate limit | `LoginPanel.svelte`, `+page.svelte` | `auth.py`, `main.py:63-75` | `users` table | `test_unauthenticated_*`, `test_rbac_*`, `test_login_rate_limiting_*` | Pytest + Playwright E2E | **Pass** | `401`/`403`/`429` enforced |
| **Overview & KPIs** | SQL-aggregated regional KPIs & comparison | `KpiGrid.svelte`, `ComparisonTable.svelte` | `queries.py`, `main.py:78-80` | `price_observations` | `test_overview_ingest_outlier_scan_and_region_export` | Pytest + Playwright E2E | **Pass** | Region filter updates KPIs & table |
| **Regional Chart Telemetry** | Visualize regional price spread | `RegionalChart.svelte` | `analytics.py`, `queries.py` | `price_observations` | Playwright E2E | Headless Chromium | **Pass** | SVG bars rendered & verified |
| **Price Feed Ingestion** | Validate, normalize units, atomic DB write | `IngestPanel.svelte` | `schemas.py`, `services.py`, `analytics.py` | `commodities`, `price_sources`, `price_observations` | `test_product_normalization_*`, `test_validation_rejects_*` | Pytest + Playwright E2E | **Pass** | Word-boundary match; persists across reload |
| **Outlier Detection** | `IsolationForest` + MAD scoring (`ADMIN` only) | `ObservationsFeed.svelte`, `+page.svelte` | `services.py`, `analytics.py` | Updates `is_outlier`, `outlier_score`, `confidence_score` | `test_outlier_detection_flags_extreme_spike` | Pytest + Playwright E2E | **Pass** | `Checked >= 121` verified |
| **CSV Report Export** | Formula-safe CSV export respecting `region` | `+page.svelte` (`Export CSV`) | `analytics.py`, `main.py:103-111` | `price_observations` | `test_csv_formula_injection_neutralized` | Pytest + Playwright E2E | **Pass** | `=`, `+`, `-`, `@` neutralized; `?region=` wired |
