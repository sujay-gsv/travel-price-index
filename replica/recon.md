# Recon map: fare-index dashboard patterns

Date: 2026-11-28. Time box: about 30 minutes (hackathon deadline 1:00 PM).

## Scope
- **Apps:** HappyFares "India Flight Fare Index" page, Trading Economics "India CPI Transport" page, Google Flights search (all web, public pages only).
- **Slice:** the options a reader gets on a fare/price-index page. Not booking, accounts, alerts or payments.
- **For:** the Bharat Travel Price Index hackathon dashboard (flight + train + bus).
- **Clean-room:** we copy *what the pages let you do*, never their layout, colours, text, logos or code. Our pages keep their own newsprint design.

## Sources
| Source | URL | What it gave |
|---|---|---|
| HappyFares fare index (public page) | https://www.happyfares.in/fare-intelligence | headline stats, "cheapest routes right now" table, "highest median" table, booking tips, methodology |
| Trading Economics CPI transport (public page) | https://tradingeconomics.com/india/cpi-transportation | latest / previous / highest / lowest table under the chart, range buttons |
| Google Flights (public page) | https://www.google.com/travel/flights | separate From / To pickers with a swap button, price insights |

## Screen inventory (reference apps)
| ID | Screen | Purpose | Key components | States seen |
|---|---|---|---|---|
| R01 | HappyFares index page, top | headline numbers | stat cards (cheapest fare, routes tracked, observations) | filled |
| R02 | HappyFares "10 cheapest routes right now" | where it's cheap now | table: origin, destination, cheapest fare, typical (median) fare, "live data" badge | filled |
| R03 | HappyFares "highest median fares" | where it's expensive | table: origin, destination, typical fare | filled |
| R04 | HappyFares booking intelligence | when to book | tip cards (book 4–6 weeks ahead, etc.) | filled (static text, not computed per route) |
| R05 | Trading Economics chart + stats | index over time with context | line chart, range buttons, table: actual, previous, highest, lowest, dates, unit, frequency | filled |
| R06 | Google Flights search | choose a trip | From / To pickers, swap button | empty, filled |

## Mapped to our app (S = our screens)
| Ours | Gets | From |
|---|---|---|
| S01 Index | **Index stats table** (latest, previous, highest, lowest with dates) for overall + each mode | R05 |
| S02 Compare | **From / To pickers + swap** instead of one route dropdown | R06 |
| S04 Fares (new tab) | **Cheapest routes table** with mode filter and sort (cheapest / most expensive) | R02, R03 |
| S04 Fares | **Book-early check per route**: median 7 days ahead vs 30 days ahead, with % difference, computed from our own data | R04 (but data-driven, not static tips) |

## Flows
```
F01 Reader checks if travel got dearer      S01: read index + stats table (0 clicks)
F02 Traveller finds cheapest mode           S02: From -> To (2 clicks), swap direction (1 click)
F03 Reader finds cheapest routes now        S04: open tab (1 click), filter mode (1 click)
F04 Traveller decides when to book          S04: read the 7 vs 30 days column (0 extra clicks)
```

## Components (new)
- Stats table (reuses our table style), numbers in mono font.
- City select pair + swap button.
- Mode filter chips (reuse our chip buttons), sort toggle.
- Difference cell: green when booking early is cheaper, red when dearer.

## Inferred data (no new tables needed)
Everything comes from what we already store: `index_values` (stats), `price_observations` + `routes` + `cities` (fares by route and booking window). Confidence: high, since it's our own schema.

## What we do not clone (skip)
| Item | Reason |
|---|---|
| HappyFares / Google look, colours, wording, logos | owned by them; replica rules and hackathon rule 14 |
| "Book Tue/Wed", "early morning" tips | they come from their own large dataset; we'd be inventing numbers |
| Price alerts, price lock, booking | needs accounts/payments; out of hackathon scope |
| Range buttons 1Y/3Y/5Y | we have one day of history; buttons would be empty |

## Size
S (a few hours): 2 new API endpoints, 1 new tab, 2 screen changes. Hard parts: none heavy; the risk is time.

Next step: build directly (architect/design steps folded in, since the schema and design system already exist).
