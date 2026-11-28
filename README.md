# Bharat Travel Price Index

A near-real-time price index for travel in India, across **flights, trains and buses**, built from automated, robots.txt-respecting web scraping.

![Search page](docs/screenshots/1-search.jpg)

## Problem
India's official CPI shows travel costs **monthly**, as one transport number. Existing fare trackers (HappyFares, ixigo, Google Flights) cover **flights only**. Nobody shows how travel costs move across modes, route by route, during the month. (`docs/RESEARCH.md`)

## Solution
- A **CPI-style fixed-basket index**: 8 busy city pairs × 3 modes = 24 routes.
- Fares are collected **every 3 hours** for travel about **7 and 30 days ahead**.
- An **overall index**, a **sub-index per mode**, a **history chart**, and a **cheapest-mode comparison** per route.

## Features (core only)
| Screen | What it shows |
|---|---|
| Page | What it does |
|---|---|
| Search (home) | From / To / When (next week or next month) search. Result cards per mode with the cheapest marked, typical and lowest fare, next-week vs next-month price, and the saving of the cheapest mode. Popular-route shortcuts. Today's index at a glance |
| Price index | All-India index and flight/train/bus sub-indexes with LIVE or SAMPLE badges, history chart, readings table (latest, previous, highest, lowest) |
| Cheapest fares | All routes ranked cheapest or most expensive, filter by mode, and whether booking 30 days early saves money (from our own data) |
| Data & method | The formula in plain words, every collection run with status, the route basket (paginated) |
| Demo bus booking | From a Bus result card, a Bus row in Cheapest fares, or a sample-bus row in the collection runs: seat map (some seats booked) → review → "Pay (demo)" → confirmation. **Demo only:** seat availability is simulated and no payment gateway is connected, so nothing is charged and no card details are asked for |

The search layout, readings table and cheapest-fares page follow options found on public travel and fare-index pages (Google Flights, Trading Economics, HappyFares), rebuilt in our own design: deep teal and saffron palette, hand-drawn mode icons, no copied text or assets. See `replica/recon.md`.

| | |
|---|---|
| ![Search results](docs/screenshots/2-results.jpg) | ![Price index](docs/screenshots/3-price-index.jpg) |
| ![Cheapest fares](docs/screenshots/4-cheapest-fares.jpg) | ![Data & method](docs/screenshots/5-data-method.jpg) |

## Current status (honest, 2026-11-27)
| Part | Status |
|---|---|
| Flight fares | **LIVE**, from ixigo's public `/cheap-flights/` route pages (robots.txt allows them; full terms of use not reviewed) |
| Train and bus fares | **SAMPLE**: simulated and labelled in the UI. No permitted live source found yet |
| Weights | Placeholders (flight 30%, train 50%, bus 20%; route weights by traffic guess) |
| Tests and checks | 15 tests pass. Ruff, Bandit, ESLint, Prettier clean. pip-audit and npm audit: 0 known vulnerabilities. GitHub CI run **passed** |
| End-to-end | **Verified locally** against the Neon database: pipeline ran 3 times (272 rows per run, status ok). All 7 endpoints and error cases tested. All 3 screens checked in a browser at desktop and phone width |
| Index movement | Moving: run 3 (28 Nov) gave overall 99.49, flight 99.57 (live), 7 days ahead |
| Speed | 2–3 s per API call from India (DB in US East). Not yet measured from Render |
| Code on GitHub | Yes, private repo `sujay-gsv/travel-price-index` |
| Scheduled collection | **Not running yet**: the `DATABASE_URL` GitHub secret is not saved. Until it is, the job skips with a warning |
| Online website | **Not deployed yet** (Render + Vercel steps below) |

## Tech stack
Python 3.12 · FastAPI · pg8000 · PostgreSQL (Neon) · GitHub Actions cron · React 18 + Vite 6 + Chart.js · Render (API) · Vercel (frontend). Each choice is explained in `docs/TECH_STACK.md`.

## Architecture
```
GitHub Actions (every 3h) → scrapers → clean → PostgreSQL → index calculator → PostgreSQL
User → React (Vercel) → FastAPI (Render, read-only) → PostgreSQL
```
Full diagram: `docs/ARCHITECTURE.md`.

## Where everything is
```
travel-price-index/
├── backend/
│   ├── app/main.py                  # API endpoints
│   ├── app/db.py                    # database connection + small connection pool
│   ├── app/init_db.py               # creates tables + loads basket
│   └── app/pipeline/
│       ├── run.py                   # scrape → clean → store → calculate
│       ├── sources/ixigo_flights.py # LIVE flight scraper
│       ├── sources/sample.py        # SAMPLE train + bus data
│       ├── clean.py                 # validation + de-duplication
│       └── index_calc.py            # index formula
├── frontend/src/                    # React dashboard (3 screens in components/)
├── database/schema.sql, seed.sql    # tables, indexes, basket
├── tests/                           # pipeline + API tests
├── scripts/                         # setup, init-db, run, check (PowerShell)
├── docs/                            # research, design, API, security, Q&A, screenshots
├── .github/workflows/               # 3-hourly pipeline + CI checks
├── .vscode/                         # extensions, format on save, run configs
└── render.yaml                      # backend hosting config
```

## Run locally (Windows)
Needs Python 3.12+ and Node 20+.
```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1     # venv + packages + backend\.env
# put your Neon connection string after DATABASE_URL= in backend\.env
powershell -ExecutionPolicy Bypass -File scripts\init-db.ps1   # tables + first price collection
powershell -ExecutionPolicy Bypass -File scripts\run.ps1       # API :8000 + dashboard :5173
```
In VS Code: open the folder, install the recommended extensions, then Run and Debug → **Full stack**.

macOS/Linux: same steps by hand. In `backend`: `python -m venv .venv`, `.venv/bin/pip install -r requirements.txt`, `python -m app.init_db`, `python -m app.pipeline.run`, `uvicorn app.main:app --reload`. In `frontend`: `npm ci && npm run dev`.

## Environment variables
| Variable | Where | Meaning |
|---|---|---|
| `DATABASE_URL` | backend/.env, GitHub secret, Render | Postgres URL with `sslmode=require` |
| `CORS_ORIGINS` | backend/.env, Render | Comma-separated frontend URLs allowed to call the API |
| `VITE_API_URL` | frontend, Vercel | Backend base URL (default `http://localhost:8000`) |

## API summary
`/api/health` · `/api/index/latest` · `/api/index/history` · `/api/pairs` · `/api/compare` · `/api/routes` · `/api/status`. Contract: `docs/API.md`. Live docs at `{API}/docs`.

## Deploy (free)
1. ✅ Code pushed to GitHub (private).
2. ✅ Neon database created, tables loaded.
3. ⬜ **GitHub** → Settings → Secrets and variables → Actions → New repository secret `DATABASE_URL`. Then Actions → "Collect prices and update index" → Run workflow.
4. ⬜ **Render** → New → Blueprint → pick the repo (uses `render.yaml`). Set `DATABASE_URL`, and `CORS_ORIGINS` = your Vercel URL.
5. ⬜ **Vercel** → import the repo, root directory `frontend`, env `VITE_API_URL` = your Render URL.

## Checks
```powershell
powershell -ExecutionPolicy Bypass -File scripts\check.ps1   # ruff, format, bandit, pip-audit, pytest, eslint, prettier, npm audit, build
```

## Team
_Add names here._
