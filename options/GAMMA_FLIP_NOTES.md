# Gamma flip vs RRT vol switch — first build, Mon 14 Dec 2026

Script: `gamma_flip.py` (cache in `gamma_data/`, results `gamma_flip_results.json`).
Data: CBOE delayed JSON via `cdn-api.cboe.com` (cdn.cboe.com 307-redirects
there; not following redirect = 403). ALL of _SPX, _NDX, SPY, QQQ, GLD
available free. Snapshot 14:34 UTC Mon 14 Dec (09:34 ET, ~15 min delayed,
OI = Friday close) vs RRT Monday map built from Friday settlement —
timing reasonably aligned, both rest on Friday OI. Compare distance-from-spot
% and regime sign primarily, per plan.

## RRT Monday reference
| Market | Settlement | Vol switch | Switch vs settlement | Label |
|---|---|---|---|---|
| S&P 500 | 7068.8 | 7266 | +2.79% | Volatile |
| Nasdaq 100 | 26322 | 26627 | +1.16% | Volatile |
| Gold | 3743.7 | 3710 | −0.90% | Steady |

## Profile method, OI-weighted (main candidate)
Flip distance vs spot; futures-converted level in brackets (proportional).

| Underlying (spot) | all expiries | ≤30d | front ≤7d | 0DTE |
|---|---|---|---|---|
| _SPX (7066.17) | +3.52% [7317.9] | +2.40% [7238.5] | +1.98% [7208.5] | +0.73% [7120.1] |
| SPY (707.60) | +2.07% [7214.8] | +1.15% [7150.2] | +0.99% [7138.7] | +0.03% [7070.8] |
| _NDX (26312.85) | +1.94% [26833.5] | +1.33% [26671.6] | +1.62% [26747.1] | −0.05% [26310.1] |
| QQQ (641.89) | +2.67% [27024.9] | +1.60% [26743.4] | +1.54% [26727.9] | +0.10% [26347.3] |
| GLD (338.82) | +0.73% [3771.0] | −0.16% [3737.9] | +0.03% [3744.8] | −0.15% [3737.9] |

Regime (spot below flip = Volatile/−GEX, above = Steady/+GEX):
- S&P: Volatile in every OI profile variant — matches RRT. GEX@spot −88bn (all).
- Nasdaq: Volatile for all/≤30d/front7 OI profile — matches RRT; 0DTE flips
  to Steady (flip essentially at spot) — 0DTE-only ruled out for Nasdaq.
- Gold (GLD proxy): all-expiry gives Volatile — WRONG vs RRT Steady;
  ≤30d/0DTE give Steady but flip only −0.15% below spot vs RRT −0.90%.
  GLD proxy remains weakest link, as research warned.

Closest single variant today: **≤30d OI profile** — S&P +2.40% vs RRT +2.79%
(−0.39pp), Nasdaq +1.33% vs +1.16% (+0.17pp), Gold regime right, distance
−0.16% vs −0.90%. All-expiry OI profile overshoots both equities by a
similar ~+0.75pp (S&P +3.52 vs +2.79; Nasdaq +1.94 vs +1.16) — consistent
with a trigger-style downward offset from all-expiry flip, OR with an
expiry-restricted book. One day cannot separate those; daily snapshots can.

## Other variants — ruled out / weak today
- Volume-weighted profile: flips hug spot (S&P +0.5–0.6%, Nasdaq −0.5%
  = wrong regime, Gold −0.11%). Not the switch.
- Cumulative per-strike shortcut: crossings absurdly far (S&P 215, Nasdaq
  5004, GLD 5.23 for all-expiry OI) or none — deep-strike put gamma
  dominates cumulative sum. Not RRT's construction in this naive form.
- 0DTE-only: flip at spot everywhere; RRT switch is 1–3% away. Ruled out.

## Basis conversion
Index: additive vs proportional differ by <0.2 pts (SPX basis +2.63,
NDX +9.15) — indistinguishable, either fine. ETF proxies: proportional
only (additive in ETF units is meaningless; script prints it for
completeness, ignore for SPY/QQQ/GLD).

## Next
- Snapshot CBOE JSON daily alongside each HAR (before US open ideally,
  OI = prior close = same basis RRT builds from) and fit variant +
  offset across days. Parameter set identified by distance-% fit,
  not single-day level equality.
- Gold: GLD ≤30d regime right; distance gap −0.74pp may be proxy error
  (CME GC options not free). Watch sign consistency across days.

## Daily automation (set up 14 Dec 2026 evening)
- `gamma_flip.py` is now date-aware: US session date via America/New_York,
  RRT reference read from latest `calibration.csv` rows (no hard-coded map),
  raw JSON archived to `gamma_data/<date>/`, results to
  `gamma_flip_results_<date>.json` (latest copies kept for compatibility).
  14 Dec raw snapshot archived before the change; cached re-run reproduced
  the table above exactly.
- Cron `rrt-cboe-gamma-snapshot`: Mon-Fri 09:00 America/New_York
  (19:00 PKT in winter, before US open, OI = prior close), silent on
  success, reports only on failure. Comparison reported with daily HAR.

## Gold proxy route tests (16 Dec 2026, archived 14+15 Dec GLD)
Key fix: compare flip distance vs GLD prev_day_close (the OI-basis day,
same basis RRT builds from), NOT snapshot spot. Snapshot spot is next
session premarket/open and flipped the 15 Dec regime verdict wrongly.
- le30d OI profile: 14 Dec -0.73% vs RRT -0.90% (err +0.17pp, Steady OK);
  15 Dec +0.75% vs RRT +0.44% (err +0.31pp, Volatile OK). Both regimes
  correct. Trigger offset ~-0.24pp would centre both.
- front-expiry only: +0.17pp / -0.06pp errors, both regimes correct —
  closest on 2 days, but n=2, do not lock yet.
- le14/front7: errors +0.33..+0.50pp, regimes correct.
- all/le45/monthly: wrong regime 14 Dec and/or errors >1pp — rejected.
- IV skew-shift (sticky-delta approx, both signs): flip moves <=0.12pp,
  negligible — not the missing piece.
- GLD->GC scaling: proportional daily ratio (11.049 / 10.895) vs fixed 11x
  changes level only, distance % invariant; use proportional.
Route B (CME GC options OI): script fetch still 403 (Daily Bulletin PDF
and CmeWS, verified 16 Dec); Barchart 202 empty (bot wall); Yahoo options
401 crumb; Nasdaq API serves GLD chain only (200), not CME GC. CME GC OI
by strike is browser-read only from here — no free scriptable source found.

## 2026-12-16 raat: expiry sweep + CME feasibility
- expiry_sweep.py: 28 variants (pehli 1-20 expiries, DTE caps 0-90, 0DTE-baghair) x 14-16 Dec, prev-close basis. EXPIRY_SWEEP.md priority list, har naye snapshot pe dobara chalao.
- Teeno mila ke best: 21 din tak 9/9 label, MAE 0.64pp. Gold pehli 2-3 expiry MAE 0.13pp 3/3. S&P 30d 0.64, Nasdaq saari 0.77.
- ETF source index se qareeb: SPY saari MAE 0.40, QQQ 7d MAE 0.22 — mumkin RRT teeno ETF (SPY/QQQ/GLD) use karta hai.
- Offset test: Gold saari expiries bias +1.11pp, offset ke baad MAE 0.09 label 3/3; n=3, overfit risk, lock nahi.
- CME browser test (device Chrome, logged out): Volume & OI + Settlements tabs pe per-strike OI aur settlement FREE readable (weekly ~200 rows, monthly Jan27 ~900 rows, 15 Dec final OI). Quotes chain login-gated. IV column nahi — settlement se Black-76 IV nikaalna padega. URLs: cmegroup.com gold volume/options?optionProductId=192 (monthly), 10147 (weekly Wed). Extraction bara hai, GLD 0.13pp pe hai is liye CME backup route.
- IAU CBOE data stale (23 Nov ts), GDX available lekin miners ETF.
- CME extraction 16 Dec raat (browser, 15 Dec final): weekly W3Dec (expiry 16 Dec) 189 rows, OI sums verified call 2614/put 2694; monthly Jan27 (expiry 28 Dec) strikes 3000-4500, 301 rows. CSVs cme_data/, script cme_flip.py. F=3738.1 = RRT settlement exact.
- CME flip vs RRT switch 3710 (-0.752%): weekly only 3726.3 (+0.436pp), monthly only 3706.6 (-0.092pp), weekly+monthly 3712.7 (+0.073pp, 2.7 pts). GLD best 0.13pp se qareeb, exact nahi. Baaki expiries (Feb monthly, doosri weeklies) missing — Amir download karega.
- ATM IV: weekly 27.7%, monthly 24.3%. Move 58.5: monthly IV 1d/252 = 57.2 qareeb.
- Amir CME HAR 17 Dec 00:01 (www.cmegroup.com_0_li4g.har, 322 entries): monthly Jan+Feb settlements+volume complete 15 Dec. Weeklies Ghalat expiry: settlements Week2 expired (tradeDates 8-14 Dec), volume Jan week1. Nearest weeklies (Week3 Dec) missing.
- Settlements JSON me openInterest bhi hai — sirf settlements page kaafi hai, volume alag nahi chahiye.
- Monthly full-strike flips vs 3710: Jan 3701.6 (-8.4), Feb 3689.1, Jan+Feb 3698.4 (-11.6). Band 3000-4500 Jan 3706.6, weekly+monthly 3712.7 ab bhi best. Feb shamil karna door le gaya.
- Expired weekly settlements expiry-value hain, IV nahi nikalta.
- Parser cme_har_sweep.py generic tha, asal shape cme_har_extract.py me hai.
- Amir dusri HAR (www.cmegroup2.com_1_hxah.har): Friday Week3 settlements 15 Dec complete. **Monthly Jan27 full + Friday W3 flip = 3710.1 vs RRT 3710, farq 0.1pt (0.003pp)**. Jan+Wed+Fri 3714.2. Sirf Friday 3735.4.
- Dusri 42MB HAR upload nahi hui, Amir ko zip karke bhejne ko kaha — baaki weeklies (Mon/Tue/Thu) combos test ke liye chahiye.
- Zip HAR (817 entries) complete: weeklies W3 Mon-Fri + Tue W4 settlements 15 Dec. cme_combo_sweep.py: 127 combinations, top Wed+Fri+Mon+Jan+Feb 3710.0, Fri+Jan 3710.1, kai combos 1pt ke andar — ek din se lock nahi, roz verification chahiye.
- Plan: roz browser se CME settlements (monthly nearest + Friday weekly + baaki) khud nikaalna, Amir sirf RRT HAR. Jo combo har roz exact wahi formula.
