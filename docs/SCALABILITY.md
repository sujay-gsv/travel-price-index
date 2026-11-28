# Scalability

## Today (hackathon)
24 routes, 272 price rows per run, 8 runs a day: about 2,200 rows a day, about 800,000 a year. Postgres handles that easily with the indexes we have.

## Built now (cheap wins)
- **Indexes** on every hot query (see DATABASE.md). No full-table scans for the dashboard.
- **Pagination** on `/api/routes` (max 100 per page) and **limits** on history and status.
- **No N+1 queries:** each endpoint is a single SQL query, or two at most.
- **Pipeline separate from the API:** scraping load never slows the website.
- **Pre-computed index:** the API reads stored `index_values` and doesn't recalculate on every request.
- **Connection pool:** the API reuses up to 5 open database connections instead of opening a new encrypted connection per request (`backend/app/db.py`, `Pool`).
- **Batched writes:** the pipeline stores all prices of a source, and all base prices, in one database round trip each (run time went from 86 s to 44 s).

## 10x (240 routes, more sources)
- Run scrapers **in parallel per source** (GitHub Actions matrix, or one worker per source).
- Add **HTTP caching** (`Cache-Control: max-age=300`) on index endpoints. The data only changes every 3 hours.
- Use Neon's **connection pooler** URL so many API instances share connections.

## 100x (thousands of routes, many users)
- Move scraping to a **job queue** (for example Redis + RQ or Celery) with retries and per-site rate limits.
- **Partition `price_observations` by month**, and keep raw rows for 90 days, then only daily medians (a rollup table).
- **Read replica** for the API. Put a CDN in front of the frontend (Vercel already does) and cache API responses.
- **Rate limiting** on the public API (for example 60 requests/minute per IP).
- Run the API on several instances behind a load balancer. It's stateless, so it scales horizontally.

## What is not done
Caching headers, a queue, partitioning and rate limiting are documented here but not built.
