# Security checks

| Check | Result (2026-11-27) |
|---|---|
| Secrets | None in code. `DATABASE_URL` lives in `backend/.env` (git-ignored) and in GitHub, Render and Vercel secret settings. `.env.example` has placeholders only. |
| SQL injection | Every query uses parameters (`%s`). No SQL is built from strings: the booking windows are passed as array parameters. Bandit: **0 issues**. |
| Input validation | FastAPI validates every query parameter: `lead_days` only 7 or 30, mode is an enum, city codes match `^[A-Za-z]{3}$`, page sizes are capped. Bad input returns 422 with a clear message. |
| Write access | The public API is **read-only** (GET only). Only the scheduled pipeline writes, using a secret in GitHub Actions. |
| CORS | Only origins listed in `CORS_ORIGINS`, GET only. |
| Error leaks | 500 errors return a generic message. Details go to server logs only. |
| Database rules | CHECK constraints and foreign keys stop invalid data (negative prices, wrong modes). |
| Python dependencies | `pip-audit`: **no known vulnerabilities**. |
| JS dependencies | `npm audit`: **0 vulnerabilities**, after upgrading Vite 5→6.4.6 and ESLint 9.17→9.39.5 (dev-server advisories). |
| Lint / static analysis | Ruff (incl. security rules `S`): clean. ESLint: clean. |
| Scraping ethics | robots.txt is checked in code before every fetch, there's a 3-second gap between requests, the bot identifies itself, and there's no CAPTCHA bypass and no login pages. |

## Not done / known gaps
- ixigo's full terms of use were not reviewed (robots.txt allows the pages we use).
- No rate limiting on the API yet (see SCALABILITY.md).
- No user accounts, so there is no authentication. None is needed for a public read-only dashboard.
