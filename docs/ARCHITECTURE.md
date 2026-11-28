# Architecture

```mermaid
flowchart LR
    subgraph Sources["Price sources"]
        F[Flight source]
        T[Train fare table]
        B[Bus source]
    end

    subgraph GH["GitHub Actions (cron, every 3 h)"]
        S[Scrapers<br/>one adapter per mode]
        C[Cleaner<br/>validate + dedupe]
        I[Index calculator]
    end

    DB[(PostgreSQL<br/>Neon)]
    API[FastAPI backend<br/>Render]
    UI[React dashboard<br/>Vercel]
    U((User))

    F --> S
    T --> S
    B --> S
    S --> C --> DB
    DB --> I --> DB
    U --> UI -->|HTTPS JSON| API -->|SQL read only| DB
```

## Components

| Component | Job | Code |
|---|---|---|
| Scrapers | One adapter per source. Each returns a list of price rows in one common shape. Polite: slow, respects robots.txt. | `backend/app/pipeline/sources/` |
| Cleaner | Drops broken rows (missing price, price outside a sane range), removes duplicates, maps city codes. | `backend/app/pipeline/clean.py` |
| Index calculator | Turns raw prices into index numbers (method below) and stores them. | `backend/app/pipeline/index_calc.py` |
| Pipeline runner | Runs scrape → clean → store → calculate, and logs each run in `pipeline_runs` and `source_runs`. | `backend/app/pipeline/run.py` |
| Database | Stores routes, every price observation and every calculated index value. | `database/schema.sql` |
| Backend API | Read-only JSON API for the dashboard. No public write endpoints. Reuses database connections through a small pool. | `backend/app/main.py` |
| Dashboard | Shows the overall index, per-mode indexes, history chart, route comparison and data status. | `frontend/` |
| Scheduler | GitHub Actions runs the pipeline every 3 hours. | `.github/workflows/pipeline.yml` |

## Why the pipeline is separate from the API

The scrapers write and the API only reads. If a scraper crashes or is blocked, the website still works and shows the last good data.
It also means the API has no write endpoint that an attacker could abuse.

## Index method (what judges will ask about)

It's a fixed-basket index, the same idea as the CPI (Laspeyres type).

1. **Basket:** a fixed list of routes, each for flight, train and bus, with a weight.
2. **Fixed booking window:** prices are collected for travel **7 days ahead** and **30 days ahead**, because the price depends on how early you book.
3. **Route price for a run:** the **median** of all fares seen for that route in that run. The median ignores one strange outlier fare.
4. **Base price:** the route's median price in the base period (the first day of collection).
5. **Price relative:** `today's median ÷ base median`.
6. **Mode index:** `100 × Σ(weight × relative) ÷ Σ(weight)` over that mode's routes.
7. **Overall index:** weighted average of the three mode indexes, using each mode's share of trips.
8. **Missing data:** if a mode has no prices in a run (for example the source blocked us), its last index value is carried forward, so the overall index does not jump for a reason that is not a price change. Carried values are stored with `routes_used = 0`.

Index 100 = same as the base period. 112 = 12% more expensive.

**Assumption to say out loud:** route and mode weights are placeholders for the hackathon. In production they would come from DGCA passenger data, Indian Railways statistics and bus operator data.

## Request flow (one example)

User opens the dashboard → React calls `GET /api/index/latest` → FastAPI runs one indexed SQL query → returns JSON → React draws the cards and chart.

## Build order (under 5 hours)

| Time | Work |
|---|---|
| 0:00–0:30 | Check sources, set up folders |
| 0:30–1:30 | Schema, seed data, scrapers, pipeline |
| 1:30–2:15 | Index calculation and API |
| 2:15–3:15 | Dashboard |
| 3:15–3:45 | End-to-end test, lint, audit |
| 3:45–4:30 | Deploy (your accounts) |
| 4:30–5:00 | README, screenshots, rehearse |
