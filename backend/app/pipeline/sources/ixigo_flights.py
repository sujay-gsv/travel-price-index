"""Live flight fares from ixigo's public "cheap flights" route pages.

Each page embeds a JSON block (__NEXT_DATA__) with the cheapest fare per day
for the next ~45 days ("outlookData"). We read only that public page,
check robots.txt first, and wait between requests.
"""

import json
import re
import time
from datetime import date, datetime
from urllib.robotparser import RobotFileParser

import httpx

from app.pipeline.models import PriceRow, Route, wanted_lead_days

BASE_URL = "https://www.ixigo.com/cheap-flights/"
USER_AGENT = "Mozilla/5.0 (compatible; TravelPriceIndexBot/0.1; academic hackathon project)"
DELAY_SECONDS = 3

# ixigo URL names for our airport codes (checked by hand on 2026-11-27).
CITY_SLUGS = {
    "DEL": "new-delhi",
    "BOM": "mumbai",
    "JAI": "jaipur",
    "GOI": "goa",
    "BLR": "bengaluru",
    "MAA": "chennai",
    "HYD": "hyderabad",
    "LKO": "lucknow",
    "AMD": "ahmedabad",
    "CCU": "kolkata",
    "BBI": "bhubaneswar",
}

_NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def route_url(route: Route) -> str:
    o, d = CITY_SLUGS[route.origin], CITY_SLUGS[route.dest]
    return f"{BASE_URL}{o}-{d}-{route.origin.lower()}-{route.dest.lower()}"


def parse_page(html: str, route: Route, today: date) -> list[PriceRow]:
    """Turn one route page into price rows for the lead days the index uses."""
    match = _NEXT_DATA.search(html)
    if not match:
        raise ValueError("page has no __NEXT_DATA__ block (layout changed?)")
    props = json.loads(match.group(1)).get("props", {}).get("pageProps", {})
    outlook = props.get("outlookData") or []
    wanted = wanted_lead_days()
    rows = []
    for item in outlook:
        try:
            travel = datetime.strptime(str(item["date"]), "%d%m%Y").date()
            fare = float(item["fare"])
        except (KeyError, TypeError, ValueError):
            continue
        lead = (travel - today).days
        if lead in wanted:
            rows.append(PriceRow(route.id, travel, lead, fare, operator=item.get("airline")))
    return rows


def _robots(client: httpx.Client) -> RobotFileParser:
    parser = RobotFileParser()
    resp = client.get("https://www.ixigo.com/robots.txt")
    parser.parse(resp.text.splitlines())
    return parser


def fetch(routes: list[Route], today: date) -> tuple[list[PriceRow], list[str]]:
    """Fetch every flight route. Returns (rows, errors). One bad route doesn't stop the rest."""
    rows: list[PriceRow] = []
    errors: list[str] = []
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=25, follow_redirects=False) as client:
        robots = _robots(client)
        for i, route in enumerate(routes):
            url = route_url(route)
            if not robots.can_fetch(USER_AGENT, url):
                errors.append(f"{route.origin}-{route.dest}: blocked by robots.txt")
                continue
            if i:
                time.sleep(DELAY_SECONDS)
            try:
                resp = client.get(url)
                resp.raise_for_status()
                rows.extend(parse_page(resp.text, route, today))
            except (httpx.HTTPError, ValueError) as exc:
                errors.append(f"{route.origin}-{route.dest}: {exc}")
    return rows, errors
