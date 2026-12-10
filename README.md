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
- `build_positioning.py` — the solver: downloads CFTC Disaggregated / Traders
  in Financial Futures history, computes rank (empirical percentile of net
  positions, all-time window), crowd level (net / open interest), open
  interest percentile, longs/shorts, and 12-week forward stats, and writes
  `positioning_data.json`. Run: `python3 build_positioning.py --calibrate
  admin_ajax.txt` (calibration file is RRT's published snapshot, used only
  as an answer key for testing our formulas).

## Accuracy (honest, measured 9–10 Dec 2026)

- **Crowd level: matches RRT almost exactly** (e.g. Gold 26.39%) — this
  proves CFTC COT is the raw source.
- **Positioning rank: on average ~6 points off RRT** (11 of 32 markets within
  ±1.5 on the 1 Dec 2026 calibration). Best formula so far: empirical
  percentile, raw net, all-time window. The exact RRT rank window/formula
  is still unknown — the 12-week stats direction (high rank → negative
  average change, low rank → positive) already matches RRT's own data.
- Treat this as a working prototype, not a verified copy.

## Markets (32, verified live on tools.realretailtrading.com, 10 Dec 2026)

Managed Money — Metals (Gold, Silver, Copper, Platinum, Palladium), Energy
(Crude Oil WTI, Natural Gas, RBOB, Heating Oil), Agriculture (Corn, Wheat
CBOT, Wheat KC, Soybeans, Soybean Oil, Soybean Meal, Coffee, Sugar #11,
Cotton, Cocoa). Leveraged Funds — Financials (S&P 500, Nasdaq 100, Dow,
Russell 2000), FX (EUR, JPY, GBP, AUD, CAD, CHF, MXN), Crypto (Bitcoin,
Ethereum).

## Status

Futures Positioning only. Options Key Levels and Fair Value are not in this
repo yet.
