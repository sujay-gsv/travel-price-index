# Judge Q&A prep

**What does it do, in one line?**
It's a price index like the CPI, but only for travel. It's updated every 3 hours, across flight, train and bus, for 8 busy Indian city pairs.

**How is the index calculated?**
It's a fixed basket (Laspeyres type). For each route we take the median fare for travel about 7 or 30 days ahead, and divide it by that route's first recorded (base) price. Mode index = weighted average × 100. Overall = weighted average of modes (flight 30%, train 50%, bus 20%). 100 means the same as base; 110 means 10% dearer. Code: `backend/app/pipeline/index_calc.py`.

**Why the median and not the average?**
One odd fare (a sale or a glitch) would pull an average a long way. The median ignores it.

**Why fix the booking window at 7 and 30 days?**
Ticket prices rise as the travel date gets closer. Without a fixed window you'd be comparing a last-minute fare with an early one, and that isn't a real price change.

**Is the data real?**
Flights: yes, live, from ixigo's public route pages, which robots.txt allows. Trains and buses: no, they're **simulated SAMPLE data**, clearly badged, because no train or bus site we checked allows automated access. Adding a real source is one new adapter file.

**Is scraping legal or allowed?**
We check robots.txt in code before every request, wait 3 seconds between requests, identify our bot, and never bypass CAPTCHAs or log in. Honest gap: we didn't fully review ixigo's terms. For production we'd license data or use an official API.

**Where are the weights from?**
They're placeholders for the hackathon. In production they'd come from DGCA passenger traffic and Indian Railways statistics.

**Why "real time" if it updates every 3 hours?**
It's near real time. It's 240 times more frequent than the monthly CPI, and polite to the source sites.

**Architecture?**
GitHub Actions (cron) runs the Python pipeline: scrape → clean → store in Postgres (Neon) → calculate the index. FastAPI (Render) serves read-only JSON. React (Vercel) shows it. Diagram: `docs/ARCHITECTURE.md`.

**Why PostgreSQL and not MongoDB?**
The data is relational (city → route → price), and we need joins, medians and time queries. Postgres does that in SQL.

**Why is the pipeline separate from the API?**
If a scraper breaks, the website still shows the last good data. And the public API can be read-only, which is safer.

**What happens if ixigo changes its page?**
The parser raises an error, the run is marked failed or partial in `source_runs`, the "Data & method" screen shows it, and the website keeps the last good index.

**How does it scale?**
Indexes, pagination and a pre-computed index are already built. For 10x and 100x: parallel scrapers, a job queue, monthly partitions, caching and rate limiting. See `docs/SCALABILITY.md`.

**Security?**
Parameterised SQL, validated inputs, a read-only API, CORS allow-list, and secrets in env vars. Bandit, Ruff, ESLint, pip-audit and npm audit are all clean. See `docs/SECURITY.md`.

**Where is the code for X?**
| X | File |
|---|---|
| Flight scraper | `backend/app/pipeline/sources/ixigo_flights.py` |
| Sample train/bus data | `backend/app/pipeline/sources/sample.py` |
| Cleaning | `backend/app/pipeline/clean.py` |
| Index formula | `backend/app/pipeline/index_calc.py` |
| Whole pipeline | `backend/app/pipeline/run.py` |
| API endpoints | `backend/app/main.py` |
| Tables | `database/schema.sql`, basket in `database/seed.sql` |
| Dashboard screens | `frontend/src/components/` |
| Scheduler | `.github/workflows/pipeline.yml` |

**Why is the base 100 at the first run?**
Every index needs a reference point. Ours is the first prices we collected. Over time you can rebase to a full month, like MoSPI does.

**What would you do next?**
Real train fares from official fare tables, real weights, alerts on sudden jumps. See `docs/FUTURE_SCOPE.md`.

**Why is the API a bit slow from my laptop?**
The database is in US East and each query crosses the ocean. The API reuses connections (a small pool in `backend/app/db.py`) so it doesn't redo the slow encrypted handshake every time. On Render the API sits in the same region as the database.

**How do you know it works?**
13 automated tests, a CI run on GitHub, and a manual end-to-end check of every screen and endpoint. The honest list is in `docs/CHECKLIST.md`.

**What if a scraper fails in one run?**
That mode's last index value is carried forward (the same "carry forward" imputation statistics offices use), so the overall index doesn't jump just because data is missing. It's stored with `routes_used = 0`, so we can see it was carried. Code: `carry_forward` in `backend/app/pipeline/index_calc.py`, with a test.

**Can people actually book tickets?**
No. The bus seat booking is a demo of what a user could do next: seat availability is simulated (the same route always shows the same seats), and there is no payment gateway, so "Pay" only shows a confirmation. Real booking would need an operator or aggregator partnership and a licensed payment gateway. Code: `frontend/src/components/BookingModal.jsx`.
