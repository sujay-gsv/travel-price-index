"""Validate and de-duplicate price rows before they reach the database."""

from app.pipeline.models import PriceRow

# Anything outside these ranges is treated as a broken value, not a real fare.
SANE_RANGE_INR = {
    "flight": (500, 200_000),
    "train": (50, 20_000),
    "bus": (100, 20_000),
}


def clean(rows: list[PriceRow], mode: str) -> tuple[list[PriceRow], int]:
    """Return (clean rows, number dropped)."""
    lo, hi = SANE_RANGE_INR[mode]
    seen = set()
    kept = []
    for row in rows:
        if not (lo <= row.price_inr <= hi) or row.lead_days < 0:
            continue
        key = (row.route_id, row.travel_date, row.operator, row.fare_class)
        if key in seen:
            continue
        seen.add(key)
        kept.append(row)
    return kept, len(rows) - len(kept)
