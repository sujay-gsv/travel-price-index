# Tech Stack (proposal, waiting for approval)

Constraints: under 5 hours, team knows Python and JavaScript, must be online at zero cost, three modes (flight, train, bus).

| Part | Choice | Why this over the alternatives |
|---|---|---|
| Scrapers | Python 3.12 + `httpx` + standard-library `json`, `re` and `robotparser` | The flight source page already contains its data as JSON, so we don't need an HTML parser or a headless browser. Fewer tools to explain. |
| Database driver | `pg8000` | Pure-Python PostgreSQL driver. The usual driver (psycopg) ships a compiled DLL that this laptop's Windows security policy blocked, and pg8000 has none. |
| Index maths | Python (`statistics`, SQL aggregates) | The formula is simple (median, ratio, weighted average). No pandas needed, so fewer dependencies to explain. |
| Backend API | FastAPI | Built-in input validation (Pydantic), auto API docs at `/docs` for the demo, and the team already knows Python. Flask needs more manual validation; Django is too heavy for 5 hours. |
| Database | PostgreSQL on **Neon** (free tier) | Price data is relational (city, route, mode, price over time), so SQL fits. We need indexes and time-range queries. Neon has a free hosted Postgres. MongoDB would make the joins and aggregates harder. |
| Scheduler | **GitHub Actions** cron (every 3 hours) | Free, needs no always-on server, logs every run. A separate worker server would cost money or sleep on free hosting. |
| Frontend | React + Vite + Chart.js | The team knows JavaScript. Vite starts fast. Chart.js is small and enough for line and bar charts. |
| Frontend hosting | **Vercel** (free Hobby plan) | Free static hosting with HTTPS, deploys from GitHub on every push. |
| Backend hosting | **Render** (free web service) | Free Python hosting from GitHub. Downside: it sleeps after about 15 minutes idle, so the first request takes up to about a minute. Fix for the demo: open the site a few minutes before presenting. |
| Code quality | Ruff (Python lint + format), ESLint + Prettier (JS), Bandit (Python security), `pip-audit`, `npm audit` | Standard, fast, run in seconds. |

## Honest limits

- Free-tier limits (Neon storage, Render sleep, GitHub Actions minutes) must be checked when the accounts are made. Not verified yet.
- **You must create the GitHub, Neon, Render and Vercel accounts yourself.** I can't create accounts or enter passwords.
- "Real time" here means a refresh every 3 hours. GitHub cron can run a few minutes late.

## Data sources (the biggest risk)

Checked on 2026-11-27 (robots.txt fetched for ixigo, AbhiBus, erail, ConfirmTkt, Google; redBus and MakeMyTrip returned nothing).

| Mode | Used now | Why |
|---|---|---|
| Flight | **LIVE**: ixigo public route pages `/cheap-flights/<from>-<to>-<code>-<code>` | robots.txt allows these pages (it blocks `/flights/search` and `/api/`, which we don't touch). Each page has the cheapest fare per day for the next ~45 days. |
| Train | **SAMPLE** (simulated) | ixigo blocks `/trains/v1/search/`, and no permitted train fare page was found in the time we had. Next step: official Indian Railways fare tables. |
| Bus | **SAMPLE** (simulated) | AbhiBus blocks `/search` and `/bus_search`, and no permitted bus fare page was found. |

**Not done:** a full read of ixigo's terms of use. robots.txt allows the pages, but terms can still restrict automated use. Say this honestly if judges ask. The production plan is a data licence or an official API.

Rules we keep: no CAPTCHA bypass, no login-walled pages, at most one request every few seconds per site, and a clear `User-Agent`.
Every price row stores whether it is **live** or **sample**, and the UI shows a badge. We never present sample data as real.
