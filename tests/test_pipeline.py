import json
from datetime import date, datetime

import pytest

from app.pipeline.clean import clean
from app.pipeline.index_calc import RoutePrice, carry_forward, mode_indexes, overall_index
from app.pipeline.models import PriceRow, Route
from app.pipeline.sources import ixigo_flights, sample

ROUTE = Route(id=1, origin="DEL", dest="BOM", mode="flight", distance_km=1400)
TODAY = date(2026, 11, 27)


def _page(outlook):
    data = {"props": {"pageProps": {"outlookData": outlook}}}
    return f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script></html>'


def test_ixigo_parse_keeps_only_index_windows():
    html = _page(
        [
            {"date": "28112026", "fare": 10741, "airline": "IndiGo"},  # 1 day ahead: not used
            {"date": "04122026", "fare": 6101, "airline": "IndiGo"},  # 7 days ahead
            {"date": "27122026", "fare": 5500, "airline": "Akasa"},  # 30 days ahead
            {"date": "bad", "fare": 1},  # broken row: skipped
        ]
    )
    rows = ixigo_flights.parse_page(html, ROUTE, TODAY)
    assert [(r.lead_days, r.price_inr, r.operator) for r in rows] == [(7, 6101.0, "IndiGo"), (30, 5500.0, "Akasa")]


def test_ixigo_parse_fails_loudly_when_layout_changes():
    with pytest.raises(ValueError):
        ixigo_flights.parse_page("<html>no data</html>", ROUTE, TODAY)


def test_ixigo_url():
    assert ixigo_flights.route_url(ROUTE) == "https://www.ixigo.com/cheap-flights/new-delhi-mumbai-del-bom"


def test_clean_drops_out_of_range_and_duplicates():
    good = PriceRow(1, TODAY, 7, 5000, "IndiGo")
    rows = [good, good, PriceRow(1, TODAY, 7, 10, "X"), PriceRow(1, TODAY, 7, 999_999, "Y")]
    kept, dropped = clean(rows, "flight")
    assert kept == [good]
    assert dropped == 3


def test_mode_index_is_weighted_ratio_to_base():
    prices = [RoutePrice(1, "flight", 3, 110), RoutePrice(2, "flight", 1, 90), RoutePrice(3, "bus", 1, 50)]
    base = {1: 100, 2: 100, 3: 50}
    result = mode_indexes(prices, base)
    # (3*1.10 + 1*0.90) / 4 = 1.05
    assert result == {"flight": (105.0, 2), "bus": (100.0, 1)}


def test_mode_index_skips_routes_without_base():
    assert mode_indexes([RoutePrice(9, "bus", 1, 50)], {}) == {}


def test_overall_index_rescales_weights_to_modes_present():
    modes = {"flight": (110.0, 8), "bus": (100.0, 8)}
    # train missing: weights 0.3 and 0.2 rescaled -> (0.3*110 + 0.2*100) / 0.5 = 106
    assert overall_index(modes, {"flight": 0.3, "train": 0.5, "bus": 0.2}) == 106.0
    assert overall_index({}, {"flight": 0.3}) is None


def test_missing_mode_is_carried_forward_not_dropped():
    # Flights failed this run; last flight index was 110.
    modes = {"train": (100.0, 8), "bus": (100.0, 8)}
    filled = carry_forward(modes, {"flight": 110.0, "train": 99.0}, ["flight", "train", "bus"])
    assert filled["flight"] == (110.0, 0)  # carried, marked with 0 routes used
    assert filled["train"] == (100.0, 8)  # fresh value wins over the old one
    weights = {"flight": 0.3, "train": 0.5, "bus": 0.2}
    # Overall stays comparable: 0.3*110 + 0.5*100 + 0.2*100 = 103
    assert overall_index(filled, weights) == 103.0


def test_mode_with_no_history_is_not_invented():
    assert carry_forward({}, {}, ["bus"]) == {}


def test_sample_rows_are_repeatable_within_a_slot():
    route = Route(2, "DEL", "JAI", "bus", 280)
    now = datetime(2026, 11, 27, 10, 0)
    assert sample.bus_rows([route], TODAY, now) == sample.bus_rows([route], TODAY, now)
    assert {r.lead_days for r in sample.train_rows([route], TODAY, now)} == {7, 30}
