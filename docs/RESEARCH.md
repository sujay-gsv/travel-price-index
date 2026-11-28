# Research: Real-Time Multi-Modal Travel Price Index for India

Research date: 2026-11-27
Status: first pass from web search. Third-party figures are marked "not verified" where we have not checked them against the original source.

## 1. The problem

Travel prices in India (flights, trains, buses) change often, especially around festivals, holidays and fuel price changes.
Official numbers that show how travel costs move are published **monthly**, are **flight-focused** for fares, and do not compare modes on the same route.
Travellers, analysts and policy makers have no single, frequently updated number for "how expensive is travel in India right now, by mode".

## 2. Who has this problem

- **Travellers:** want to know when to book and which mode is cheapest on a route.
- **Analysts, journalists, policy makers:** want to track travel inflation faster than the monthly CPI.
- **Travel businesses:** want to compare their prices with the market.

## 3. Existing solutions

### 3.1 Official / government

| Source | What it gives | Limitation |
|---|---|---|
| MoSPI CPI (new series, base year 2024) | Airfare is now an explicit item in the basket. The transport sub-index is published as a whole (about 100.64 in Jan 2026). | Monthly. Train and bus fares are not shown separately by route. |
| Service Producer Price Index (SPPI) | Air passenger service prices reportedly up 31.94% year on year in Q1 FY27. | Measures what airlines charge (producer side), not what consumers pay. Not verified. |
| DGCA Tariff Monitoring Unit | Watches airfares on selected routes. Reported a 20.5% rise in average fare on 72 domestic sectors (June 2026 vs March 2025). | Monitoring data, not a public live index. Figure from a news report, not verified. |
| World Bank ICP transport price index | Broad cost of road, rail and air transport for India. | Latest value shown is from 2021. Not real time. |

### 3.2 Commercial

| Product | What it does | Limitation |
|---|---|---|
| ixigo Fare Intelligence | Predicts whether a fare will rise or fall, sends fare alerts, offers a price lock. | A booking aid for one traveller, not an index. Flights only. Older article says prediction covers travel up to 30 days ahead. |
| HappyFares India Flight Fare Index | Claims about 16,20,273 fare observations across 2,988 routes. | Flights only. Published monthly from a nightly run. Figures self-reported, not verified. |
| Actowiz Solutions | Paid scraping of Google Flights, Skyscanner, MakeMyTrip, Booking.com, Agoda. | Flights and hotels only. A data service, not a public index. |

### 3.3 Other hackathon projects (likely competitors)

| Project | What it does | Limitation |
|---|---|---|
| AirIndex (Smart India Hackathon 2026, problem SIH26056) | Proposed real-time airfare price index for India by scraping airline and travel-booking sites, to support the CPI. | Flights only. Its own material says automated scraping is the "next stage", and it shows six example routes. |
| ARINDEX India (lablab.ai hackathon) | Combines the MoSPI airfare series with a licensed Google Flights feed. 16-route basket, booking-window analysis, forecasting, anomaly detection. | Flights only. Could not confirm it is live or public. |

### 3.4 Live check of existing sites (opened in a browser on 2026-11-27)

| Site | Result | What we saw |
|---|---|---|
| HappyFares Fare Intelligence | Loads, working | November 2026 edition: 20,76,305 fare observations, 3,903 routes, cheapest-routes table (for example Delhi–Jaipur ₹3,124 lowest, ₹5,933 typical). Says it is recomputed nightly. Flights only. Its "Best Value Routes: All India" table lists European and US routes (Venice–Barcelona etc.), which shows a data-quality problem. |
| Trading Economics, India CPI Transport | Loads, working | Transport sub-index 106.31 in Oct 2026 (106.12 in Sep), base 2024 = 100, monthly. |
| Google Flights | Loads, working | Price insights, price history, price tracking for one route at a time. Not an index. |
| ixigo flights | Loads, working | Flights, trains and buses booking plus fare alerts. A booking site, not an index. |
| ARINDEX India (lablab.ai) | **Removed** (HTTP 410) | Page no longer exists. |
| AirIndex (SlideShare), MoSPI CPI portal | Could not open | The browser could not load these pages. Not checked. |

## 4. The gap

| | Flights | Trains | Buses | Update frequency |
|---|---|---|---|---|
| MoSPI CPI | Yes | Inside transport group | Inside transport group | Monthly |
| ixigo / HappyFares | Yes | No | No | Monthly or per search |
| AirIndex / ARINDEX | Yes | No | No | Prototype |
| **This project** | **Yes** | **Yes** | **Yes** | **Every few hours** |

No source we found gives a **near-real-time index that covers flights, trains and buses together** and compares modes on the same route.
Bus prices are the least covered by anyone.

## 5. Why our solution is different

1. **Multi-modal:** one index across flights, trains and buses, plus a sub-index per mode.
2. **Near real time:** updated every few hours instead of monthly.
3. **Same-route comparison:** shows the cheapest mode on each route in the basket.
4. **Fair method:** fixed route basket, fixed booking windows (for example 7 and 30 days ahead), weights by passenger volume. This follows the same idea as the official CPI, so it can sit next to it.

## 6. Risks found during research

- **Scraping permission:** many travel sites forbid scraping in their terms and use bot protection. We will respect robots.txt and terms, never bypass CAPTCHAs, scrape slowly, and prefer official or licensed APIs where they exist. (Each source still needs a terms check. Not done yet.)
- **Trains:** most train fares are set by Indian Railways, with dynamic pricing only on some trains. Official fare tables may be a better source than scraping.
- **Buses:** least covered and most likely to block scrapers. Needs the most care.
- **Demo safety:** keep a saved sample dataset so the demo works if a source blocks us live.

## 7. Open questions (to research next)

- Exact problem statement wording. Is it SIH26056 or similar?
- Which flight, train and bus sources allow automated access (terms and robots.txt check for each).
- Free or test-tier flight fare APIs available for India.
- Passenger volume data for route weights (DGCA traffic data, Indian Railways statistics).

## Sources

- [ThePrint: CPI gets airfare, OTT, e-commerce prices](https://theprint.in/economy/consumer-price-index-gets-up-to-date-airfare-ott-plans-e-commerce-prices-in-new-basket-mospi-secy/2773498)
- [Moneylife: January CPI to track airfares](https://www.moneylife.in/article/inflation-math-gets-a-reset-january-cpi-to-track-airfares-ott-subscriptions-and-online-prices/79521.html)
- [Trading Economics: India CPI Transportation](https://tradingeconomics.com/india/cpi-transportation)
- [NewKerala: Air passenger service prices surge 31.94% Q1 FY27](https://www.newkerala.com/news/a/air-passenger-service-prices-surge-3194-q1-fy27-592.htm)
- [Business Today: Airlines increased fares by 20.5% in June](https://www.businesstoday.in/india/story/why-airlines-have-increased-fares-by-20-5-in-june-545476-2026-07-27)
- [Sansad parliamentary reply on DGCA tariff monitoring](https://eparlib.sansad.in/bitstream/123456789/3016307/1/AU721_SbZYPt.pdf)
- [World Bank transport price index (TheGlobalEconomy)](https://www.theglobaleconomy.com/India/transport_prices_wb/)
- [ixigo introduces Fare Intelligence (DQIndia)](https://www.dqindia.com/ixigo-introduces-fare-intelligence-for-flight-bookings)
- [HappyFares Fare Intelligence](https://www.happyfares.in/fare-intelligence)
- [Actowiz: Live airline fare tracking](https://www.actowizsolutions.com/live-airline-fare-tracking-otas-beyond-api-limits.php)
- [AirIndex on SlideShare](https://www.slideshare.net/slideshow/airindex-real-time-airfare-price-intelligence-platform-for-india/289488426)
- [ARINDEX India on lablab.ai](https://lablab.ai/ai-hackathons/ibm-bob-2-hackathon/code-titians/arindex-india)
