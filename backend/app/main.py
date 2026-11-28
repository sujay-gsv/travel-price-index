"""Read-only JSON API for the dashboard. Contract: docs/API.md"""

import logging
import os
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import AfterValidator

from app.db import Pool
from app.pipeline.models import LEAD_BUCKETS

log = logging.getLogger("api")
app = FastAPI(title="India Travel Price Index API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _valid_lead(value: int) -> int:
    if value not in LEAD_BUCKETS:
        raise ValueError(f"must be one of {sorted(LEAD_BUCKETS)}")
    return value


# Query strings arrive as text; a plain int converts "7" -> 7, then we check the allowed values.
LeadDays = Annotated[int, Query(), AfterValidator(_valid_lead)]


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


@app.exception_handler(HTTPException)
async def http_error(_: Request, exc: HTTPException):
    code = {404: "not_found", 400: "bad_request"}.get(exc.status_code, "error")
    return _error(exc.status_code, code, str(exc.detail))


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    where = ".".join(str(p) for p in first.get("loc", []))
    return _error(422, "bad_request", f"{where}: {first.get('msg', 'invalid input')}")


@app.exception_handler(Exception)
async def server_error(_: Request, exc: Exception):
    log.exception("unhandled error")
    return _error(500, "server_error", "Something went wrong on the server")


_pool = Pool(size=5)


def query(sql: str, params: tuple = ()) -> list[dict]:
    return _pool.query(sql, params)


def _num(value) -> float | None:
    return None if value is None else round(float(value), 2)


def _bucket(lead_days: int) -> tuple[int, int]:
    return LEAD_BUCKETS[lead_days]


@app.get("/api/health")
def health():
    query("SELECT 1")
    return {"status": "ok", "db": "ok"}


@app.get("/api/index/latest")
def index_latest(lead_days: LeadDays = 7):
    rows = query(
        """
        WITH runs AS (
            SELECT pipeline_run_id, max(computed_at) AS at
            FROM index_values WHERE lead_days = %s
            GROUP BY pipeline_run_id ORDER BY at DESC LIMIT 2
        )
        SELECT iv.pipeline_run_id, iv.scope, m.code AS mode, iv.value, iv.computed_at
        FROM index_values iv
        JOIN runs ON runs.pipeline_run_id = iv.pipeline_run_id
        LEFT JOIN modes m ON m.id = iv.mode_id
        WHERE iv.lead_days = %s
        ORDER BY iv.computed_at DESC
        """,
        (lead_days, lead_days),
    )
    if not rows:
        raise HTTPException(404, "No index has been calculated yet. Run the pipeline first.")
    latest_run = rows[0]["pipeline_run_id"]
    latest = {r["mode"] or "overall": r for r in rows if r["pipeline_run_id"] == latest_run}
    previous = {r["mode"] or "overall": r for r in rows if r["pipeline_run_id"] != latest_run}
    sample_modes = {
        r["mode"]
        for r in query(
            """SELECT m.code AS mode FROM sources s JOIN modes m ON m.id = s.mode_id
               GROUP BY m.code HAVING bool_and(s.is_sample)"""
        )
    }

    def entry(key: str) -> dict:
        now, before = latest.get(key), previous.get(key)
        value = _num(now["value"]) if now else None
        change = round(value - float(before["value"]), 2) if now and before else None
        return {"value": value, "change": change}

    return {
        "lead_days": lead_days,
        "computed_at": rows[0]["computed_at"].isoformat(),
        "overall": entry("overall"),
        "modes": [{"mode": m, **entry(m), "is_sample": m in sample_modes} for m in ("flight", "train", "bus")],
    }


@app.get("/api/index/history")
def index_history(
    scope: Literal["overall", "mode"] = "overall",
    mode: Literal["flight", "train", "bus"] | None = None,
    lead_days: LeadDays = 7,
    limit: int = Query(200, ge=1, le=500),
):
    if scope == "mode" and mode is None:
        raise HTTPException(400, "mode is required when scope=mode")
    if scope == "overall":
        rows = query(
            """SELECT computed_at, value FROM index_values
               WHERE scope = 'overall' AND lead_days = %s ORDER BY computed_at DESC LIMIT %s""",
            (lead_days, limit),
        )
    else:
        rows = query(
            """SELECT iv.computed_at, iv.value FROM index_values iv JOIN modes m ON m.id = iv.mode_id
               WHERE iv.scope = 'mode' AND m.code = %s AND iv.lead_days = %s
               ORDER BY iv.computed_at DESC LIMIT %s""",
            (mode, lead_days, limit),
        )
    points = [{"computed_at": r["computed_at"].isoformat(), "value": _num(r["value"])} for r in reversed(rows)]
    return {"points": points}


@app.get("/api/pairs")
def pairs():
    rows = query(
        """SELECT DISTINCT o.code AS origin, o.name AS origin_name, d.code AS dest, d.name AS dest_name
           FROM routes r JOIN cities o ON o.id = r.origin_id JOIN cities d ON d.id = r.dest_id
           WHERE r.active ORDER BY o.name, d.name"""
    )
    return {"pairs": rows}


@app.get("/api/compare")
def compare(
    origin: str = Query(..., min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    dest: str = Query(..., min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    lead_days: LeadDays = 7,
):
    origin, dest = origin.upper(), dest.upper()
    lo, hi = _bucket(lead_days)
    rows = query(
        """
        WITH r AS (
            SELECT r.id, m.code AS mode FROM routes r
            JOIN cities o ON o.id = r.origin_id JOIN cities d ON d.id = r.dest_id JOIN modes m ON m.id = r.mode_id
            WHERE o.code = %s AND d.code = %s AND r.active
        ),
        last AS (
            SELECT po.route_id, max(po.pipeline_run_id) AS run_id
            FROM price_observations po JOIN r ON r.id = po.route_id GROUP BY po.route_id
        )
        SELECT r.mode,
               percentile_cont(0.5) WITHIN GROUP (ORDER BY po.price_inr) AS median_inr,
               min(po.price_inr) AS min_inr, max(po.observed_at) AS observed_at,
               bool_and(s.is_sample) AS is_sample
        FROM r
        JOIN last ON last.route_id = r.id
        JOIN price_observations po ON po.route_id = r.id AND po.pipeline_run_id = last.run_id
        JOIN sources s ON s.id = po.source_id
        WHERE po.lead_days BETWEEN %s AND %s
        GROUP BY r.mode ORDER BY median_inr
        """,
        (origin, dest, lo, hi),
    )
    if not rows and not query(
        """SELECT 1 FROM routes r JOIN cities o ON o.id = r.origin_id JOIN cities d ON d.id = r.dest_id
           WHERE o.code = %s AND d.code = %s LIMIT 1""",
        (origin, dest),
    ):
        raise HTTPException(404, f"No routes for {origin} to {dest}")
    return {
        "origin": origin,
        "dest": dest,
        "lead_days": lead_days,
        "options": [
            {
                "mode": r["mode"],
                "median_inr": _num(r["median_inr"]),
                "min_inr": _num(r["min_inr"]),
                "observed_at": r["observed_at"].isoformat(),
                "is_sample": r["is_sample"],
            }
            for r in rows
        ],
    }


@app.get("/api/routes")
def routes(
    mode: Literal["flight", "train", "bus"] | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    lo, hi = _bucket(7)
    total = query(
        """SELECT count(*) AS n FROM routes r JOIN modes m ON m.id = r.mode_id
           WHERE r.active AND (%s::text IS NULL OR m.code = %s)""",
        (mode, mode),
    )[0]["n"]
    rows = query(
        """
        WITH page AS (
            SELECT r.id, o.code AS origin, d.code AS dest, m.code AS mode, r.weight
            FROM routes r JOIN cities o ON o.id = r.origin_id JOIN cities d ON d.id = r.dest_id
            JOIN modes m ON m.id = r.mode_id
            WHERE r.active AND (%s::text IS NULL OR m.code = %s)
            ORDER BY r.id LIMIT %s OFFSET %s
        ),
        last AS (
            SELECT po.route_id, max(po.pipeline_run_id) AS run_id
            FROM price_observations po JOIN page ON page.id = po.route_id GROUP BY po.route_id
        )
        SELECT page.*, (
            SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY po.price_inr)
            FROM price_observations po
            WHERE po.route_id = page.id AND po.pipeline_run_id = last.run_id AND po.lead_days BETWEEN %s AND %s
        ) AS latest_median_inr
        FROM page LEFT JOIN last ON last.route_id = page.id
        ORDER BY page.id
        """,
        (mode, mode, page_size, (page - 1) * page_size, lo, hi),
    )
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [{**r, "weight": _num(r["weight"]), "latest_median_inr": _num(r["latest_median_inr"])} for r in rows],
    }


@app.get("/api/index/stats")
def index_stats(lead_days: LeadDays = 7):
    """Latest, previous, highest and lowest reading for the overall index and each mode."""
    rows = query(
        """
        WITH s AS (
            SELECT COALESCE(m.code, 'overall') AS series, iv.value, iv.computed_at
            FROM index_values iv LEFT JOIN modes m ON m.id = iv.mode_id
            WHERE iv.lead_days = %s
        ),
        ranked AS (
            SELECT series, value, computed_at,
                   row_number() OVER (PARTITION BY series ORDER BY computed_at DESC) AS rn_time,
                   row_number() OVER (PARTITION BY series ORDER BY value DESC, computed_at DESC) AS rn_high,
                   row_number() OVER (PARTITION BY series ORDER BY value ASC, computed_at DESC) AS rn_low,
                   count(*) OVER (PARTITION BY series) AS readings
            FROM s
        )
        SELECT * FROM ranked WHERE rn_time <= 2 OR rn_high = 1 OR rn_low = 1
        """,
        (lead_days,),
    )
    series: dict[str, dict] = {}
    for r in rows:
        point = {"value": _num(r["value"]), "at": r["computed_at"].isoformat()}
        entry = series.setdefault(
            r["series"], {"latest": None, "previous": None, "highest": None, "lowest": None, "readings": r["readings"]}
        )
        if r["rn_time"] == 1:
            entry["latest"] = point
        if r["rn_time"] == 2:
            entry["previous"] = point
        if r["rn_high"] == 1:
            entry["highest"] = point
        if r["rn_low"] == 1:
            entry["lowest"] = point
    order = ["overall", "flight", "train", "bus"]
    return {"lead_days": lead_days, "series": [{"series": k, **series[k]} for k in order if k in series]}


_FARES_SQL = """
    WITH last AS (
        SELECT route_id, max(pipeline_run_id) AS run_id FROM price_observations GROUP BY route_id
    ),
    agg AS (
        SELECT po.route_id,
               percentile_cont(0.5) WITHIN GROUP (ORDER BY po.price_inr)
                   FILTER (WHERE po.lead_days BETWEEN %s AND %s) AS median_7,
               min(po.price_inr) FILTER (WHERE po.lead_days BETWEEN %s AND %s) AS min_7,
               percentile_cont(0.5) WITHIN GROUP (ORDER BY po.price_inr)
                   FILTER (WHERE po.lead_days BETWEEN %s AND %s) AS median_30,
               bool_and(s.is_sample) AS is_sample,
               max(po.observed_at) AS observed_at
        FROM price_observations po
        JOIN last ON last.route_id = po.route_id AND last.run_id = po.pipeline_run_id
        JOIN sources s ON s.id = po.source_id
        GROUP BY po.route_id
    )
    SELECT r.id, o.code AS origin, o.name AS origin_name, d.code AS dest, d.name AS dest_name, m.code AS mode,
           agg.median_7, agg.min_7, agg.median_30, agg.is_sample, agg.observed_at
    FROM routes r
    JOIN cities o ON o.id = r.origin_id
    JOIN cities d ON d.id = r.dest_id
    JOIN modes m ON m.id = r.mode_id
    JOIN agg ON agg.route_id = r.id
    WHERE r.active AND agg.median_7 IS NOT NULL AND (%s::text IS NULL OR m.code = %s)
"""
# Two fixed query strings (no SQL built from user input): the sort only picks one of them.
_FARES_ORDER = {
    "cheapest": _FARES_SQL + " ORDER BY agg.median_7 ASC LIMIT %s",
    "dearest": _FARES_SQL + " ORDER BY agg.median_7 DESC LIMIT %s",
}


@app.get("/api/fares")
def fares(
    mode: Literal["flight", "train", "bus"] | None = None,
    sort: Literal["cheapest", "dearest"] = "cheapest",
    limit: int = Query(10, ge=1, le=50),
):
    """Latest typical fare per route, for travel ~7 and ~30 days ahead, plus the book-early difference."""
    (lo7, hi7), (lo30, hi30) = LEAD_BUCKETS[7], LEAD_BUCKETS[30]
    rows = query(_FARES_ORDER[sort], (lo7, hi7, lo7, hi7, lo30, hi30, mode, mode, limit))
    items = []
    for r in rows:
        m7, m30 = _num(r["median_7"]), _num(r["median_30"])
        # Positive = booking 30 days ahead costs more than 7 days ahead; negative = booking early saves.
        diff = round((m30 - m7) / m7 * 100, 1) if m7 and m30 is not None else None
        items.append(
            {
                "id": r["id"],
                "origin": r["origin"],
                "origin_name": r["origin_name"],
                "dest": r["dest"],
                "dest_name": r["dest_name"],
                "mode": r["mode"],
                "median_7_inr": m7,
                "min_7_inr": _num(r["min_7"]),
                "median_30_inr": m30,
                "early_vs_late_pct": diff,
                "is_sample": r["is_sample"],
                "observed_at": r["observed_at"].isoformat(),
            }
        )
    return {"mode": mode, "sort": sort, "items": items}


@app.get("/api/status")
def status(limit: int = Query(20, ge=1, le=100)):
    rows = query(
        """SELECT s.name AS source, s.is_sample, sr.status, sr.rows_saved, sr.started_at, sr.error
           FROM source_runs sr JOIN sources s ON s.id = sr.source_id
           ORDER BY sr.started_at DESC LIMIT %s""",
        (limit,),
    )
    return {"runs": [{**r, "started_at": r["started_at"].isoformat()} for r in rows]}
