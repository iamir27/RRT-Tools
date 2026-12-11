# RRT Tools — Futures Positioning (own build)

A working prototype of a Futures Positioning dashboard: institutional
positioning for 32 markets, computed from official **CFTC Commitments of
Traders (COT)** reports. This is our own tool built from public data — it is
**not** Real Retail Trading's tool and does not copy their code or data.

## What's here

- `index.html` — the dashboard (plain HTML/CSS/JS + Chart.js). Open it via
  any static host; `positioning_data.json` is fetched, so it needs HTTP, not
  `file://` (e.g. `python3 -m http.server 8000`).
- `positioning_data.json` — computed data as of **01 Dec 2026**: 32 markets,
  104 weekly points each (Dec 2024 – 1 Dec 2026).
- `build_positioning.py` — the builder (v3, exact formula solved
  11 Dec 2026): downloads CFTC Disaggregated / Traders in Financial Futures
  history (back to 13 Jun 2006) and computes rank as a **weak static
  percentile of raw net positions against the full history**
  (`100 × weeks with net ≤ net_t / total weeks`, same final reference set
  for every chart week), with vendor series mapping (Nasdaq: E-mini before
  2010-06-15 then NASDAQ-100 Consolidated as-is; Dow: DJIA Consolidated
  only; Russell: post-2017 segment only; S&P 500: E-mini; Ether: full
  history from 2021). Also computes crowd level (net / open interest),
  open-interest percentile (same static percentile), longs/shorts, and
  12-week stats. Run: `python3 build_positioning.py --as-of 2026-12-01`
  (omit `--as-of` for the latest COT week).
- `CALIBRATION_V2.md` — the full calibration write-up: 34 candidate
  formulas tested against RRT's shipped 104-week rank series.

## Accuracy (measured 11 Dec 2026, calibration v3 — formula exact)

Verified against RRT's published snapshot (32 markets, as of 01 Dec 2026,
used only as an answer key for testing our formulas):

- **Positioning rank: exact.** Unrounded MAE **0.022 points** on latest
  ranks and **0.026** over the full 104-week series (**3,328/3,328 points
  within ±1.5**). Rounded to RRT's 1 decimal, every latest rank is
  identical (Nasdaq 23.4, Ether 64.9, Russell 58.8, Dow 30.7, Gold 43/100)
  and 31 of 32 markets match on every chart week; the residual is RRT's
  1-decimal rounding (worst market Dow, series MAE 0.06).
- **Crowd level, longs/shorts, OI % and OI 4-week change: exact** (32/32;
  OI chart series 3,322/3,328 exact as integers).
- **12-week stats: near-exact but still approximate** — definition solved
  (same-zone weeks; mean forward net change / OI, and % of weeks higher),
  MAE 0.05 / 0.19 points, worst error 0.25 / 0.5. A small
  sample-definition residual remains.

## Markets (32, verified live on tools.realretailtrading.com, 10 Dec 2026)

Managed Money — Metals (Gold, Silver, Copper, Platinum, Palladium), Energy
(Crude Oil WTI, Natural Gas, RBOB, Heating Oil), Agriculture (Corn, Wheat
CBOT, Wheat KC, Soybeans, Soybean Oil, Soybean Meal, Coffee, Sugar #11,
Cotton, Cocoa). Leveraged Funds — Financials (S&P 500, Nasdaq 100, Dow,
Russell 2000), FX (EUR, JPY, GBP, AUD, CAD, CHF, MXN), Crypto (Bitcoin,
Ethereum).

## Fair Value (`fairvalue/`)

A second prototype: a Fair Value dashboard for 4 assets (Gold, S&P 500,
US 30, Nasdaq 100) — price vs fair value, premium, valuation meter,
scenario fan, rally watch, monthly valuation bars. Same RRT-style look as
the Futures dashboard.

- `fairvalue/index.html` — the dashboard (fetches `fairvalue/data/*.json`,
  so it needs HTTP, not `file://`).
- `fairvalue/data/{gold,sp500,us30,nas100}.json` — **RRT's own published
  embedded values, 8 Dec 2026** (5,020 daily price+fair points per asset
  since 26 Dec 2006), shown here for calibration — **not** our computed
  values. The page says this plainly.
- `fairvalue/DRIVER_TESTS.md` — driver tests against the 20-year series
  (10 Dec 2026).

### Fair Value accuracy (honest, tested 10 Dec 2026)

- **US federal debt is the strongest single driver** (level correlation
  with log fair value: equities 0.992, Gold 0.919), but debt alone does
  **not** reproduce fair value exactly: MAPE Gold 13.6% / S&P 500 6.2% /
  US 30 5.0% / Nasdaq 100 9.1%. A 4-driver fit is closer (MAPE 2.6–5.8%)
  but looks like overfitting, not the true formula.
- The three equity fair series share one growth shape (daily changes
  correlate 1.000); Gold correlates 0.95 with them.
- Valuation gauge ≈ 10-year rolling z-score of log(price/fair) — best
  candidate so far, not proven exact.
- `tops`/`bottoms` reference lines are still unresolved. No exact Fair
  Value formula yet — this prototype displays RRT's values while the
  formula is tested.

## Status

Futures Positioning and Fair Value are in this repo. Options Key Levels
is not in this repo yet.
