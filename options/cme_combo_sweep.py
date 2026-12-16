#!/usr/bin/env python3
"""Saari zinda expiries (15 Dec 2026) ke har combination ka flip vs RRT 3710.
Data: 3 HAR files (monthly Jan/Feb + weeklies W3/W4 settlements, OI settlements me hi hai)."""
import json, itertools
import numpy as np
src = open('cme_flip.py').read().split('for tw in')[0]
exec(src)  # F, iv_from_price, gamma, load
from cme_har_extract import contracts, monthly

HARS = ['cme_data/har2/www.cmegroup_settlement.com.har',
        '/home/hatch/workspace/user/files/www.cmegroup2.com_1_hxah.har']
found = {}
for path in HARS:
    har = json.load(open(path))
    for e in har['log']['entries']:
        url = e['request']['url']
        if 'Settlements/Options/Settlements' in url and e['response']['content'].get('text'):
            d = json.loads(e['response']['content']['text'])
            if d.get('tradeDate') == '12/15/2026' and len(d['settlements']) > 200:
                found[str(d['dsHeader'])] = d['settlements']

EXP = [  # naam, header me lafz, expiry din 15 Dec se
    ('Wed W3', 'Wednesday Option - Week 3', 1),
    ('Thu W3', 'Thursday Option - Week 3', 2),
    ('Fri W3', 'Friday Option - Week 3', 3),
    ('Mon W3', 'Monday Option - Week 3', 6),

    ('Tue W4', 'Tuesday Option - Week 4', 7),
]
books = {}
for name, frag, days in EXP:
    rows = next(v for k, v in found.items() if frag in k)
    books[name] = contracts(rows, F, max(days, 0.5))
    print(name, 'rows', len(rows), 'contracts', len(books[name]))
books['Monthly Jan'] = contracts(monthly['OGF27'], F, 13)
# Feb monthly pehli HAR se
har = json.load(open('/home/hatch/workspace/user/files/www.cmegroup.com_0_li4g.har'))
for e in har['log']['entries']:
    url = e['request']['url']
    if 'Settlements/Options/Settlements/192' in url and 'monthYear=OGG27' in url:
        books['Monthly Feb'] = contracts(
            json.loads(e['response']['content']['text'])['settlements'], F, 42)
        break
print({k: len(v) for k, v in books.items()})

grid = F * np.linspace(0.92, 1.08, 641)
curves = {}
for name, a in books.items():
    K, sign, iv, oi, T = a[:,0], a[:,1], a[:,2], a[:,3], a[:,4]
    sw = sign * oi * 100.0 * 0.01
    curves[name] = np.array([np.sum(sw * gamma(S, K, iv, T)) * S**2 for S in grid])

def flip_of(names):
    gex = sum(curves[n] for n in names)
    cr = []
    for i in range(len(grid)-1):
        if gex[i] * gex[i+1] < 0:
            t = gex[i] / (gex[i] - gex[i+1])
            cr.append(grid[i] + t * (grid[i+1] - grid[i]))
    if not cr:
        return None
    return min(cr, key=lambda x: abs(x - F))

names = list(books)
results = []
for r in range(1, len(names)+1):
    for combo in itertools.combinations(names, r):
        c = flip_of(combo)
        if c:
            results.append((abs(c-3710), c, combo))
results.sort()
print(f"\nKul combinations: {len(results)}  RRT switch 3710, F {F}")
print("\nTOP 15 sab se qareeb:")
for farq, c, combo in results[:15]:
    print(f"  flip={c:.1f} farq={c-3710:+.1f}pts  {' + '.join(combo)}")
print("\nKhaas combinations:")
for combo in [('Monthly Jan',), ('Monthly Jan','Fri W3'),
              ('Monthly Jan','Wed W3','Thu W3','Fri W3'),
              ('Monthly Jan','Wed W3','Thu W3','Fri W3','Mon W3','Tue W4'),
              tuple(names)]:
    c = flip_of(combo)
    print(f"  flip={c:.1f} farq={c-3710:+.1f}pts  {' + '.join(combo)}")
