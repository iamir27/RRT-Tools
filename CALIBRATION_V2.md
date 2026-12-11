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

## Residual solved — static full-history percentile + vendor series mapping (11 Dec 2026)

**The rank formula is NOT an expanding-window percentile. It is a static
percentile against the FULL history available at publication:**
`rank_t = 100 × (# history weeks with net ≤ net_t) / (# history weeks)`
(weak percentile), recomputed for every chart week against the same final
reference set. Latest rank is (almost) unchanged vs expanding — which is why
v2 latest MAE was already 0.72 — but historical chart weeks differ, most
where history is short or shifting (Ether, Nasdaq).

**Proof (all 32 markets, weak static percentile, mappings below):**
full 104-week series **MAE 0.03 pts, 3328/3328 within ±1.5** (residual is
RRT's 1-decimal rounding); latest-rank MAE ~0.02. Mid-rank static gives
MAE 0.056 / latest 0.066; weak is the exact definition (Ether 0.025,
Bitcoin 0.025, Russell 0.025, Nasdaq 0.024, Dow 0.066).

### Vendor series mapping (proven by crowd / longs-shorts / OI exact match)

Crowd level, long/short shares + weekly changes and OI 4w change match
**exactly** only for these series (futures-only, Leveraged Funds):

- **Nasdaq = spliced series:** E-mini (209742) raw net before 2010-06-15,
  then NASDAQ-100 Consolidated (20974+) raw net as-is from 2010-06-15.
  No rescaling at the splice, and no rescaling at CFTC's consolidated
  scale change on **2023-05-02** (consolidated OI/net went from
  mini/5-equivalents to mini-equivalents that week; Dow/S&P consolidated
  changed the same day). Current crowd −4.59%, LS −3.3%/+16.5%, OI +7.8% 4w
  all match consolidated, not E-mini (−5.80%, −9.2%/+5.7%, +6.4%).
- **Dow = DJIA Consolidated (12460+) only, from 2010-06-15** (no pre-2010
  backfill; adding it worsens MAE 0.07 → 1.47). Crowd +1.87% exact.
- **Russell = CME E-mini (239742) post-relisting segment only**
  (from 2017-08-15; the 2006–2008 segment is excluded from the reference).
  Crowd −6.89% exact. ICE gap splice (23977A, any weight) does not fit.
- **Ether = main Ether Cash Settled (146021) futures-only Lev, full
  history from 2021-04-06.** No Bitcoin seed, no burn-in: both worsen fit.
- S&P 500 stays E-mini (13874A), **not** consolidated — vendor mapping is
  per-market as delivered, verified market by market via crowd exactness.

Flat / average levels confirm the reference sets exactly: flat =
% of reference weeks with net < 0, average = weak percentile of mean net.
Nasdaq splice flat 55.6 / mean-rank 34.1, Dow cons 23.6 / 56.3,
Russell post-2017 85.4 / 53.9, Ether 94.6 / 32.4 — all match RRT levels.

### Per-candidate results (full 104w MAE / exact ±1.5 / latest vs RRT)

Nasdaq (RRT latest 23.4):
| Candidate | MAE | Exact | Latest |
|---|---|---|---|
| E-mini 209742 expanding (v2 current) | 10.20 | 12 | 37.3 |
| E-mini static | 11.01 | 10 | 37.3 |
| Consolidated 20974+ expanding | 6.21 | 5 | 17.7 |
| Consolidated static | 3.93 | 8 | 17.7 |
| Consolidated rescaled pre-2023 ×5, static | 7.33 | 18 | 38.4 |
| Synthetic mini+micro/10 2006+, static | 8.20 | 28 | 40.7 |
| Mini+micro raw sum, expanding | 14.58 | 11 | 60.1 |
| Micro 209747 alone, expanding | 26.29 | 4 | 90.3 |
| Consolidated net/OI, expanding | 8.28 | 15 | 43.9 |
| Consolidated COMBINED (fut+opt), expanding | 5.90 | 6 | 17.6 |
| Consolidated rolling 520w | 5.15 | 21 | 29.3 |
| Consolidated expanding from 2016 | 4.73 | 24 | 26.8 |
| Categories AssetMgr/Other/Dealer/TotRept/NonRept (cons) | 20–71 | 0–2 | — |
| **Splice mini<2010-06-15 + cons, STATIC weak** | **0.02** | **104** | **23.4** |

Ether (RRT latest 64.9):
| Candidate | MAE | Exact | Latest |
|---|---|---|---|
| Main 146021 expanding (v2 current) | 6.48 | 49 | 64.4 |
| **Main 146021 STATIC weak** | **0.03** | **104** | **64.9** |
| Main COMBINED static | 0.43 | 103 | 64.2 |
| Micro 146022 alone expanding | 15.48 | 7 | 26.7 |
| Main+micro/10 static | 3.26 | 40 | 37.7 |
| Main+micro/500 (notional) static | 0.26 | 102 | 63.3 |
| Net/OI static | 26.83 | 4 | 92.1 |
| Burn-in excl. first 52w / 104w, static | 3.39 / 9.23 | 24 / 9 | 63.3 / 76.6 |
| BTC-seeded net/OI reference | 20.31 | 3 | 87.5 |
| Categories other than Lev, static | 20–64 | 0–8 | — |

Russell (RRT latest 58.8) / Dow (RRT latest 30.7):
| Candidate | MAE | Exact | Latest |
|---|---|---|---|
| Russell CME all segments expanding (v2) | 4.55 | 7 | 64.0 |
| Russell CME all segments static | 6.18 | 0 | 64.0 |
| **Russell post-2017 segment STATIC weak** | **0.03** | **104** | **58.9** |
| Russell CME+ICE gap splice (w=0.5/1/2) static | 5.42/5.60/17.56 | 35/0/0 | 49.5/63.8/71.0 |
| Russell net/OI static | 3.42 | 25 | 63.1 |
| Dow mini 124603 expanding (v2) | 3.60 | 51 | 28.8 |
| **Dow consolidated 12460+ STATIC weak** | **0.07** | **104** | **30.7** |
| Dow splice mini<2010+cons static | 1.47 | 44 | 32.3 |
| Dow consolidated rescaled pre-2023 ×2 static | 2.57 | 55 | 27.2 |

### Contract-code / roll check 2024–2025

No code change, gap or roll break in 2024–2025 for 209742, 20974+, 209747,
146021, 239742 or 12460+ (max weekly gap 8 days, none >10d in 2024–25).
The relevant breaks are older: consolidated series inception 2010-06-15,
Russell delist/relist gap 2008-09→2017-08, name changes 2022-02-08
(NASDAQ MINI / RUSSELL E-MINI), and the consolidated scale change
2023-05-02. Nasdaq's expanding-window error growth (2024 1.65 → 2025 10.46)
was an artefact of the wrong (expanding) reference, not a data break.

### Builder implication (applied in v3 — see final section)

Change rank computation to weak static percentile vs full history as of the
latest week, and change three series mappings (Nasdaq splice, Dow
consolidated, Russell post-2017 segment). Historical chart ranks will then
shift slightly each week as the reference set grows — that is RRT's own
behaviour. No per-market formula override is involved: one global formula,
vendor series definitions verified by exact crowd/LS/OI matches.

## Applied in builder v3 (11 Dec 2026) — verified

Builder updated to the exact formula above (weak static full-history
percentile + Nasdaq splice / Dow consolidated / Russell post-2017 mappings;
S&P stays E-mini, Ether full history) and data regenerated as of
01 Dec 2026. Verification vs `admin_ajax.txt`:

- Rank, unrounded: full 104-week series **MAE 0.026 pts, 3328/3328 within
  ±1.5**; latest-rank **MAE 0.022**, 32/32 within ±1.5. Rounded to RRT's
  1 decimal: full MAE 0.002, latest MAE 0.0 — every latest rank identical
  (Nasdaq 23.4, Ether 64.9, Russell 58.8, Dow 30.7, Gold 42.8 → "43 / 100").
  Worst market is Dow (series MAE 0.06, max error 0.3); all other 31
  markets are exact at 1 decimal on every chart week.
- Same static percentile also reproduces OI % (chart MAE 0.002,
  3322/3328 exact as integers; latest OI % 32/32), flat level (31/32 exact,
  Dow 23.6 vs 23.5) and average level (32/32 exact). Crowded/capitulation
  levels = weak percentile of the empirical 90%/10% net quantile
  (crowded 32/32 exact, capitulation 31/32).
- Crowd level, longs/shorts shares + weekly changes, OI 4w change: exact
  32/32. OI level label is a pure percentile band (low <25, normal 25–50,
  building 50–75, high ≥75) — 32/32.
- 12-week stats definition also solved to near-exact: same-zone weeks,
  avgChange12w = mean((net_{t+12} − net_t)/OI_t)×100 (MAE 0.05, worst 0.25),
  positionsHigher12w = % with net_{t+12} > net_t (MAE 0.19, worst 0.5).
  Still labelled approximate — a small sample-definition residual remains.
