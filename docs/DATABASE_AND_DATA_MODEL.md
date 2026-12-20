# Database and Data Model — PriceWatch: Essential Goods Price Intelligence (F07)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: timescale/timescaledb:latest-pg16

## 2. Detected Entities / Tables
- `commodities`
- `price_sources`
- `price_observations`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    commodities {
        int id PK
    }
    price_sources {
        int id PK
    }
    price_observations {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
