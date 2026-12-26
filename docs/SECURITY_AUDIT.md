# Security Audit — PriceWatch

## Verified Controls
- **Authentication:** `POST /api/auth/login` verifies PBKDF2-HMAC-SHA256 (`120,000` iterations, random 16-byte per-user salt) against PostgreSQL `users` table and issues HS256 JWTs.
- **Authorization (RBAC):** `POST /api/prices/ingest` requires `OPERATOR` or `ADMIN`; `POST /api/prices/detect-outliers` requires `ADMIN`. Unauthenticated requests return `401`; insufficient role returns `403`.
- **Brute-Force Protection:** Sliding-window per-IP+username rate limiter returns `429 Too Many Requests` after 10 failed attempts in 60s.
- **CORS:** Restricted to `CORS_ORIGINS` env allowlist with explicit methods (`GET`, `POST`, `OPTIONS`) and headers (`Authorization`, `Content-Type`).
- **Input & Export Safety:** `math.isfinite` rejects `NaN`/`Infinity`; `max_length` matches DB columns; CSV export neutralizes formula prefixes (`=`, `+`, `-`, `@`, `\t`, `\r`).

## Remaining Operational Risks
- Rate limiting is in-memory per process (use Redis-backed rate limiting for multi-worker production).
- Public read endpoints (`/api/prices/overview`, `/api/prices/export.csv`) remain intentionally unauthenticated for public price transparency; restrict if private datasets are onboarded.
