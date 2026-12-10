# RRT Futures — Rank Calibration v2 (10 Dec 2026)

**Question:** does any CFTC-based formula reproduce RRT's shipped 104-week rank
series (asOf 01 Dec 2026, 32 markets, `~/workspace/user/files/admin_ajax.txt`)?

## Answer: YES — MAE under 2 achieved

**Winning formula: Empirical Percentile (mid-rank) of Raw Net (Managed Money /
Leveraged Funds long − short, futures-only) over ALL available history,
expanding window from each market's first CFTC week.**

| | Full 104w series (3328 pts) | Latest rank (32 mkts) |
|---|---|---|
| **MAE** | **1.82 pts** | **0.72 pts** |
| **Exact (±1.5)** | **2222/3328 (67%)** | **29/32** |
| Mean signed error | −0.06 pts (unbiased) | — |

Percentile-kind weak/strict tie within 0.02 MAE (weak 1.81, strict 1.83), so the
builder keeps the existing mid-rank (`kind='mean'`) definition. Prior v1 best
(10y window 2016–2026) was MAE 6.08 — **the 6-point error was the truncated
window**: the 2006–2011 history (incl. financial-crisis extremes) anchors the
percentile. A 15y window already degrades to 3.97.

## Full candidate table (full-series MAE / exact ±1.5 / latest MAE)

| Candidate | Full MAE | Exact | Latest MAE | Latest exact |
|---|---|---|---|---|
| **EmpPct \| RawNet \| All-Time** | **1.82** | **2222/3328** | **0.72** | **29/32** |
| EmpPct \| RawNet \| 20y | 1.85 | 2197 | 1.21 | 28/32 |
| EmpPct \| RawNet \| 15y | 3.97 | 1048 | 4.43 | 7/32 |
| EmpPct \| RawNet \| 10y (v1) | 6.73 | 795 | 6.74 | 8/32 |
| EmpPct \| RawNet \| 5y | 10.26 | 506 | 11.73 | 8/32 |
| EmpPct \| RawNet \| 3y | 15.01 | 356 | 16.85 | 3/32 |
| EmpPct \| RawNet \| 2y | 19.42 | 263 | 18.37 | 2/32 |
| EmpPct \| Net/OI \| All-Time | 8.38 | 720 | 9.96 | 5/32 |
| EmpPct \| Net/OI \| 20y–2y | 8.38–20.51 | — | 10.02–19.93 | — |
| MinMax \| RawNet \| All-Time | 12.74 | 250 | 13.96 | 2/32 |
| MinMax \| RawNet \| 15y/10y/5y/3y/2y | 11.54/11.32/13.67/15.86/19.01 | — | 12.37–17.68 | — |
| MinMax \| Net/OI \| All-Time | 12.89 | 234 | 14.83 | 0/32 |
| **COT Index (MinMax 3y) = MinMax \| RawNet \| 3y** | **15.86** | **260** | **15.32** | **3/32** |
| EmpPct \| RawNet \| shipped-104w fixed window | 18.45 | 221 | 18.37 | 2/32 |
| EmpPct \| RawNet COMBINED (fut+opt) \| All-Time | 3.50 | 1335 | 3.26 | 16/32 |
| EmpPct \| NetOld (excl. spreading) \| All-Time | 5.13 | 875/1976 | 2.49 | 11/32* |
| Legacy Non-commercial net \| All-Time | 9.4–66.6 per market (gold 9.40, nasdaq 31.27, ether 66.64) | — | — | — |

\* NetOld diagnostic covers only the 19 disaggregated markets (TFF has no Old split).

## Per-market MAE, winner (worst 5 / best 5)

Worst: nasdaq **10.20**, ether **6.37**, russell **4.64**, dow **3.60**, copper **2.69**.
Then cocoa 2.51, cadusd 2.20, crude 1.84, mxnusd 1.66, sugar 1.62 — all others ≤1.61.
Best: corn 0.48, coffee 0.51, wheat_cbot 0.70, heating 0.71, eurusd 0.76.
Latest-rank misses (>1.5 pts): only nasdaq (ours 37.3 vs RRT 23.4), russell
(64.0 vs 58.8), dow (28.8 vs 30.7). Ether's latest matches (64.4 vs 64.9);
its error is historical (corr 0.79).

## Residual — Nasdaq / Ether not fixed by any formula

Probed for Nasdaq: consolidated contract (20974+) EmpPct 10y MAE 5.14 (bias
+0.58, corr 0.987) vs mini (209742) All-Time 10.20 (bias +8.95); micro E-mini
26.28; alternate TFF categories (AssetMgr/Dealer/OtherRept/TotRept) all
20–72; legacy Non-commercial 31–36; MinMax 15y 5.79. Error grows over time
(2024 MAE 1.65 → 2025 10.46 → 2026 10.63). For Ether every candidate is
6.4–6.6. Conclusion: vendor/data difference for those two markets, not a
formula difference. No per-market override applied (would be overfitting to a
single snapshot).

## History coverage (actual, verified from CFTC files)

- Disaggregated + TFF history starts **13 Jun 2006**. Per-year files exist
  only 2010+; 2006–2009 comes from the combined hist files
  `fut_disagg_txt_hist_2006_2016.zip` / `fin_fut_txt_2006_2016.zip`
  (the task brief's "Disaggregated starts 2006 / TFF starts 2009" is wrong as
  file availability goes — both reports' backfilled history starts Jun 2006,
  both in a single 2006–2016 file; TFF per-year files start 2010, same as Disagg).
- Most markets: 2006-06-13 → 2026-12-01, 1069 weeks, 104/104 in RRT window.
- Russell 2000 (239742): 605 weeks — **gap 2008→2017** (contract delisted/relisted).
- Bitcoin (133741): from 2018-04-10, 452 weeks. Ether (146021): from 2021-04-06, 296 weeks.

## Deliverables (in ~/workspace/rrt-tools/, repo/ untouched, nothing pushed)

- `build_positioning_v2.py` — winning builder (EmpPct/RawNet/All-Time, history from 2006).
- `positioning_data_v2.json` — output, 32/32 markets, asOf 01 Dec 2026.
  Verified end-to-end vs RRT: full-series MAE 1.82, exact 2223/3328;
  latest MAE 0.72, 29/32 exact.
- `calibration_v2_results.json` — all 34 candidates with per-market MAE.
- `cftc_cache_v2/` — CFTC source files (1.2 GB incl. legacy + combined probes).
  Note: `fin_*` (calibration) and `tff_*` (v2 builder) annual files duplicate
  each other; builder uses `tff_*`.

## Still approximate (unchanged from v1)

- 12-week stats: gold −2.54% / 47.6% vs RRT −0.78% / 46.1% (same method as v1,
  zone-conditional forward stats over full history; RRT's are computed over a
  longer/different history — not reproducible from shipped data alone).
- OI %, longs/shorts shares + weekly changes, crowd level: exact for gold
  (OI 6, longs 81% −1.7%, crowd 26.39%).

## Method note

Percentile = mid-rank `((less + 0.5·equal) / n) × 100`, rounded to 1 decimal,
expanding window per market up to each week (no look-ahead). Compared week by
week on the exact 104 RRT chart dates (all present in CFTC data, 104/104).
