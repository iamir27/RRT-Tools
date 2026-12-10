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
- `build_positioning.py` — the solver (v2, calibrated 10 Dec 2026):
  downloads CFTC Disaggregated / Traders in Financial Futures history
  (back to 13 Jun 2006), computes rank (empirical percentile, mid-rank,
  of raw net positions over **all available history**, expanding window),
  crowd level (net / open interest), open interest percentile,
  longs/shorts, and 12-week forward stats, and writes
  `positioning_data.json`. Run: `python3 build_positioning.py --calibrate
  admin_ajax.txt` (calibration file is RRT's published snapshot, used only
  as an answer key for testing our formulas).
- `CALIBRATION_V2.md` — the full calibration write-up: 34 candidate
  formulas tested against RRT's shipped 104-week rank series.

## Accuracy (honest, measured 10 Dec 2026, calibration v2)

- **Crowd level: matches RRT almost exactly** (e.g. Gold 26.39%) — this
  proves CFTC COT is the raw source.
- **Positioning rank: MAE 0.72 points on the latest ranks (29 of 32
  markets within ±1.5; Gold 43/100 exact), MAE 1.82 over the full
  104-week series (2,222 of 3,328 points within ±1.5).** The v1 error
  (~6 points) was the truncated 10-year window — the 2006–2011 history
  (including financial-crisis extremes) anchors the percentile.
- **Not exact overall:** the residual is concentrated in Nasdaq (MAE
  10.2 over the series) and Ether (6.4) — no candidate formula fixes
  them, so this is likely a vendor/data difference for those two
  markets, not a formula difference. No per-market override was applied.
  The 12-week stats direction (high rank → negative average change,
  low rank → positive) already matches RRT's own data.
- Treat this as a working prototype, not a verified copy.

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
