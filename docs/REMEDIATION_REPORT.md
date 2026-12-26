# Remediation Report — PriceWatch

## Summary of Changes
1. **Security & Auth:** Added `users` table, `auth.py` (PBKDF2-HMAC-SHA256, HS256 JWT, rate limiter, RBAC dependencies), and `LoginPanel.svelte`. Restricted CORS to `CORS_ORIGINS`.
2. **Data Integrity & Analytics:** Fixed `analytics.py` CSV formula injection and word-boundary keyword normalization. Replaced `limit=250` overview truncation with SQL aggregations in `queries.py` and atomic savepoint upserts + single-transaction scoring in `services.py`.
3. **Validation & Health:** Enforced `math.isfinite`, `max_length`, `SourceType` Literal, and unit whitelist in `schemas.py`. Added `503` degraded health response on DB failure.
4. **Frontend & E2E:** Modularized `+page.svelte` into components `<= 200` lines, wired `VITE_API_URL`, error/retry banners, `source_type` selector, `?region=` CSV export link, `RegionalChart.svelte`, and `ObservationsFeed.svelte`. Expanded Pytest (10 tests, 90% coverage) and Playwright E2E suite.
