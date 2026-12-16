#!/usr/bin/env python3
"""Expiry sweep: pehli 1,2,3,... expiries aur DTE caps — har tareeqa vs RRT.
Snapshots gamma_data/<date>/ (14,15,16 Dec 2026) + calibration.csv.
Basis: flip vs prev_day_close. Offset test bhi: best constant offset ke baad MAE/label.
Output: EXPIRY_SWEEP.md (priority list) + print.
Chalao: python3 expiry_sweep.py  (naye snapshot ke baad dobara chalao, khud shamil ho jayega)"""
import csv, json, os, statistics
from datetime import date
import numpy as np
import gamma_flip as gf

HERE = os.path.dirname(os.path.abspath(__file__))
SYM2M = {'_SPX': 'sp500', 'SPY': 'sp500', '_NDX': 'nasdaq', 'QQQ': 'nasdaq', 'GLD': 'gold'}
MAIN = {'_SPX', '_NDX', 'GLD'}

cal = {}
for r in csv.DictReader(open(os.path.join(HERE, 'calibration.csv'))):
    if r['distance_pct']:
        cal[(r['date'], r['market'])] = float(r['distance_pct'])

def flip_fast(spot, a):
    """profile flip, 161-pt grid (ranking ke liye kaafi)."""
    K, sign, iv, w = a[:, 0], a[:, 1], a[:, 2], a[:, 3]
    T = np.maximum(a[:, 5], 0.25) / 365.0
    grid = spot * np.linspace(0.92, 1.08, 161)
    sw = sign * w * 100.0 * 0.01
    gex = np.array([np.sum(sw * gf.bs_gamma(S, K, iv, T)) * S**2 for S in grid])
    flip, _ = gf.zero_crossing_nearest(grid, gex, spot)
    return flip

def variants(a):
    """name -> subset. Pehli N expiries + DTE caps."""
    dtes = sorted(set(a[:, 5].astype(int)))
    out = {}
    for n in [1, 2, 3, 4, 5, 6, 8, 10, 15, 20]:
        if n < len(dtes):
            out[f'pehli {n} expiry'] = a[np.isin(a[:, 5], dtes[:n])]
    for cap in [0, 1, 2, 3, 5, 7, 10, 14, 21, 30, 45, 60, 90]:
        sub = a[a[:, 5] <= cap]
        if 0 < len(sub) < len(a):
            out[f'{cap} din tak'] = sub
    out['saari expiries'] = a
    # 0DTE hata ke pehli N (vendor kabhi aaj wali chhod deta hai)
    rest = a[a[:, 5] > 0]
    rdtes = sorted(set(rest[:, 5].astype(int)))
    for n in [1, 2, 3, 5]:
        if n < len(rdtes):
            out[f'0DTE ke baghair pehli {n}'] = rest[np.isin(rest[:, 5], rdtes[:n])]
    return out

rows = []  # sym, market, date, variant, own, rrt, err, ok
dates = sorted(d for d in os.listdir(os.path.join(HERE, 'gamma_data'))
               if os.path.isdir(os.path.join(HERE, 'gamma_data', d)))
for d in dates:
    gf.TODAY = date.fromisoformat(d)
    for sym, mkt in SYM2M.items():
        if (d, mkt) not in cal:
            continue
        path = os.path.join(HERE, 'gamma_data', d, f'cboe_{sym}.json')
        if not os.path.exists(path):
            continue
        payload = json.load(open(path))
        spot, ts, a = gf.parse(sym, payload)
        prev = float(payload['data']['prev_day_close'])
        rrt = cal[(d, mkt)]
        for name, sub in variants(a).items():
            if len(sub) == 0 or sub[:, 3].sum() <= 0:
                continue
            flip = flip_fast(spot, sub)
            if flip is None:
                continue
            own = (flip / prev - 1) * 100
            rows.append(dict(sym=sym, market=mkt, date=d, variant=name,
                             own=own, rrt=rrt, err=own - rrt,
                             ok=(own > 0) == (rrt > 0)))
    print(f'{d} done, rows={len(rows)}')

def agg(sel):
    if not sel:
        return None
    bias = statistics.mean(r['err'] for r in sel)
    # offset test: har number ko -bias se hatao, phir label/MAE
    ok_off = sum(((r['own'] - bias) > 0) == (r['rrt'] > 0) for r in sel)
    mae_off = statistics.mean(abs(r['err'] - bias) for r in sel)
    return dict(n=len(sel), ok=sum(r['ok'] for r in sel),
                mae=statistics.mean(abs(r['err']) for r in sel), bias=bias,
                ok_off=ok_off, mae_off=mae_off)

def table(sel_rows, title):
    names = sorted({r['variant'] for r in sel_rows})
    scored = [(name, agg([r for r in sel_rows if r['variant'] == name])) for name in names]
    scored = [(n, a) for n, a in scored if a]
    scored.sort(key=lambda x: (-x[1]['ok'], x[1]['mae']))
    lines = [f'## {title}', '',
             '| Priority | Tareeqa | Label sahi | Aam farq | Rujhan | Offset ke baad label | Offset ke baad farq |',
             '|---|---|---|---|---|---|---|']
    for i, (name, a) in enumerate(scored, 1):
        lines.append(f"| {i} | {name} | {a['ok']}/{a['n']} | {a['mae']:.2f}pp | "
                     f"{a['bias']:+.2f}pp | {a['ok_off']}/{a['n']} | {a['mae_off']:.2f}pp |")
    lines.append('')
    return lines, scored

main_rows = [r for r in rows if r['sym'] in MAIN]
lines = ['# Expiry Sweep — priority list (konsa formula sab se fit hai)', '',
         f"Din: {', '.join(dates)} · Basis: flip vs pichle din ka close · "
         'Farq = apna minus RRT (pp).', '',
         'Offset ke baad = agar RRT har roz ek fixed farq se hata ke rakhta ho,',
         'to woh farq hata ke score kaisa banta hai (offset test).', '']
for mkt, title in [('sp500', 'S&P 500 (_SPX)'), ('nasdaq', 'Nasdaq 100 (_NDX)'),
                   ('gold', 'Gold (GLD proxy)')]:
    l, _ = table([r for r in main_rows if r['market'] == mkt], title)
    lines += l
l, overall = table(main_rows, 'Teeno markets mila ke (main sources)')
lines += l
# alternative sources: SPY vs _SPX, QQQ vs _NDX (same variants, alag underlying)
for sym, title in [('SPY', 'S&P alternative source (SPY ETF)'),
                   ('QQQ', 'Nasdaq alternative source (QQQ ETF)')]:
    l, _ = table([r for r in rows if r['sym'] == sym], title)
    lines += l
out = '\n'.join(lines)
open(os.path.join(HERE, 'EXPIRY_SWEEP.md'), 'w').write(out + '\n')
print(out)
