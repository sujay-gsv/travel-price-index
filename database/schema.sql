-- Travel Price Index schema (PostgreSQL 15+). Safe to run more than once.

CREATE TABLE IF NOT EXISTS modes (
    id      SMALLSERIAL PRIMARY KEY,
    code    TEXT NOT NULL UNIQUE CHECK (code IN ('flight', 'train', 'bus')),
    name    TEXT NOT NULL,
    weight  NUMERIC(5, 3) NOT NULL CHECK (weight > 0)
);

CREATE TABLE IF NOT EXISTS cities (
    id     SMALLSERIAL PRIMARY KEY,
    code   TEXT NOT NULL UNIQUE,
    name   TEXT NOT NULL,
    state  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS routes (
    id           SERIAL PRIMARY KEY,
    origin_id    SMALLINT NOT NULL REFERENCES cities (id),
    dest_id      SMALLINT NOT NULL REFERENCES cities (id),
    mode_id      SMALLINT NOT NULL REFERENCES modes (id),
    distance_km  INTEGER NOT NULL CHECK (distance_km > 0),
    weight       NUMERIC(6, 3) NOT NULL DEFAULT 1 CHECK (weight > 0),
    active       BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (origin_id, dest_id, mode_id),
    CHECK (origin_id <> dest_id)
);

CREATE TABLE IF NOT EXISTS sources (
    id         SMALLSERIAL PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE,
    mode_id    SMALLINT NOT NULL REFERENCES modes (id),
    kind       TEXT NOT NULL CHECK (kind IN ('api', 'scrape', 'sample')),
    is_sample  BOOLEAN NOT NULL,
    url        TEXT
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id           BIGSERIAL PRIMARY KEY,
    started_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at  TIMESTAMPTZ,
    status       TEXT NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'ok', 'partial', 'failed'))
);

CREATE TABLE IF NOT EXISTS source_runs (
    id               BIGSERIAL PRIMARY KEY,
    pipeline_run_id  BIGINT NOT NULL REFERENCES pipeline_runs (id),
    source_id        SMALLINT NOT NULL REFERENCES sources (id),
    started_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at      TIMESTAMPTZ,
    status           TEXT NOT NULL CHECK (status IN ('ok', 'partial', 'failed')),
    rows_saved       INTEGER NOT NULL DEFAULT 0,
    error            TEXT
);

CREATE TABLE IF NOT EXISTS price_observations (
    id               BIGSERIAL PRIMARY KEY,
    pipeline_run_id  BIGINT NOT NULL REFERENCES pipeline_runs (id),
    route_id         INTEGER NOT NULL REFERENCES routes (id),
    source_id        SMALLINT NOT NULL REFERENCES sources (id),
    travel_date      DATE NOT NULL,
    lead_days        SMALLINT NOT NULL CHECK (lead_days BETWEEN 0 AND 365),
    price_inr        NUMERIC(10, 2) NOT NULL CHECK (price_inr > 0),
    operator         TEXT,
    fare_class       TEXT,
    observed_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS base_prices (
    route_id    INTEGER NOT NULL REFERENCES routes (id),
    lead_days   SMALLINT NOT NULL,
    base_price  NUMERIC(10, 2) NOT NULL CHECK (base_price > 0),
    set_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (route_id, lead_days)
);

CREATE TABLE IF NOT EXISTS index_values (
    id               BIGSERIAL PRIMARY KEY,
    pipeline_run_id  BIGINT NOT NULL REFERENCES pipeline_runs (id),
    scope            TEXT NOT NULL CHECK (scope IN ('overall', 'mode')),
    mode_id          SMALLINT REFERENCES modes (id),
    lead_days        SMALLINT NOT NULL,
    value            NUMERIC(8, 2) NOT NULL,
    routes_used      INTEGER NOT NULL,
    computed_at      TIMESTAMPTZ NOT NULL,
    CHECK ((scope = 'overall' AND mode_id IS NULL) OR (scope = 'mode' AND mode_id IS NOT NULL))
);

CREATE INDEX IF NOT EXISTS idx_obs_run_route ON price_observations (pipeline_run_id, route_id);
CREATE INDEX IF NOT EXISTS idx_obs_route_run ON price_observations (route_id, pipeline_run_id DESC);
CREATE INDEX IF NOT EXISTS idx_index_lookup ON index_values (lead_days, scope, mode_id, computed_at DESC);
CREATE INDEX IF NOT EXISTS idx_source_runs_started ON source_runs (started_at DESC);
