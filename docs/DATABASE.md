# Database

**Choice:** PostgreSQL (hosted free on Neon). Driver: `pg8000` (pure Python, see TECH_STACK.md).
**Why SQL, not NoSQL:** the data has clear relations (city → route → price), and the index needs joins, medians (`percentile_cont`) and time-range queries. SQL does these in one query. A document database would push that work into application code.

## ER diagram

```mermaid
erDiagram
    MODES ||--o{ ROUTES : has
    CITIES ||--o{ ROUTES : "origin / destination"
    MODES ||--o{ SOURCES : has
    PIPELINE_RUNS ||--o{ SOURCE_RUNS : contains
    SOURCES ||--o{ SOURCE_RUNS : logs
    PIPELINE_RUNS ||--o{ PRICE_OBSERVATIONS : collected
    ROUTES ||--o{ PRICE_OBSERVATIONS : has
    SOURCES ||--o{ PRICE_OBSERVATIONS : provides
    ROUTES ||--o{ BASE_PRICES : "base per window"
    PIPELINE_RUNS ||--o{ INDEX_VALUES : produces
    MODES ||--o{ INDEX_VALUES : "mode scope"

    MODES { smallint id PK  text code UK  text name  numeric weight }
    CITIES { smallint id PK  text code UK  text name  text state }
    ROUTES { int id PK  smallint origin_id FK  smallint dest_id FK  smallint mode_id FK  int distance_km  numeric weight  bool active }
    SOURCES { smallint id PK  text name UK  smallint mode_id FK  text kind  bool is_sample  text url }
    PIPELINE_RUNS { bigint id PK  timestamptz started_at  timestamptz finished_at  text status }
    SOURCE_RUNS { bigint id PK  bigint pipeline_run_id FK  smallint source_id FK  text status  int rows_saved  text error }
    PRICE_OBSERVATIONS { bigint id PK  bigint pipeline_run_id FK  int route_id FK  smallint source_id FK  date travel_date  smallint lead_days  numeric price_inr  text operator  text fare_class  timestamptz observed_at }
    BASE_PRICES { int route_id PK  smallint lead_days PK  numeric base_price  timestamptz set_at }
    INDEX_VALUES { bigint id PK  bigint pipeline_run_id FK  text scope  smallint mode_id FK  smallint lead_days  numeric value  int routes_used  timestamptz computed_at }
```

## Tables

| Table | Purpose |
|---|---|
| `modes` | flight, train, bus, with each mode's weight in the overall index (0.30 / 0.50 / 0.20, placeholders) |
| `cities` | 11 cities: code, name, state |
| `routes` | the basket: 8 city pairs × 3 modes = 24 routes, unique on (origin, dest, mode) |
| `sources` | where prices come from. `kind` = `api`, `scrape` or `sample`. `is_sample` drives the "SAMPLE" badge in the UI. |
| `pipeline_runs` | one row each time the pipeline runs (every 3 hours) |
| `source_runs` | one row per source per run: status, rows saved, errors. Powers the "Data & method" screen. |
| `price_observations` | every fare collected. The biggest table (272 rows per run: 80 flight, 48 train, 144 bus). |
| `base_prices` | the first median price seen per route and booking window, which defines index = 100 |
| `index_values` | calculated index numbers. `scope` = `overall` or `mode`. |

## Data rules enforced by the database

- `CHECK` constraints: positive prices, valid mode codes, valid statuses, origin ≠ destination, overall rows have no mode.
- Foreign keys on every relation, so there are no orphan prices.

## Indexes and why

| Index | Speeds up |
|---|---|
| `price_observations (pipeline_run_id, route_id)` | medians for one run (index calculation) |
| `price_observations (route_id, pipeline_run_id DESC)` | the latest prices for a route (Compare screen) |
| `index_values (lead_days, scope, mode_id, computed_at DESC)` | the latest index and the history chart |
| `source_runs (started_at DESC)` | the data status table |

Files: schema in `database/schema.sql`, seed (basket) in `database/seed.sql`. Apply both with `python -m app.init_db`. It's safe to run more than once.
