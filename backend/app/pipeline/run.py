"""Pipeline: scrape -> clean -> store -> calculate index. Run with:  python -m app.pipeline.run"""

import logging
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta, timezone

from app.db import connect, fetch_all
from app.pipeline.clean import clean
from app.pipeline.index_calc import RoutePrice, carry_forward, mode_indexes, overall_index
from app.pipeline.models import LEAD_BUCKETS, PriceRow, Route
from app.pipeline.sources import ixigo_flights, sample

IST = timezone(timedelta(hours=5, minutes=30))
log = logging.getLogger("pipeline")

Fetcher = Callable[[list[Route], date, datetime], tuple[list[PriceRow], list[str]]]

SOURCES: dict[str, Fetcher] = {
    "ixigo-cheap-flights": lambda routes, today, now: ixigo_flights.fetch(routes, today),
    "sample-train": lambda routes, today, now: (sample.train_rows(routes, today, now), []),
    "sample-bus": lambda routes, today, now: (sample.bus_rows(routes, today, now), []),
}

# Booking windows are passed as array parameters, so no SQL is built from strings.
_MEDIANS_SQL = """
    SELECT r.id AS route_id, m.code AS mode, r.weight, w.bucket,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY po.price_inr) AS median
    FROM price_observations po
    JOIN routes r ON r.id = po.route_id
    JOIN modes m ON m.id = r.mode_id
    JOIN unnest(%s::int[], %s::int[], %s::int[]) AS w (bucket, lo, hi) ON po.lead_days BETWEEN w.lo AND w.hi
    WHERE po.pipeline_run_id = %s AND r.active
    GROUP BY r.id, m.code, r.weight, w.bucket
"""

_INSERT_INDEX = """
    INSERT INTO index_values (pipeline_run_id, scope, mode_id, lead_days, value, routes_used, computed_at)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
"""


def _insert_rows(cur, run_id: int, source_id: int, rows: list[PriceRow]) -> None:
    if not rows:
        return
    cur.execute(
        """
        INSERT INTO price_observations
            (pipeline_run_id, source_id, route_id, travel_date, lead_days, price_inr, operator, fare_class)
        SELECT %s, %s, * FROM unnest(%s::int[], %s::date[], %s::smallint[], %s::numeric[], %s::text[], %s::text[])
        """,
        (
            run_id,
            source_id,
            [r.route_id for r in rows],
            [r.travel_date for r in rows],
            [r.lead_days for r in rows],
            [r.price_inr for r in rows],
            [r.operator for r in rows],
            [r.fare_class for r in rows],
        ),
    )


def _run_source(conn, run_id: int, src: dict, routes: list[Route], today: date, now: datetime) -> bool:
    cur = conn.cursor()
    started = datetime.now(UTC)
    try:
        raw, errors = SOURCES[src["name"]](routes, today, now)
        rows, dropped = clean(raw, src["mode"])
        _insert_rows(cur, run_id, src["id"], rows)
        if dropped:
            errors.append(f"{dropped} invalid or duplicate rows dropped")
        status = "ok" if not errors else ("partial" if rows else "failed")
        error = "; ".join(errors)[:2000] or None
    except Exception as exc:  # one source failing must not stop the others
        conn.rollback()
        log.exception("source %s failed", src["name"])
        rows, status, error = [], "failed", str(exc)[:2000]
    cur.execute(
        """INSERT INTO source_runs (pipeline_run_id, source_id, started_at, finished_at, status, rows_saved, error)
           VALUES (%s, %s, %s, now(), %s, %s, %s)""",
        (run_id, src["id"], started, status, len(rows), error),
    )
    conn.commit()
    log.info("%s: %s, %d rows %s", src["name"], status, len(rows), error or "")
    return status != "failed"


def _calculate_index(conn, run_id: int) -> None:
    cur = conn.cursor()
    buckets = list(LEAD_BUCKETS)
    medians = fetch_all(
        conn,
        _MEDIANS_SQL,
        (buckets, [LEAD_BUCKETS[b][0] for b in buckets], [LEAD_BUCKETS[b][1] for b in buckets], run_id),
    )
    # The first price we ever see for a route + window becomes its base (index = 100).
    # One round trip for all routes (the database is far away, so fewer trips = faster runs).
    cur.execute(
        """INSERT INTO base_prices (route_id, lead_days, base_price)
           SELECT * FROM unnest(%s::int[], %s::smallint[], %s::numeric[]) ON CONFLICT DO NOTHING""",
        ([r["route_id"] for r in medians], [r["bucket"] for r in medians], [r["median"] for r in medians]),
    )
    base_rows = fetch_all(conn, "SELECT route_id, lead_days, base_price FROM base_prices")
    mode_rows = fetch_all(conn, "SELECT id, code, weight FROM modes")
    mode_ids = {m["code"]: m["id"] for m in mode_rows}
    mode_weights = {m["code"]: float(m["weight"]) for m in mode_rows}
    computed_at = datetime.now(UTC)
    last_values = fetch_all(
        conn,
        """SELECT DISTINCT ON (iv.mode_id, iv.lead_days) m.code AS mode, iv.lead_days, iv.value
           FROM index_values iv JOIN modes m ON m.id = iv.mode_id
           WHERE iv.scope = 'mode' AND iv.pipeline_run_id <> %s
           ORDER BY iv.mode_id, iv.lead_days, iv.computed_at DESC""",
        (run_id,),
    )

    for bucket in LEAD_BUCKETS:
        base = {b["route_id"]: float(b["base_price"]) for b in base_rows if b["lead_days"] == bucket}
        prices = [
            RoutePrice(r["route_id"], r["mode"], float(r["weight"]), float(r["median"]))
            for r in medians
            if r["bucket"] == bucket
        ]
        previous = {v["mode"]: float(v["value"]) for v in last_values if v["lead_days"] == bucket}
        modes = carry_forward(mode_indexes(prices, base), previous, list(mode_ids))
        for mode, (value, used) in modes.items():
            cur.execute(_INSERT_INDEX, (run_id, "mode", mode_ids[mode], bucket, value, used, computed_at))
        overall = overall_index(modes, mode_weights)
        if overall is not None:
            used = sum(u for _, u in modes.values())
            cur.execute(_INSERT_INDEX, (run_id, "overall", None, bucket, overall, used, computed_at))
    conn.commit()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    now = datetime.now(IST)
    today = now.date()
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO pipeline_runs DEFAULT VALUES RETURNING id")
        run_id = cur.fetchone()[0]
        conn.commit()

        routes_by_mode: dict[str, list[Route]] = {}
        for r in fetch_all(
            conn,
            """SELECT r.id, o.code AS origin, d.code AS dest, m.code AS mode, r.distance_km
               FROM routes r JOIN cities o ON o.id = r.origin_id JOIN cities d ON d.id = r.dest_id
               JOIN modes m ON m.id = r.mode_id WHERE r.active ORDER BY r.id""",
        ):
            routes_by_mode.setdefault(r["mode"], []).append(Route(**r))
        sources = fetch_all(
            conn, "SELECT s.id, s.name, m.code AS mode FROM sources s JOIN modes m ON m.id = s.mode_id ORDER BY s.id"
        )

        results = [
            _run_source(conn, run_id, src, routes_by_mode.get(src["mode"], []), today, now)
            for src in sources
            if src["name"] in SOURCES
        ]
        _calculate_index(conn, run_id)
        status = "ok" if all(results) else ("partial" if any(results) else "failed")
        cur.execute("UPDATE pipeline_runs SET finished_at = now(), status = %s WHERE id = %s", (status, run_id))
        conn.commit()
        log.info("pipeline run %s finished: %s", run_id, status)
        return 0 if status != "failed" else 1
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
