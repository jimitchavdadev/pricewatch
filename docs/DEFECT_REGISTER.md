# Defect Register — PriceWatch

| ID | Priority | Description | Root Cause | Actual Fix | Verification | Status |
|---|---|---|---|---|---|---|
| PW-01 | **P0** | Unauthenticated `ingest` & `detect-outliers` | No auth/RBAC layer | Added `users` table, PBKDF2-HMAC-SHA256, HS256 JWT, `require_roles` | `test_unauthenticated_*`, `test_rbac_*` | **Resolved** |
| PW-02 | **P0** | Wildcard CORS `allow_origins=["*"]` with credentials | Permissive middleware config | Configured strict `CORS_ORIGINS` env list & explicit methods/headers | `test_cors_blocks_untrusted_origin` | **Resolved** |
| PW-03 | **P0** | CSV formula injection in `/api/prices/export.csv` | Unescaped cell strings in `to_csv()` | Added formula-prefix neutralization (`'`) for `=`, `+`, `-`, `@`, `\t`, `\r` | `test_csv_formula_injection_neutralized` | **Resolved** |
| PW-04 | **P1** | `inf` floats, oversized strings, invalid units cause 500s | Missing Pydantic bounds | Added `math.isfinite`, `max_length`, `SourceType` Literal, unit whitelist | `test_validation_rejects_bad_units_bounds_and_infinity` | **Resolved** |
| PW-05 | **P1** | `limit=250` truncation & global KPIs ignoring `region` | In-memory slicing of capped query | Replaced with SQL aggregations in `queries.py` | `test_overview_ingest_outlier_scan_and_region_export` | **Resolved** |
| PW-06 | **P1** | Split transaction & race condition in `ingest_prices` | Commit before scoring, unguarded insert | Nested savepoint upserts + single transaction for ingest + scoring | `services.py` + Pytest | **Resolved** |
| PW-07 | **P1** | Frontend hardcoded `API_URL`, missing `!res.ok` / error UI | Inline fetch calls without error handling | Extracted `lib/api.ts`, `VITE_API_URL`, error alert + retry button | Playwright E2E | **Resolved** |
| PW-08 | **P1** | `plotly_chart` & `recent_observations` unrendered | Incomplete UI implementation | Added `RegionalChart.svelte` & `ObservationsFeed.svelte` | Playwright E2E | **Resolved** |
| PW-09 | **P2** | Substring collisions (`oil` in `boiled`, `rice` in `price`) | Naive `kw in lower` check | Switched to regex word-boundary token matching | `test_product_normalization_and_word_boundaries` | **Resolved** |
| PW-10 | **P2** | Dead `PriceFeedSpider` stub & `>200` line files | Unused `scraper.py` & monolithic `+page.svelte` | Removed `scraper.py` & `scrapy`; split UI/API into modules `<=200` lines | `wc -l` audit (`0` files > 200) | **Resolved** |
