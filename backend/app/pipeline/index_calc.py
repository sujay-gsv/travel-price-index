"""Fixed-basket price index (Laspeyres type, same idea as the CPI).

relative       = route median price now / route base price
mode index     = 100 x sum(weight x relative) / sum(weight)   over that mode's routes
overall index  = weighted average of mode indexes, using mode weights
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RoutePrice:
    route_id: int
    mode: str
    weight: float
    median_price: float


def mode_indexes(prices: list[RoutePrice], base: dict[int, float]) -> dict[str, tuple[float, int]]:
    """Return {mode: (index value, routes used)}. Routes without a base price are skipped."""
    sums: dict[str, list[float]] = {}
    for p in prices:
        b = base.get(p.route_id)
        if not b:
            continue
        acc = sums.setdefault(p.mode, [0.0, 0.0, 0])
        acc[0] += p.weight * (p.median_price / b)
        acc[1] += p.weight
        acc[2] += 1
    return {m: (round(100 * s / w, 2), int(n)) for m, (s, w, n) in sums.items() if w > 0}


def carry_forward(
    modes: dict[str, tuple[float, int]], previous: dict[str, float], all_modes: list[str]
) -> dict[str, tuple[float, int]]:
    """If a mode has no prices this run (e.g. its source was blocked), reuse its last index value.

    Without this the overall index would jump just because a mode is missing, not because
    prices moved. Statistics offices do the same ("carry forward" imputation).
    A carried value is marked with routes_used = 0.
    """
    filled = dict(modes)
    for mode in all_modes:
        if mode not in filled and mode in previous:
            filled[mode] = (previous[mode], 0)
    return filled


def overall_index(modes: dict[str, tuple[float, int]], mode_weights: dict[str, float]) -> float | None:
    """Weighted average of the modes that have data. Weights are re-scaled to the modes present."""
    present = {m: v for m, (v, _) in modes.items() if mode_weights.get(m)}
    if not present:
        return None
    total_w = sum(mode_weights[m] for m in present)
    return round(sum(mode_weights[m] * v for m, v in present.items()) / total_w, 2)
