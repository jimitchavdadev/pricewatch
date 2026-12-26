# PriceWatch — Project Status

**Branch:** `audit/remediation`  
**Status:** Remediated & Verified (Grade B+ / Demonstration Ready)

## Verified Capabilities
- JWT authentication (`PBKDF2-HMAC-SHA256` per-user salts), login rate limiting (`429`), and RBAC (`OPERATOR` / `ADMIN`).
- Strict Pydantic validation (`NaN`/`Infinity` rejection, unit whitelist, string length bounds, `source_type` enum).
- SQL-aggregated regional KPIs, word-boundary commodity normalization, atomic `ingest_observations` transactions, and `IsolationForest` + MAD outlier scoring.
- CSV export with spreadsheet formula-injection neutralization (`=`, `+`, `-`, `@`, `\t`, `\r`) and region filtering.
- Modular Svelte 5 UI (`<= 200` lines per file) rendering regional SVG chart telemetry, recent observations, outlier alerts, and error/retry states.
