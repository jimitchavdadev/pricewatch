# Codebase Guide — PriceWatch: Essential Goods Price Intelligence (F07)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **26**

```text
.env
.env.example
.gitignore
CHANGELOG.md
PROJECT_STATUS.md
README.md
TESTING.md
docker-compose.host.yml
docker-compose.yml
backend/requirements.txt
backend/app/__init__.py
backend/app/analytics.py
backend/app/db.py
backend/app/main.py
backend/app/scraper.py
backend/app/seed.py
backend/tests/test_pricewatch.py
frontend/package-lock.json
frontend/package.json
frontend/playwright.config.ts
frontend/svelte.config.js
frontend/tsconfig.json
frontend/vite.config.ts
frontend/e2e/pricewatch.spec.ts
frontend/src/app.html
frontend/src/routes/+page.svelte
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/routes/+page.svelte`
- **Test suites:**
- `backend/tests/test_pricewatch.py`
- `frontend/e2e/pricewatch.spec.ts`

## 3. Dependency Management
- **Backend packages:** fastapi, httpx, pandas, plotly, psycopg[binary], pydantic, pytest, scikit-learn, scrapy, sqlalchemy, uvicorn[standard]
- **Frontend packages:** @playwright/test, @sveltejs/adapter-auto, @sveltejs/kit, @sveltejs/vite-plugin-svelte, svelte, typescript, vite
