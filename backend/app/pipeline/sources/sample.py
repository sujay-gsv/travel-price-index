"""SAMPLE (simulated) train and bus fares.

No train or bus source we checked allows automated access to its fare pages
(see docs/RESEARCH.md). Until one does, these modes use simulated fares so the
full pipeline can run. Every row is stored against a source with
is_sample = TRUE, and the dashboard labels it "SAMPLE". Never present it as real.

Fares are distance x a per-km rate, with small random movement per run.
"""

import random
from datetime import date, datetime, timedelta

from app.pipeline.models import LEAD_BUCKETS, PriceRow, Route

# Rough per-km rates in INR, a simplification for simulation only.
TRAIN_CLASSES = {"SL": 0.45, "3A": 1.20, "2A": 1.75}
BUS_TYPES = {"Non-AC Seater": 1.0, "AC Seater": 1.35, "AC Sleeper": 1.8}
BUS_OPERATORS = ["Operator A", "Operator B", "Operator C"]


def _rng(route: Route, now: datetime) -> random.Random:
    # One seed per route per 3-hour slot: repeat runs in a slot give the same prices.
    slot = now.strftime("%Y%m%d") + str(now.hour // 3)
    return random.Random(f"{route.mode}-{route.id}-{slot}")  # noqa: S311  # nosec B311 (simulation, not security)


def train_rows(routes: list[Route], today: date, now: datetime) -> list[PriceRow]:
    rows = []
    for route in routes:
        rng = _rng(route, now)
        for lead in LEAD_BUCKETS:
            travel = today + timedelta(days=lead)
            for cls, rate in TRAIN_CLASSES.items():
                # Train fares are mostly fixed: only small movement (dynamic-fare trains).
                price = route.distance_km * rate * rng.uniform(0.98, 1.06)
                rows.append(PriceRow(route.id, travel, lead, round(price), "Indian Railways", cls))
    return rows


def bus_rows(routes: list[Route], today: date, now: datetime) -> list[PriceRow]:
    rows = []
    for route in routes:
        rng = _rng(route, now)
        for lead in LEAD_BUCKETS:
            travel = today + timedelta(days=lead)
            weekend = 1.12 if travel.weekday() >= 4 else 1.0
            for operator in BUS_OPERATORS:
                for bus_type, rate in BUS_TYPES.items():
                    price = route.distance_km * rate * weekend * rng.uniform(0.88, 1.15)
                    rows.append(PriceRow(route.id, travel, lead, round(price), operator, bus_type))
    return rows
