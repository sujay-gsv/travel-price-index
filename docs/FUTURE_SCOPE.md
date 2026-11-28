# Future scope (not built, on purpose)

| Idea | How the current design supports it |
|---|---|
| Live train fares from official Indian Railways fare tables | Add one adapter in `pipeline/sources/` and flip `sources.is_sample` to false. Nothing else changes. |
| Live bus fares through a partner API or data licence | Same: one new adapter. |
| Real weights from DGCA passenger data and Railways statistics | Update `routes.weight` and `modes.weight`. The formula already uses them. |
| More routes and cities | Insert rows into `cities` and `routes`. The index adapts automatically. |
| Cabs and metro | Add a mode code to the `modes` CHECK and a source. |
| Festival and fuel-price alerts (email or Telegram when an index jumps more than X%) | Read `index_values`, which already stores every reading with time. |
| Price forecasting | `price_observations` keeps the full history needed to train a model. |
| Official-style monthly release (compare with the MoSPI CPI transport series) | Monthly averages of `index_values`. |
| Public open-data API with keys and rate limits | The API is already read-only and paginated. Add keys and a limiter. |
| Real bookings (today: demo seat map only) | Replace the simulated seat map with an operator or aggregator inventory API and connect a licensed payment gateway. The demo popup already has the three steps (seats → pay → confirm). |
