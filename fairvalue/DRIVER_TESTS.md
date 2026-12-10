# Fair Value — driver tests (corrected, 10 Dec 2026)

Source data: RRT embedded JSON per asset, extracted from the 9 Dec 2026 HARs
(`~/workspace/rrt-tools/fairvalue/data/{gold,sp500,us30,nas100}.json`),
5,020 daily price+fair points, 2006-12-26 → 2026-12-08.
Public drivers: FRED CSVs downloaded free, no key
(GFDEBTN federal debt, WALCL Fed balance sheet, CPIAUCSL, M2SL, GDPC1,
DGS10, DFII10, DTWEXBGS, DGS2, FEDFUNDS, BAA10Y).
Script: `/tmp/fvtest/test_drivers.py` (first version had a DataFrame-alignment
bug that computed sections A–C on ~18 points — those numbers are discarded;
the numbers below are recomputed with each series loaded directly from its
own CSV, n=5,020 days / 4,768 YoY points).

## Headline findings

1. **The three equity fair series share ONE growth shape.** Daily log-changes
   of fair correlate 1.000 between S&P 500, US 30 and Nasdaq 100; Gold
   correlates 0.95 with them. The "debt-driven anchor" is a single common
   series, scaled per asset (fair CAGRs 2006–2026: Gold 8.7%, S&P 12.8%,
   US30 10.7%, Nasdaq 19.9%).
2. **US federal debt is the strongest single driver.** Level correlation
   log(fair) vs log(debt): Gold 0.919, equities 0.992. YoY growth
   correlation: Gold 0.50 (weak), S&P 0.862, US30 0.882, Nasdaq 0.882.
3. **Debt alone does NOT reproduce fair value exactly.** Log-log OLS on
   debt only: R² Gold 0.845 / S&P 0.984 / US30 0.985 / Nasdaq 0.985;
   MAPE Gold 13.6% / S&P 6.2% / US30 5.0% / Nasdaq 9.1%.
   Adding Fed balance sheet barely helps (R² +0.002–0.009).
4. **A 4-driver fit is closer but looks like overfitting, not the formula.**
   log(debt)+log(WALCL)+log(CPI)+log(M2): R² 0.962–0.996, MAPE Gold 5.8% /
   S&P 3.2% / US30 2.6% / Nasdaq 4.6% — but coefficients are implausible
   (e.g. Gold: CPI +2.37, M2 −1.95) and all inputs trend together, so this
   is curve-fitting, not evidence of the true model.
5. **Valuation gauge bars.y ≈ 10-year rolling z-score of log(price/fair).**
   MAE 0.31–0.38, correlation 0.91–0.95 across all 4 assets (n=82 months,
   2017+, the only months a 120-month window can score). Expanding-window
   z-score fails for equities (corr 0.14–0.34). Best candidate so far —
   NOT proven exact.
6. **tops/bottoms remain UNRESOLVED.** Tested: mean of positive/negative
   bars over full history, last 5/10/15 years, since 2010/2015/2020, mean ± SD
   — none matches (Gold 1.06/−1.19, S&P 0.34/−0.99, US30 0.23/−1.26,
   Nasdaq 0.36/−1.02). Closest single hit: Gold last-60m mean of negative
   bars −1.21 vs bottoms −1.19, but its positive mean 1.32 ≠ tops 1.06 and
   no other asset matches, so this is coincidence, not a solution.

## Full corrected numbers

### Level correlation log(fair) vs log(driver)

| driver | Gold | S&P 500 | US 30 | Nasdaq 100 |
|---|---|---|---|---|
| GFDEBTN (debt) | 0.919 | 0.992 | 0.992 | 0.992 |
| WALCL (Fed assets) | 0.825 | 0.941 | 0.946 | 0.946 |
| CPIAUCSL | 0.918 | 0.941 | 0.938 | 0.938 |
| M2SL | 0.855 | 0.960 | 0.961 | 0.961 |
| GDPC1 | 0.853 | 0.927 | 0.925 | 0.925 |

(All trending series — high level correlation is weak evidence on its own.)

### YoY growth correlation (fair 1y growth vs driver 1y growth)

| driver | Gold | S&P 500 | US 30 | Nasdaq 100 |
|---|---|---|---|---|
| GFDEBTN | 0.500 | 0.862 | 0.882 | 0.882 |
| WALCL | 0.246 | 0.665 | 0.694 | 0.694 |
| CPIAUCSL | 0.187 | −0.258 | −0.282 | −0.282 |
| M2SL | −0.226 | 0.184 | 0.231 | 0.231 |

### OLS log(fair) ~ drivers (R² / MAPE in levels)

| model | Gold | S&P 500 | US 30 | Nasdaq 100 |
|---|---|---|---|---|
| log debt | 0.845 / 13.6% | 0.984 / 6.2% | 0.985 / 5.0% | 0.985 / 9.1% |
| log debt + log WALCL | 0.854 / 13.3% | 0.986 / 6.2% | 0.987 / 4.9% | 0.987 / 8.8% |
| log debt + WALCL + CPI | 0.860 / 12.4% | 0.986 / 6.3% | 0.988 / 5.0% | 0.988 / 9.0% |
| debt + WALCL + CPI + M2 | 0.962 / 5.8% | 0.996 / 3.2% | 0.996 / 2.6% | 0.996 / 4.6% |
| log CPI alone | 0.842 / 11.9% | 0.886 / 17.7% | 0.879 / 15.4% | 0.879 / 29.4% |
| log M2 alone | 0.732 / 17.9% | 0.921 / 14.7% | 0.923 / 12.0% | 0.923 / 22.2% |

### bars.y vs rolling z-score of log(price/fair)

| window | Gold MAE/corr | S&P MAE/corr | US30 MAE/corr | Nasdaq MAE/corr |
|---|---|---|---|---|
| 12m | 1.03 / 0.39 | 1.26 / 0.01 | 1.21 / 0.04 | 1.19 / 0.10 |
| 24m | 0.85 / 0.62 | 0.86 / 0.57 | 0.89 / 0.52 | 0.89 / 0.52 |
| 36m | 0.68 / 0.78 | 0.76 / 0.67 | 0.85 / 0.58 | 0.85 / 0.61 |
| 60m | 0.41 / 0.90 | 0.75 / 0.68 | 0.83 / 0.58 | 0.84 / 0.62 |
| 120m | 0.38 / 0.95 | 0.36 / 0.92 | 0.31 / 0.93 | 0.36 / 0.91 |
| expanding | 0.35 / 0.94 | 0.87 / 0.15 | 0.71 / 0.27 | 0.76 / 0.34 |

### Gauge vs yields/dollar (log(price/fair) level correlation)

Gold: near zero for all (DGS10 −0.02, real yield −0.11, dollar −0.07).
Equities: 2y yield +0.42–0.46, Fed funds +0.42–0.47, 10y +0.35–0.40,
real yield +0.32–0.36, credit spread −0.29–0.35, dollar ~0. Weak-to-moderate;
no yield/dollar variable explains the gauge.

## What is still unknown

- Fair value itself: no tested driver or combination reproduces it exactly.
  Best single driver (debt) leaves 5–14% MAPE; best 4-driver fit leaves
  2.6–5.8% but with implausible coefficients — likely overfit.
- tops/bottoms derivation; what sets the rally-watch constant k per asset
  (Gold 0.9376, S&P 0.9160, US30 0.9168, Nasdaq 0.8879); Gold scenario-fan
  extra width ("dollar moves"); scenario-path shape construction;
  "No recession signal" / "Post-QT" badge triggers.
- Next tests worth trying: debt-per-capita / debt-to-GDP, nominal GDP,
  S&P earnings (Shiller CAPE data), 10y real yield as a discount rate in a
  dividend-discount form, and fitting the COMMON anchor series once
  (equities share it) instead of per asset.
