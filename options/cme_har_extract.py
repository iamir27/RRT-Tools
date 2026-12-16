#!/usr/bin/env python3
"""CME HAR asal JSON shape: Settlements me strike/type/settle/openInterest,
Volume Details me monthData[].strikeData[] atClose. Is script se:
1) monthly Jan+Feb (15 Dec) flip sweep vs RRT 3710
2) expired week2 weeklies: expiry-day OI+settle flip vs agle din RRT switch"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cme_flip import iv_from_price, gamma, F

HAR = '/home/hatch/workspace/user/files/www.cmegroup.com_0_li4g.har'
har = json.load(open(HAR))

def settlements():
    out = {}
    for e in har['log']['entries']:
        url = e['request']['url']
        if 'Settlements/Options/Settlements' not in url:
            continue
        d = json.loads(e['response']['content']['text'])
        key = (str(d.get('dsHeader')), d.get('tradeDate'))
        out[key] = d['settlements']
    return out

def contracts(rows, F, T_days):
    T = T_days / 365.0
    cons = []
    for r in rows:
        if not str(r['strike']).replace('.', '').isdigit():
            continue
        oi = float(str(r['openInterest']).replace(',', '') or 0)
        if oi <= 0:
            continue
        K = float(r['strike']); cp = 1 if r['type'] == 'Call' else -1
        iv = iv_from_price(float(r['settle']), F, K, T, cp)
        if iv is None:
            continue
        cons.append((K, cp, iv, oi, T))
    return np.array(cons, dtype=float)

def flip(a, F, label, rrt_switch):
    if len(a)==0:
        print(label,': empty'); return None
    K, sign, iv, oi, T = a[:,0], a[:,1], a[:,2], a[:,3], a[:,4]
    grid = F * np.linspace(0.92, 1.08, 641)
    sw = sign * oi * 100.0 * 0.01
    gex = np.array([np.sum(sw * gamma(S, K, iv, T)) * S**2 for S in grid])
    cr = []
    for i in range(len(grid)-1):
        if gex[i] * gex[i+1] < 0:
            t = gex[i] / (gex[i] - gex[i+1])
            cr.append(grid[i] + t * (grid[i+1] - grid[i]))
    if not cr:
        print(f"{label}: no crossing"); return None
    c = min(cr, key=lambda x: abs(x - F))
    print(f"{label}: flip={c:.1f} dist={(c/F-1)*100:+.3f}% RRT={rrt_switch} "
          f"({(rrt_switch/F-1)*100:+.3f}%) farq={c-rrt_switch:+.1f}pts "
          f"({(c-rrt_switch)/F*100:+.3f}pp) label={'Steady' if c<F else 'Volatile'}")
    return c

S = settlements()
for k, v in S.items():
    print(k, len(v))

# monthly: dsHeader dono ka same, tradeDate same -> dict me ek hi bacha hoga; URL se alag nikalo
monthly = {}
for e in har['log']['entries']:
    url = e['request']['url']
    if 'Settlements/Options/Settlements/192' in url:
        code = url.split('monthYear=')[1][:5]
        monthly[code] = json.loads(e['response']['content']['text'])['settlements']
print('\nMonthly codes:', {k: len(v) for k, v in monthly.items()})
jan = contracts(monthly['OGF27'], F, 13)
feb = contracts(monthly['OGG27'], F, 42)
flip(jan, F, 'Monthly Jan27 full strikes', 3710)
flip(feb, F, 'Monthly Feb27 full strikes', 3710)
flip(np.vstack([jan, feb]), F, 'Monthly Jan+Feb', 3710)

# expired week2 weeklies vs agle din RRT map (settlement, switch)
rrt_next = {  # expiry tradeDate -> (RRT settlement, RRT switch, map date)
    '12/08/2026': (3797.1, 3689, '9 Dec'),
    '12/09/2026': (3801.8, 3712, '10 Dec'),
    '12/10/2026': (3745.8, 3721, '11 Dec'),
    '12/11/2026': (3743.7, 3710, '14 Dec'),
    '12/14/2026': (3689.6, 3706, '15 Dec'),
}
print('\nExpired weekly (sirf wohi expiry) vs agla RRT map:')
for (header, td), rows in S.items():
    if td in rrt_next:
        f, sw, md = rrt_next[td]
        a = contracts(rows, f, 1)
        flip(a, f, f'{header[:45]} expiry {td} -> RRT {md}', sw)
