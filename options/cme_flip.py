#!/usr/bin/env python3
"""CME Gold gamma flip from per-strike OI + settlement (15 Dec 2026 final).
IV Black-76 inversion from settlement, F=3738.1 (Feb27 settlement = RRT settlement).
Variants: weekly only / monthly only / dono. RRT 16 Dec switch 3710 (-0.75%)."""
import csv, math, os
import numpy as np
from math import erf, exp, log, sqrt, pi

HERE = os.path.dirname(os.path.abspath(__file__))
F = 3738.1
RRT_SWITCH = 3710.0

def N(x): return 0.5 * (1 + erf(x / sqrt(2)))

def b76(F, K, T, iv, cp):
    if iv <= 0 or T <= 0:
        return max(F - K, 0) if cp > 0 else max(K - F, 0)
    d1 = (log(F / K) + 0.5 * iv * iv * T) / (iv * sqrt(T))
    d2 = d1 - iv * sqrt(T)
    if cp > 0:
        return F * N(d1) - K * N(d2)
    return K * N(-d2) - F * N(-d1)

def iv_from_price(price, F, K, T, cp):
    intrinsic = max(F - K, 0) if cp > 0 else max(K - F, 0)
    if price - intrinsic <= 0.051:   # tick floor, time value ~0
        return None
    lo, hi = 0.001, 3.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if b76(F, K, T, mid, cp) < price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

def load(fn, T_days):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'cme_data', fn))))
    call_oi = sum(float(r['call_oi'] or 0) for r in rows)
    put_oi = sum(float(r['put_oi'] or 0) for r in rows)
    print(f"{fn}: rows={len(rows)} call_OI={call_oi:.0f} put_OI={put_oi:.0f}")
    T = T_days / 365.0
    cons = []  # K, sign, iv, oi, T
    for r in rows:
        K = float(r['strike'])
        for cp, oi_k, px_k in ((1, 'call_oi', 'call_settle'), (-1, 'put_oi', 'put_settle')):
            oi = float(r[oi_k] or 0)
            if oi <= 0:
                continue
            iv = iv_from_price(float(r[px_k]), F, K, T, cp)
            if iv is None:
                continue
            cons.append((K, cp, iv, oi, T))
    return np.array(cons, dtype=float)

def gamma(S, K, iv, T):
    d1 = (np.log(S / K) + 0.5 * iv**2 * T) / (iv * np.sqrt(T))
    return np.exp(-0.5 * d1**2) / (S * iv * np.sqrt(T) * sqrt(2 * pi))

def flip(a, label):
    K, sign, iv, oi, T = a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4]
    grid = F * np.linspace(0.92, 1.08, 641)
    sw = sign * oi * 100.0 * 0.01
    gex = np.array([np.sum(sw * gamma(S, K, iv, T)) * S**2 for S in grid])
    crossings = []
    for i in range(len(grid) - 1):
        if gex[i] * gex[i + 1] < 0:
            t = gex[i] / (gex[i] - gex[i + 1])
            crossings.append(grid[i] + t * (grid[i + 1] - grid[i]))
    gex_f = np.sum(sw * gamma(F, K, iv, T)) * F**2
    print(f"\n{label}: contracts={len(a)} GEX@F={gex_f/1e9:+.3f}bn crossings={[round(c,1) for c in crossings]}")
    if crossings:
        c = min(crossings, key=lambda x: abs(x - F))
        print(f"  flip={c:.1f} dist={(c/F-1)*100:+.3f}%  RRT switch={RRT_SWITCH} "
              f"({(RRT_SWITCH/F-1)*100:+.3f}%) farq={c-RRT_SWITCH:+.1f} pts "
              f"({(c/F-RRT_SWITCH/F)*100:+.3f}pp) label={'Steady' if c < F else 'Volatile'} (RRT Steady)")
    return crossings

for tw in (0.5, 1.0, 1.5):
    print(f"\n===== weekly T={tw}d, monthly T=13d =====")
    wk = load('gold_2026-12-15_weekly_w3dec.csv', tw)
    mo = load('gold_2026-12-15_monthly_jan27.csv', 13.0)
    flip(wk, 'Sirf weekly')
    flip(mo, 'Sirf monthly Jan27')
    flip(np.vstack([wk, mo]), 'Weekly + Monthly')

# ATM IV / straddle check (move formula)
print("\nATM check F=3738.1, RRT move 58.5 (1.56%)")
for fn, T in (('gold_2026-12-15_weekly_w3dec.csv', 1.0),
              ('gold_2026-12-15_monthly_jan27.csv', 13.0)):
    rows = {float(r['strike']): r for r in csv.DictReader(open(os.path.join(HERE, 'cme_data', fn)))}
    for K in (3735.0, 3740.0, 3745.0):
        r = rows[K]
        print(f"{fn} K={K:.0f} straddle={float(r['call_settle'])+float(r['put_settle']):.2f} "
              f"callIV={iv_from_price(float(r['call_settle']),F,K,T/365,1)} "
              f"putIV={iv_from_price(float(r['put_settle']),F,K,T/365,-1)}")
