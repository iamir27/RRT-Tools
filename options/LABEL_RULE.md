# Options label rule — observed, not assumed (Amir's order 12 Dec 2026: har cheez note karo, assume kuch nahi)

## Rule (verified on every labelled row, 9–11 Dec 2026)
- distance = vol_switch − settlement
- distance NEGATIVE (settlement vol switch se UPAR) → "Steady day", Lower confidence (Gold), dealers dampen
- distance POSITIVE (settlement vol switch se NEECHE) → "Volatile day", High confidence, dealers amplify
- Threshold points ki koi band NAHI hai — sirf zero-crossing hai. Saboot:
  - Gold 11 Dec: distance −24.8 pts (−0.66%) → Steady
  - Nasdaq 10 Dec: distance +84 pts (+0.31%) → Volatile (chhota gap, phir bhi Volatile)
  - Gold 9 Dec: −108.1 → Steady; S&P 11 Dec: +244 → Volatile
- Matlab 3–5 vs 5–10 points wali koi hadd nahi; asal sawal ye hai ke VOL SWITCH level khud kaise banta hai — wahi unknown hai, wahi calibrate karna hai.

## Har roz note karne wali cheezein (calibration.csv columns)
date, market, settlement, move, move%, top, bottom, vol_switch, distance, distance%, label, confidence, most-open calls/puts, ready time PKT, expiry, built-from day, session-ended, stale flag, source HAR.
Display arithmetic verified: top/bottom = round(settlement ± move); move% = move/settlement; distance% = distance/settlement.

## Unknown (assume NAHI karna)
- Typical move formula (straddle? realized vol? event adjustment?)
- Vol switch level formula (gamma flip hypothesis, unproven)
- Confidence rule (Gold hamesha Lower, S&P/Nasdaq High — market-based hai ya distance-based, data se confirm hoga)
- Mood panel inputs/thresholds (S&P only, Cboe SKEW named)
