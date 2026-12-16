#!/usr/bin/env python3
"""Vol-switch variant score sheet: har tareeqa (expiry set) vs RRT, roz ke snapshots se.
Basis: flip distance vs prev_day_close (OI-basis day, wahi jis se RRT map banta hai).
Snapshot date D ka CBOE data RRT ke D wale map se milta hai (dono D-1 close/OI pe).
Chalao: python3 score_sheet.py  -> SCORE_SHEET.md likhta hai + print karta hai."""
import json, csv, glob, os, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
SYM2M = {'_SPX': 'sp500', '_NDX': 'nasdaq', 'GLD': 'gold'}
VARIANTS = ['all/oi/profile', 'le30d/oi/profile', 'front7/oi/profile', '0dte/oi/profile']
NAMES = {'all/oi/profile': 'Saari expiries', 'le30d/oi/profile': '30 din tak',
         'front7/oi/profile': 'Pehli 7 din', '0dte/oi/profile': 'Sirf aaj wali (0DTE)'}

cal = {}
for r in csv.DictReader(open(os.path.join(HERE, 'calibration.csv'))):
    if r['distance_pct']:
        cal[(r['date'], r['market'])] = r

rows = []  # date, market, variant, own_dist, rrt_dist, err, regime_ok
for f in sorted(glob.glob(os.path.join(HERE, 'gamma_flip_results_20*.json'))):
    res = json.load(open(f)); d = res['date']
    for sym, m in SYM2M.items():
        if (d, m) not in cal or sym not in res['results']:
            continue
        rrt = float(cal[(d, m)]['distance_pct'])
        raw = json.load(open(os.path.join(HERE, 'gamma_data', d, f'cboe_{sym}.json')))['data']
        prev = raw['prev_day_close']
        for v in VARIANTS:
            var = res['results'][sym]['variants'].get(v)
            if not var:
                continue
            own = (var['flip'] / prev - 1) * 100
            rows.append(dict(date=d, market=m, variant=v, own=own, rrt=rrt,
                             err=own - rrt, ok=(own > 0) == (rrt > 0)))

def agg(sel):
    if not sel: return None
    return dict(n=len(sel), ok=sum(r['ok'] for r in sel),
                mae=statistics.mean(abs(r['err']) for r in sel),
                bias=statistics.mean(r['err'] for r in sel))

lines = ['# Vol Switch Score Sheet — konsa tareeqa jeet raha hai', '',
         'Basis: apna flip vs pichle din ka close (wahi din jis se RRT map banta hai).',
         'Label sahi = Steady/Volatile RRT jaisa. Farq = apna distance minus RRT distance (pp).', '']
dates = sorted({r['date'] for r in rows})
lines.append(f"Din shamil: {', '.join(dates)} ({len(dates)} din, {len(rows)//len(VARIANTS)} market-din)")
lines += ['', '## Kul mila ke (teeno markets)', '',
          '| Tareeqa | Label sahi | Aam farq (MAE) | Rujhan (bias) |', '|---|---|---|---|']
for v in VARIANTS:
    a = agg([r for r in rows if r['variant'] == v])
    lines.append(f"| {NAMES[v]} | {a['ok']}/{a['n']} | {a['mae']:.2f}pp | {a['bias']:+.2f}pp |")
for m, title in [('sp500', 'S&P 500'), ('nasdaq', 'Nasdaq 100'), ('gold', 'Gold (GLD proxy)')]:
    lines += ['', f'## {title}', '', '| Tareeqa | Label sahi | Aam farq | Rujhan |', '|---|---|---|---|']
    for v in VARIANTS:
        a = agg([r for r in rows if r['variant'] == v and r['market'] == m])
        if a: lines.append(f"| {NAMES[v]} | {a['ok']}/{a['n']} | {a['mae']:.2f}pp | {a['bias']:+.2f}pp |")
lines += ['', '## Roz ki tafseel (apna % vs RRT %)', '']
for d in dates:
    lines.append(f"### {d}")
    for m in ['gold', 'sp500', 'nasdaq']:
        sel = [r for r in rows if r['date'] == d and r['market'] == m]
        if not sel: continue
        cells = ' · '.join(f"{NAMES[r['variant']]} {r['own']:+.2f}%{' ✓' if r['ok'] else ' ✗'}" for r in sel)
        lines.append(f"- {m}: RRT {sel[0]['rrt']:+.2f}% | {cells}")
    lines.append('')
out = '\n'.join(lines)
open(os.path.join(HERE, 'SCORE_SHEET.md'), 'w').write(out + '\n')
print(out)
