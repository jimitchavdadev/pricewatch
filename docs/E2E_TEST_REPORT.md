# E2E Test Report — PriceWatch

## Test Environment
- **Database:** TimescaleDB (`timescale/timescaledb:latest-pg16` on `127.0.0.1:25107`)
- **Backend:** FastAPI + Uvicorn (`127.0.0.1:28107`)
- **Frontend:** Built SvelteKit bundle via `vite preview` (`127.0.0.1:29107`)
- **Browser:** Headless Chromium via Playwright (`frontend/e2e/pricewatch.spec.ts`)

## Verified E2E Scenarios
1. Initial dashboard load renders KPIs, `RegionalChart` SVG, `ComparisonTable`, and `Recent Observations`.
2. Region filter (`North`) updates `Export CSV` href to `/api/prices/export.csv?region=North`.
3. Invalid login displays `[role="alert"]` (`Invalid username or password`).
4. `operator` (`OPERATOR`) sign-in enables ingestion while keeping `Run Outlier Scan` disabled.
5. Submitting `Audit Test Basmati Rice` (`1.95`, `500g`, `North`, `wholesale`) succeeds and persists across `page.reload()`.
6. Switching to `admin` (`ADMIN`) enables `Run Outlier Scan` and updates `[role="status"]` (`Checked ... records`).
7. Desktop (`1280x800`), Tablet (`768x1024`), and Mobile (`375x812`) viewports all pass with `0` horizontal overflow and `0` `pageerror` events.
   - Artifacts: `test-results/e2e_desktop.png`, `test-results/e2e_tablet.png`, `test-results/e2e_mobile.png`.
