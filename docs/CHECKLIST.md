# Hackathon checklist (honest status, 2026-11-27)

✅ done and checked · ⚠️ done with a known gap · ⬜ not done

| # | Rule | Status | Evidence / gap |
|---|---|---|---|
| 1 | Research done and documented | ✅ | `docs/RESEARCH.md`: existing solutions with sources, live check of 6 sites, the gap |
| 2 | Tool choices justified | ✅ | `docs/TECH_STACK.md`: one line per tool, including why pg8000 replaced psycopg |
| 3 | Architecture diagram up to date | ✅ | `docs/ARCHITECTURE.md`: Mermaid diagram, components, index method |
| 4 | Database schema and diagram | ✅ | `database/schema.sql`, `seed.sql`, ER diagram in `docs/DATABASE.md` |
| 5 | Frontend-backend flow tested end to end | ✅ (locally) | UI → API → Neon → UI checked in a browser on all 3 screens. ⬜ Not yet tested online |
| 6 | Scalability plan | ✅ | `docs/SCALABILITY.md`. Built: indexes, pagination, connection pool, batched writes. Documented only: caching, queue, partitioning, rate limits |
| 7 | Future scope listed, no extra features | ✅ | `docs/FUTURE_SCOPE.md`. Core pages: search, index, fares, method. A demo bus seat booking was added at the team's request, clearly labelled demo (simulated seats, no payment gateway) |
| 8 | Clean folder structure in README | ✅ | "Where everything is" in `README.md` |
| 9 | VS Code config | ✅ | `.vscode/`: extensions, format on save, interpreter path, debug configs incl. "Full stack" |
| 10 | Code cleaned, README complete | ⚠️ | No dead code found. Ruff and Prettier formatting clean. **Team names missing** in README |
| 11 | Commits with clear messages | ⚠️ | Pushed to GitHub. Few commits, because the work happened in one session |
| 12 | Security checks and dependency audit | ✅ | `docs/SECURITY.md`. Bandit 0, pip-audit 0, npm audit 0 (after upgrading Vite and ESLint). Secret scan of the commit: clean |
| 13 | Static analysis run and fixed | ✅ | Ruff (incl. security rules), Bandit, ESLint, Prettier. One-command run: `scripts/check.ps1`. GitHub CI passed |
| 14 | UI purpose-designed, not AI-looking | ✅ | Search-first travel layout, deep teal + saffron palette (no gradients, no glass, no emoji), hand-drawn SVG mode icons. Checked at desktop and 375 px phone width |
| 15 | Presentation and demo ready | ⚠️ | `docs/PRESENTATION.md` and backup screenshots in `docs/screenshots/`. **Not deployed online yet**, so demo from the laptop |
| 16 | User can answer QA_PREP questions | ⬜ | `docs/QA_PREP.md` written. You still need to read it and practise answering |

## Still open, in priority order
1. Save the `DATABASE_URL` GitHub secret, so prices are collected every 3 hours and the index starts moving.
2. Deploy the API on Render and the website on Vercel, then test online.
3. Add team names to the README.
4. Rehearse with `docs/PRESENTATION.md` and `docs/QA_PREP.md`.

## Known limits to say out loud
- Train and bus prices are simulated (SAMPLE), clearly labelled.
- Weights are placeholders.
- ixigo's terms of use were not fully reviewed. robots.txt allows the pages used.
