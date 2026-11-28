# Pitch speech (5 minutes) + Q&A (5 minutes)

Speak slowly. About 650 words, which is roughly 5 minutes. **[Brackets]** are actions, not words.
Before your slot: open the website (http://localhost:5173) and the deck, and click once on Search so the data is warm.

---

## Slide 1 · Title (15 s)
Good afternoon. We are **[team name]**, and our project is the **Bharat Travel Price Index**: a near-real-time price index for travel in India, across flights, trains and buses.

## Slide 2 · Problem (45 s)
Every traveller knows this: a flight costs four thousand rupees on Monday and seven thousand by Friday. Festivals, fuel and demand move travel prices every day.

But the official measure, the **CPI transport index from MoSPI**, comes out **once a month**, as **one number for all transport**. It can't tell you whether flights or buses are getting expensive, or on which route.

And prices are moving fast. DGCA data shows average airfares **up 20.5%** on 72 routes, and the government's service price index shows air travel prices **up about 32%** in a year.

So travellers overpay, and analysts see the spike weeks later.

## Slide 3 · Competitors (30 s)
We studied what exists. The official CPI is monthly. HappyFares publishes an airfare index, but **flights only**. Google Flights and ixigo help you book one trip, but they **don't track how prices move over time**. Other hackathon teams built airfare indexes, again **flights only**.

**Nobody combines flight, train and bus in one index.** That's our gap.

## Slide 4 · Solution (40 s)
Our solution works like the CPI, but for travel, and it updates **every 3 hours instead of every month**.

We track a fixed basket of **8 busy city pairs, each by flight, train and bus**: 24 routes. For each route we take the **median fare**, so one odd fare can't distort it, and compare it with its starting price. **100 means no change; 110 means 10% more expensive.**

And any traveller can search a route and compare all three modes side by side.

## Live demo (70 s) **[switch to the browser]**
Let me show you.

**[Search page: pick Hyderabad → Bengaluru, Next week, click Search fares]**
Here are the three modes. Train is marked cheapest. Each card shows the typical fare, the lowest fare seen, and next month's price. Look at the flight: **29% cheaper if you book a month ahead**. That's from our live data.

See the badges: **flight says LIVE**, real fares collected from public pages. **Train and bus say SAMPLE**, and I'll explain that in a moment.

**[Click Price index]** This is the all-India index and one index per mode, with a chart that grows every 3 hours.

**[Click Cheapest fares, filter Flight]** Every route ranked, and whether booking early saves or costs you money.

**[Optional, if time: Bus card → Select seats → pick a seat → Pay (demo)]** And a demo of what comes next: seat booking. No payment gateway, nothing is charged.

## Slide 5 · How it works (40 s) **[back to the deck]**
Every 3 hours, a scheduled **GitHub Actions** job runs our **Python scrapers**. The flight scraper reads public ixigo route pages, **only pages their robots.txt allows**, waiting 3 seconds between requests. The data is cleaned and stored in **PostgreSQL**, and our index calculator computes the numbers.

A **read-only FastAPI** backend serves them, and the **React** website shows them.

Scraping is separate from the website: if a source fails, the site still shows the last good data, and the index **carries the last value forward** so it never jumps falsely.

It's tested: **17 automated tests**, security scans and dependency audits, all clean.

**Honestly:** flight prices are live. Train and bus prices are **simulated for now and clearly labelled**, because the train and bus sites we checked don't allow automated access. Our route weights are placeholders until we add official passenger data.

## Slide 6 · Revenue (20 s)
The website stays **free for travellers**. We earn through a **paid data API** for travel agencies, fintech apps and researchers, **booking referral** commissions, and **sponsored festival-travel reports** for media.

## Slide 7 · Future (20 s)
Within a month: **live train fares** from official fare tables and **real weights** from DGCA and Railways data. In three months: bus partner data, 50+ routes and **price-jump alerts**. In six months: a monthly report next to the official CPI, and a public data API.

## Slide 9 · Close (15 s)
In one line: **the government tells you travel got expensive last month; we tell you today, by mode and by route.**

Thank you. Our code is public on GitHub, and we're happy to take your questions.

---

## If you're running out of time
Skip the seat-booking demo and slide 6. Never skip the honesty line about SAMPLE data.

## Q&A: short answers (say these in your own words)

| They ask | You answer |
|---|---|
| Is the data real? | Flights yes, live from public ixigo route pages. Train and bus are simulated and labelled SAMPLE, because no site we checked allows automated access. Adding a real source is one new file. |
| Is scraping legal? | We read only pages robots.txt allows, wait 3 s between requests, identify our bot, never bypass CAPTCHAs or log in. For production we'd license data or use an official API. Honest gap: we didn't fully read ixigo's terms. |
| How is the index calculated? | Median fare per route ÷ its first price, weighted average × 100 per mode; overall = weighted average of modes (flight 30%, train 50%, bus 20%). Same idea as the CPI (Laspeyres). |
| Why median, not average? | One strange fare would pull an average a long way. The median ignores it. |
| Why 7 and 30 days ahead? | Prices rise as the date gets closer. Fixing the booking window compares like with like. |
| What if a scraper fails? | The run is logged as failed, the site keeps the last good data, and that mode's last index value is carried forward so the overall number doesn't jump. |
| Why "real time" if it's every 3 hours? | Near real time: about 240 times more often than the monthly CPI, and polite to the source sites. |
| Where do the weights come from? | Placeholders today. Next step: DGCA passenger traffic and Indian Railways statistics. |
| Why PostgreSQL? | The data is relational (city → route → price) and we need joins, medians and time queries. SQL does that directly. |
| How does it scale? | Indexes, pagination, a connection pool and a pre-computed index are built. For 100x: parallel scrapers, a job queue, monthly partitions, caching, rate limiting. |
| Is the booking real? | No. It's a demo of the next step: seats are simulated and there's no payment gateway. Real booking needs an operator partner and a licensed gateway. |
| How is it different from ixigo? | ixigo shows today's price for one search. We track how prices move over time and combine all three modes into one index. |
| Is it deployed? | It runs locally for the demo; deployment config for Render and Vercel is ready in the repo. |
