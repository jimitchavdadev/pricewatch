# PriceWatch — Essential Goods Price Intelligence Platform

PriceWatch (`F07`) is a full-stack regional commodity price monitoring platform featuring unit normalization, TimescaleDB time-series storage, `IsolationForest` + MAD anomaly detection, source-confidence scoring, and formula-safe CSV reporting.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![SvelteKit](https://img.shields.io/badge/SvelteKit-2-FF3E00?logo=svelte&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?logo=typescript&logoColor=white)
![TimescaleDB](https://img.shields.io/badge/TimescaleDB-PG16-FDB515?logo=postgresql&logoColor=black)

---

## Table of Contents

1. [Problem Statement & Value Proposition](#1-problem-statement--value-proposition)
2. [Key Capabilities](#2-key-capabilities)
3. [Application Screenshots & Visual Verification](#3-application-screenshots--visual-verification)
4. [Technology Stack](#4-technology-stack)
5. [System Architecture](#5-system-architecture)
6. [Major Workflows](#6-major-workflows)
7. [Database & Data Model](#7-database--data-model)
8. [API Overview](#8-api-overview)
9. [Authentication & Security](#9-authentication--security)
10. [Project Directory Structure](#10-project-directory-structure)
11. [Local Setup & Running the Application](#11-local-setup--running-the-application)
12. [Automated Testing & Verification Results](#12-automated-testing--verification-results)
13. [Deployment Notes](#13-deployment-notes)
14. [Limitations & Known Issues](#14-limitations--known-issues)
15. [Development Roadmap](#15-development-roadmap)
16. [Documentation Index](#16-documentation-index)
17. [Contributing](#17-contributing)

---

## 1. Problem Statement & Value Proposition

Regional food and essential-goods price feeds arrive in inconsistent units (`500g`, `250g`, `500ml`, `kg`, `L`), contain noisy or manipulated submissions, and lack unified regional visibility.

PriceWatch solves this by:
- Normalizing product names via **word-boundary token matching** and converting prices to standard base units (`kg` or `L`).
- Scoring price anomalies with **`IsolationForest` + robust MAD** (`Median Absolute Deviation`) and adjusting per-source confidence scores.
- Providing **region-filtered SQL aggregations**, an interactive SVG regional price-spread chart, and **spreadsheet-safe CSV exports**.

---

## 2. Key Capabilities

| Capability | Implementation Summary |
|---|---|
| **Unit & Product Normalization** | Word-boundary keyword matching (`analytics.py`) maps raw product strings to canonical commodities without substring collisions (`oil` vs `boiled`) and normalizes units (`g`, `250g`, `500g`, `kg`, `ml`, `500ml`, `L`). |
| **Outlier Detection (`IsolationForest` + MAD)** | Per-commodity `IsolationForest` + MAD z-score flagging (`services.py` / `analytics.py`) updates `is_outlier`, `outlier_score`, and source `confidence_score` inside an atomic transaction. |
| **TimescaleDB Hypertable** | `price_observations` is partitioned as a TimescaleDB hypertable on `observed_at` with composite `(commodity_id, region, observed_at)` indexes. |
| **Regional Telemetry & Charting** | SQL-aggregated KPIs (`queries.py`), regional comparison table, SVG bar chart (`RegionalChart.svelte`), and recent observations feed (`ObservationsFeed.svelte`). |
| **Formula-Safe CSV Export** | `GET /api/prices/export.csv` respects `?region=` filtering and neutralizes leading `=`, `+`, `-`, `@`, `\t`, `\r` characters. |
| **JWT Auth & RBAC** | `OPERATOR` and `ADMIN` roles backed by `PBKDF2-HMAC-SHA256` per-user salted hashes and sliding-window login rate limiting. |

---

## 3. Application Screenshots & Visual Verification

All screenshots below were captured from the live application running against TimescaleDB (PG 16), FastAPI/Uvicorn, and SvelteKit.

### Telemetry Dashboard & Regional Chart (`docs/assets/screenshots/dashboard.png`)
![PriceWatch Dashboard](docs/assets/screenshots/dashboard.png)

### Operator Sign-In & Price Feed Ingestion (`docs/assets/screenshots/login-and-ingest.png`)
![PriceWatch Ingest](docs/assets/screenshots/login-and-ingest.png)

### Admin ML Outlier Scan Completed (`docs/assets/screenshots/outlier-scan-completed.png`)
![PriceWatch Outlier Scan](docs/assets/screenshots/outlier-scan-completed.png)

### Responsive Mobile Layout — `375x812` (`docs/assets/screenshots/mobile-dashboard.png`)
![PriceWatch Mobile](docs/assets/screenshots/mobile-dashboard.png)

| Screenshot | What It Demonstrates | Verification Reference |
|---|---|---|
| `docs/assets/screenshots/dashboard.png` | Live KPIs, `RegionalChart` SVG, comparison table, and recent observations | `test_overview_ingest_outlier_scan_and_region_export` + E2E |
| `docs/assets/screenshots/login-and-ingest.png` | `OPERATOR` login, unit normalization (`500g` -> `kg`), and status banner | `test_product_normalization_and_word_boundaries` + E2E |
| `docs/assets/screenshots/outlier-scan-completed.png` | `ADMIN` `IsolationForest` scan results and flagged outlier cards | `test_outlier_detection_flags_extreme_spike` + E2E |
| `docs/assets/screenshots/mobile-dashboard.png` | Responsive single-column mobile layout (`375x812`, `0` overflow) | Playwright responsive E2E |

---

## 4. Technology Stack

- **Backend**: Python 3.14, FastAPI (`>=0.115.0`), Uvicorn, SQLAlchemy (`>=2.0.36`), `psycopg[binary]`, `PyJWT`, Pydantic (`>=2.10.0`)
- **Analytics & ML**: `pandas`, `scikit-learn` (`IsolationForest`), `numpy`
- **Database**: PostgreSQL 16 + TimescaleDB (`timescale/timescaledb:latest-pg16`)
- **Frontend**: SvelteKit 2, Svelte 5, TypeScript 5.7, Vite 6
- **Testing**: Pytest, `pytest-cov`, `httpx`, Playwright

---

## 5. System Architecture

```mermaid
flowchart LR
    UI["SvelteKit 2 / Svelte 5 SPA"] -->|"REST + Bearer JWT"| API["FastAPI API (/api)"]
    API --> Auth["auth.py (PBKDF2 + JWT + Rate Limit)"]
    API --> Queries["queries.py (SQL Aggregations)"]
    API --> Services["services.py (Atomic Ingest + Scoring)"]
    Services --> Analytics["analytics.py (Normalization + IsolationForest + CSV)"]
    Queries --> TS[("TimescaleDB / PG 16")]
    Services --> TS
    Auth --> TS
```

---

## 6. Major Workflows

1. **Public Telemetry & Region Filtering**: `GET /api/prices/overview?region=...` computes SQL-aggregated KPIs, regional comparisons, chart traces, and recent observations.
2. **Authenticated Price Ingestion (`POST /api/prices/ingest`)**: Requires `OPERATOR` or `ADMIN`. Validates finite positive prices, supported units, and string bounds (`schemas.py`), normalizes commodities/units, upserts `Commodity` and `PriceSource` via nested savepoints, and scores outliers in a single DB transaction.
3. **Admin Outlier Scan (`POST /api/prices/detect-outliers`)**: Restricted to `ADMIN`. Recomputes `IsolationForest` + MAD scores across observations and updates source confidence.
4. **CSV Export (`GET /api/prices/export.csv`)**: Exports region-filtered observations with spreadsheet formula-injection neutralization.

---

## 7. Database & Data Model

| Table | Primary Key | Key Columns & Constraints |
|---|---|---|
| `users` | `id` (Serial) | `username` (unique), `password_hash` (`pbkdf2_sha256`), `role` (`OPERATOR` / `ADMIN`), `is_active` |
| `commodities` | `id` (Serial) | `canonical_name` (unique), `category`, `standard_unit` |
| `price_sources` | `id` (Serial) | `name` (unique), `source_type`, `confidence_score` |
| `price_observations` | `(id, observed_at)` | TimescaleDB hypertable; FKs to `commodities` & `price_sources`; `region`, `raw_product_name`, `raw_price`, `raw_unit`, `normalized_price`, `is_outlier`, `outlier_score` |

---

## 8. API Overview

| Method & Path | Auth / Role | Purpose |
|---|---|---|
| `GET /api/health` | Public | DB connectivity check (`200` ok / `503` degraded) |
| `POST /api/auth/login` | Public (rate-limited) | Issue HS256 JWT token |
| `GET /api/auth/me` | Authenticated | Current user profile & role |
| `GET /api/prices/overview` | Public | SQL-aggregated KPIs, regional stats, chart data, recent observations |
| `POST /api/prices/ingest` | `OPERATOR`, `ADMIN` | Batch normalize, ingest, and score observations |
| `POST /api/prices/detect-outliers` | `ADMIN` | Re-run full `IsolationForest` + MAD outlier scan |
| `GET /api/prices/export.csv` | Public | Formula-safe CSV export (`?region=` optional) |

---

## 9. Authentication & Security

- **Password Hashing**: `PBKDF2-HMAC-SHA256` (`120,000` iterations, random 16-byte per-user salt).
- **RBAC**: `OPERATOR` (ingest) and `ADMIN` (ingest + outlier scan). Missing tokens return `401`; insufficient roles return `403`.
- **Rate Limiting & CORS**: `10` failed logins / `60s` per IP+username -> `429`; strict `CORS_ORIGINS` allowlist.
- **CSV Injection Neutralization**: Leading `=`, `+`, `-`, `@`, `\t`, `\r` prefixed with `'` in CSV exports.

---

## 10. Project Directory Structure

```text
pricewatch/
├── backend/
│   ├── app/
│   │   ├── analytics.py     # Word-boundary normalization, IsolationForest/MAD, safe CSV
│   │   ├── auth.py          # PBKDF2, HS256 JWT, RBAC, rate limiter
│   │   ├── db.py            # SQLAlchemy models + TimescaleDB hypertable init
│   │   ├── main.py          # FastAPI routes, lifespan, CORS
│   │   ├── queries.py       # SQL-aggregated overview & serialized observations
│   │   ├── schemas.py       # Pydantic v2 validation (finite, units, bounds)
│   │   ├── seed.py          # Demo users & 120 baseline observations
│   │   └── services.py      # Atomic savepoint upserts & outlier scoring tx
│   └── tests/
│       ├── conftest.py
│       ├── test_auth_and_security.py
│       └── test_pricewatch.py
├── frontend/
│   ├── src/
│   │   ├── app.css
│   │   ├── routes/+page.svelte
│   │   └── lib/             # api.ts, types.ts, components/*
│   └── e2e/pricewatch.spec.ts
└── docs/                    # Architecture, DB, API, Security & 8 Audit Reports
```

---

## 11. Local Setup & Running the Application

1. **Configure environment**:
   ```bash
   cp .env.example .env
   ```
2. **Start TimescaleDB**:
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.host.yml up -d
   ```
3. **Start Backend (`http://127.0.0.1:14207`)**:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r backend/requirements.txt
   set -a && source .env && set +a
   uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 14207
   ```
4. **Start Frontend (`http://127.0.0.1:13207`)**:
   ```bash
   cd frontend && npm install
   VITE_API_URL=http://127.0.0.1:14207 npm run build && npm run preview
   ```
   Seeded demo accounts (`SEED_DEMO_ON_START=true`): `operator` / `OperatorPass123!`, `admin` / `AdminPass123!`.

---

## 12. Automated Testing & Verification Results

| Verification Suite | Result | Scope |
|---|---|---|
| **Pytest (`backend/tests`)** | **10 passed, 0 failed (90% coverage)** | Health `200`/`503`, `401`/`403` RBAC, `429` rate limit, CORS, CSV injection neutralization, word-boundary normalization, `422` bounds, atomic ingest & export |
| **Frontend Build** | **Passed** | `vite build` SSR + client bundles |
| **Playwright E2E (`pricewatch.spec.ts`)** | **1 passed (14.4s)** | Region filter + CSV URL, operator vs admin RBAC, ingest + reload persistence, outlier scan, desktop/tablet/mobile (`0` overflow) |

---

## 13. Deployment Notes

- Set `PRICEWATCH_ENV=production`, `SEED_DEMO_ON_START=false`, `JWT_SECRET` (`>= 32` chars), explicit `CORS_ORIGINS`, and managed TimescaleDB/PostgreSQL 16.

---

## 14. Limitations & Known Issues

- **Full-Table Outlier Refit**: `detect_price_outliers` currently fits `IsolationForest` across all persisted observations per scan rather than incremental/windowed batches.
- **Public Read Endpoints**: `/api/prices/overview` and `/api/prices/export.csv` are intentionally public for open price transparency.
- **In-Memory Rate Limiter**: Single-process sliding window; use Redis for multi-worker deployments.

---

## 15. Development Roadmap

- Add Alembic migrations and windowed/scheduled anomaly scoring.
- Add Redis-backed rate limiting and optional Scrapy/feed connector workers.

---

## 16. Documentation Index

- [AUDIT_REPORT.md](docs/AUDIT_REPORT.md) | [FINAL_QUALITY_REPORT.md](docs/FINAL_QUALITY_REPORT.md)
- [FEATURE_VERIFICATION_MATRIX.md](docs/FEATURE_VERIFICATION_MATRIX.md) | [DEFECT_REGISTER.md](docs/DEFECT_REGISTER.md)
- [SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) | [CODE_QUALITY_REPORT.md](docs/CODE_QUALITY_REPORT.md)
- [E2E_TEST_REPORT.md](docs/E2E_TEST_REPORT.md) | [REMEDIATION_REPORT.md](docs/REMEDIATION_REPORT.md)
- [SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) | [DATABASE_AND_DATA_MODEL.md](docs/DATABASE_AND_DATA_MODEL.md) | [API_AND_INTEGRATIONS.md](docs/API_AND_INTEGRATIONS.md)

---

## 17. Contributing

1. Branch from `audit/remediation` or `dev`.
2. Keep non-generated source files `<= 200` lines.
3. Run `pytest` against TimescaleDB and `npm run build` + Playwright E2E before opening a pull request.

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
