# Options pairing notes — 12 Dec 2026

## CME straddle availability (honest)
- cmegroup.com blocks this VM's IP: HTTP 403 "IP blocked due to suspected
  web scraping" on CmeWS settlements endpoints AND Daily Bulletin PDF
  (verified 12 Dec 2026). Scripted CME fetch from VM does NOT work.
- Live-browser check 11 Dec (prior session) read 10 Dec settlements:
  Gold Week-2 (OG2, expiry 11 Dec) ATM strike 3745 straddle 59.80
  (call 30.30 + put 29.50); Week-3 (OG3, expiry 18 Dec) strike 3750
  straddle 137.00 (66.40 + 70.60); Jan27 monthly 178.00.
  -> 11 Dec map move 67.4 / straddle 59.80 = 1.127. Only ONE straddle
     pairing point exists. 9/10 Dec straddles were NOT retrieved and
     historical settlements are not freely scriptable from here — do not
     invent them. Daily straddle must be read via live browser each day
     (or Amir HAR) and passed to pair_daily.py --straddle.
- CME Daily Bulletin 11 Dec (via browser cache): OG3 Dec26 ATM 3750
  call settle 55.70 (chg -10.70), put 62.00 (chg -8.60) -> straddle
  117.70 on 11 Dec; prior-day reconstruction 66.40/70.60 = 137.00
  matches the 11 Dec live read exactly. Bulletin change column allows
  one-day-back reconstruction when bulletin is readable.

## Realized-vol / vol-index pairing (pairing.csv, 11 rows, stale excluded)
OHLC: Yahoo GC=F/ES=F/NQ=F (stooq JS-verify blocked). Windows end prior
trading day. Ratio stability (CV = sd/mean):
- implied-vol / vol-index (^GVZ/^VIX/^VXN prior close): mean 0.943,
  CV 11.2%, range 0.805-1.194 (excl. Gold 10 Dec outlier 1.533)
- Parkinson 20d: mean 0.898, CV 6.2%, range 0.797-0.998 (ex-outlier)
- RV20 close-close: mean 0.793, CV 7.1% (ex-outlier)
- ATR20: mean 0.567, CV 7.0% (ex-outlier)
- 5/10d windows all CV 18-28% — unstable.
Gold 10 Dec (move 109.9, FOMC/CPI) is an outlier on EVERY hypothesis
(ratio ~1.5 vs ~0.9 normal) — event-day adjustment or 0DTE straddle
spike; realized/index cannot explain it.
Verdict: 20d Parkinson/RV/ATR ratios are most stable but ~0.8-0.9 mean
(not 1.0) and still ±10% — realized vol alone is not the formula.
Vol-index ratio ~0.94 is closest to a clean IV-based story. Straddle
hypothesis untestable beyond n=1 until daily live reads accumulate.

## Monday move prediction (recorded 16 Dec 2026, before the fact)
- Predicted Monday 21 Dec 2026 move/vol-index ratio ~1.13 (weekend factor),
  vs normal Tue-Fri ~0.94. Basis: Mon 14 Dec mean 1.129 (Gold 1.135,
  S&P 1.103, Nasdaq 1.149); Tue 15 Dec mean 0.926, non-Monday mean 0.939.
- Lock criterion: if Monday 21 Dec ratio lands 1.05-1.20 AND Tue-Fri that
  week stay ~0.94, move formula locks as vol-index x 0.94 normal /
  x ~1.13 Monday (weekend variance weight w~0.22). If Monday ratio ~0.94,
  weekend hypothesis is rejected and 14 Dec was something else.
