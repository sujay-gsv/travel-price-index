"""Shared shapes used by every source adapter."""

from dataclasses import dataclass
from datetime import date

# Fixed booking windows. The index compares like with like:
# "travel about 7 days ahead" and "travel about 30 days ahead".
LEAD_BUCKETS = {7: (5, 9), 30: (28, 32)}


@dataclass(frozen=True)
class Route:
    id: int
    origin: str
    dest: str
    mode: str
    distance_km: int


@dataclass(frozen=True)
class PriceRow:
    route_id: int
    travel_date: date
    lead_days: int
    price_inr: float
    operator: str | None = None
    fare_class: str | None = None


def wanted_lead_days() -> set[int]:
    return {d for lo, hi in LEAD_BUCKETS.values() for d in range(lo, hi + 1)}
