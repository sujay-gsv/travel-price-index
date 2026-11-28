# Presentation (5 minutes)

1. **Problem (30 s):** Travel prices in India jump with festivals, fuel and demand. The official CPI shows this only **monthly**, as one transport number. You can't see which mode or route is driving it.
2. **Research (30 s):** HappyFares and ixigo cover **flights only**. Other hackathon entries (AirIndex, ARINDEX) are flights only, and one has been taken down. Nobody combines flight, train and bus. (`docs/RESEARCH.md`)
3. **Solution (30 s):** the Bharat Travel Price Index. It's CPI-style, updated every 3 hours, covers 3 modes, has a sub-index per mode, and shows the cheapest mode per route.
4. **Architecture (45 s):** show the diagram in `docs/ARCHITECTURE.md`. Make the point that the pipeline and API are separate.
5. **Live demo (90 s):**
   - Search page: pick Hyderabad → Bengaluru, "Next week", Search fares. Show the three mode cards, the Cheapest tag, and the next-month price (flights about 29% cheaper if booked a month ahead, live data).
   - Price index page: the All-India number, the three mode cards with LIVE / SAMPLE badges, the chart and the readings table.
   - Cheapest fares page: filter Flight, show "save" vs "pay" for booking 30 days early.
   - Data & method: the formula in plain words and the collection runs.
6. **Honesty slide (20 s):** flights live, trains and buses simulated, weights are placeholders. Say how each gets fixed.
7. **Scalability and security (30 s):** one line each, from the docs.
8. **Future (15 s):** real rail fares, real weights, alerts.

## Demo safety
- Open the frontend and `{API}/api/health` **5 minutes before** presenting. Render's free plan sleeps and needs up to a minute to wake.
- Keep screenshots of all three tabs in `docs/screenshots/` as a backup.
- Trigger a pipeline run manually (GitHub → Actions → "Collect prices" → Run workflow) about 30 minutes before, so the data is fresh.
