# PriceWatch — Testing Guide

## Backend Tests (Pytest + Coverage against TimescaleDB)
```bash
cd backend
PYTHONPATH=.:tests DATABASE_URL=postgresql+psycopg://pricewatch:pricewatch_dev_password@127.0.0.1:15607/pricewatch \
JWT_SECRET=test-secret-key-minimum-32-bytes-long SEED_DEMO_ON_START=true \
pytest tests -v --cov=app --cov-report=term-missing
```
Latest verified run: **10 passed, 90% coverage** (`test_auth_and_security.py` + `test_pricewatch.py`).

## Frontend E2E Tests (Playwright)
```bash
cd frontend
PLAYWRIGHT_BASE_URL=http://127.0.0.1:13207 npx playwright test
```
Latest verified run: **1 passed (14.4s)** covering login/RBAC, region filtering + CSV export URL, price ingestion, reload persistence, outlier scan, and desktop/tablet/mobile responsive viewports.
