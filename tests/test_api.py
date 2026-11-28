"""API input handling, tested without a database (the query function is replaced)."""

import pytest
from fastapi.testclient import TestClient

import app.main as api


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api, "query", lambda sql, params=(): [])
    return TestClient(api.app)


@pytest.mark.parametrize("lead", ["7", "30"])
def test_lead_days_from_query_string_is_accepted(client, lead):
    # Regression: "7" arrives as text and used to be rejected with 422.
    resp = client.get(f"/api/index/latest?lead_days={lead}")
    assert resp.status_code == 404  # accepted; the empty fake database has no index yet
    assert resp.json()["error"]["code"] == "not_found"


def test_invalid_lead_days_is_rejected(client):
    resp = client.get("/api/index/latest?lead_days=5")
    assert resp.status_code == 422
    assert "must be one of [7, 30]" in resp.json()["error"]["message"]


def test_bad_city_code_is_rejected(client):
    resp = client.get("/api/compare?origin=D1;&dest=BOM")
    assert resp.status_code == 422


def test_fares_rejects_unknown_sort_and_caps_limit(client):
    assert client.get("/api/fares?sort=random").status_code == 422
    assert client.get("/api/fares?limit=500").status_code == 422
    assert client.get("/api/fares?mode=boat").status_code == 422


def test_fares_and_stats_accept_valid_input(client):
    resp = client.get("/api/fares?mode=bus&sort=dearest&limit=5")
    assert resp.json() == {"mode": "bus", "sort": "dearest", "items": []}
    assert client.get("/api/index/stats?lead_days=30").json() == {"lead_days": 30, "series": []}


def test_page_size_is_capped(client):
    assert client.get("/api/routes?page_size=1000").status_code == 422
