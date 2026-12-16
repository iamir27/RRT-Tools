#!/usr/bin/env python3
"""
Gamma-flip / vol-switch builder from free CBOE delayed options JSON.

Formula (public consensus, see ../rrt-tools-research/OPEN_SOURCE_SIMILAR.md §1):
  GEX per contract ($ per 1% move) = sign * gamma * weight * 100 * S^2 * 0.01
  sign: calls +, puts -  (SqueezeMetrics naive dealer convention)
  weight: open interest (default) or volume (variant)

Flip variants computed:
  (a) profile: re-price whole book's BS gamma over hypothetical-spot grid
      (+/-8% of spot, 321 pts), each contract's IV frozen, r=q=0,
      T = max(days_to_expiry, 0.25)/365. Zero crossing nearest spot.
  (b) cumulative shortcut: per-strike net GEX at current spot (BS gamma),
      cumulative sum ascending strike, zero crossing (criticised shortcut,
      kept as candidate vendor implementation).
  Expiry sets: all / 0dte (expires today) / front (<=7d) / le30d (<=30d).
  Weighting: OI and volume.

Data: https://cdn-api.cboe.com/api/global/delayed_quotes/options/<SYM>.json
  (cdn.cboe.com 307-redirects here; following redirect matters, plain
   urllib on cdn.cboe.com got 403). Delayed ~15 min, OI is prior close.
  Adjusted roots (B1SPY etc.) excluded. SPX+SPXW, NDX+NDXP kept;
  SPXO excluded (small, non-standard root).

Basis conversion index/ETF flip -> futures scale:
  additive:     flip + (F - S)            [index underlyings]
  proportional: flip * F / S
  For ETF proxies (GLD) additive in ETF units is meaningless; proportional
  is the only sensible conversion (additive after scaling == proportional).

Usage: python3 gamma_flip.py [--fetch]   (default: use gamma_data/ cache)
"""
import csv, json, math, os, re, sys, urllib.request
from datetime import date, datetime
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "gamma_data")
# US session date (snapshot is taken before the US open, Mon-Fri)
TODAY = datetime.now(ZoneInfo("America/New_York")).date()

SYMBOLS = ["_SPX", "_NDX", "SPY", "QQQ", "GLD"]
KEEP_ROOTS = {
    "_SPX": {"SPX", "SPXW"},
    "_NDX": {"NDX", "NDXP"},
    "SPY": {"SPY"},
    "QQQ": {"QQQ"},
    "GLD": {"GLD"},
}

def load_rrt():
    """Latest RRT map per market from calibration.csv (HAR-derived).

    Returns (rrt_dict, map_date_str). Falls back to the 14 Dec 2026 map
    only if the CSV is missing/unreadable.
    """
    path = os.path.join(HERE, "calibration.csv")
    try:
        with open(path, newline="") as f:
            rows = [r for r in csv.DictReader(f)
                    if r.get("settlement") and r.get("vol_switch")]
        latest = max(r["date"] for r in rows)
        rrt = {}
        for r in rows:
            if r["date"] == latest:
                rrt[r["market"]] = {
                    "settlement": float(r["settlement"]),
                    "vol_switch": float(r["vol_switch"]),
                    "label": (r.get("label") or "").replace(" day", ""),
                }
        if len(rrt) == 3:
            return rrt, latest
    except Exception:
        pass
    return {
        "sp500":  {"settlement": 7068.8, "vol_switch": 7266.0, "label": "Volatile"},
        "nasdaq": {"settlement": 26322.0, "vol_switch": 26627.0, "label": "Volatile"},
        "gold":   {"settlement": 3743.7, "vol_switch": 3710.0, "label": "Steady"},
    }, "2026-12-14 (fallback)"


RRT, RRT_DATE = load_rrt()
# which CBOE underlying maps to which RRT market
MAP = {"_SPX": "sp500", "SPY": "sp500", "_NDX": "nasdaq", "QQQ": "nasdaq",
       "GLD": "gold"}

OCC = re.compile(r"^([A-Z0-9]+?)(\d{2})(\d{2})(\d{2})([CP])(\d{8})$")


def fetch(sym):
    url = f"https://cdn-api.cboe.com/api/global/delayed_quotes/options/{sym}.json"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
        "Referer": "https://www.cboe.com/"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    os.makedirs(DATA_DIR, exist_ok=True)
    # dated archive (never overwritten by later days) + latest copy
    dated = os.path.join(DATA_DIR, str(TODAY))
    os.makedirs(dated, exist_ok=True)
    for dest in (os.path.join(dated, f"cboe_{sym}.json"),
                 os.path.join(DATA_DIR, f"cboe_{sym}.json")):
        with open(dest, "wb") as f:
            f.write(data)
    return json.loads(data)


def load(sym, do_fetch=False):
    if do_fetch:
        return fetch(sym)
    with open(os.path.join(DATA_DIR, f"cboe_{sym}.json")) as f:
        return json.load(f)


def parse(sym, payload):
    """Return spot, timestamp, arrays: strike, sign, iv, oi, vol, dte_days."""
    d = payload["data"]
    spot = float(d["current_price"])
    rows = []
    for o in d["options"]:
        m = OCC.match(o["option"])
        if not m:
            continue
        root, yy, mm, dd, cp, strike_raw = m.groups()
        if root not in KEEP_ROOTS[sym]:
            continue
        iv = float(o.get("iv") or 0)
        oi = float(o.get("open_interest") or 0)
        vol = float(o.get("volume") or 0)
        if iv <= 0 or (oi <= 0 and vol <= 0):
            continue
        expiry = date(2000 + int(yy), int(mm), int(dd))
        dte = (expiry - TODAY).days
        if dte < 0:
            continue
        rows.append((int(strike_raw) / 1000.0, 1.0 if cp == "C" else -1.0,
                     iv, oi, vol, dte))
    a = np.array(rows, dtype=float)
    return spot, payload.get("timestamp"), a


def bs_gamma(S, K, iv, T):
    """Black-Scholes gamma, r=q=0. S scalar/array, others arrays."""
    sig_sqrtT = iv * np.sqrt(T)
    d1 = (np.log(S / K) + 0.5 * iv**2 * T) / sig_sqrtT
    phi = np.exp(-0.5 * d1**2) / math.sqrt(2 * math.pi)
    return phi / (S * sig_sqrtT)


def zero_crossing_nearest(xs, ys, spot):
    """All sign-change crossings (linear interp); return nearest to spot."""
    crossings = []
    for i in range(len(xs) - 1):
        if ys[i] == 0:
            crossings.append(xs[i])
        elif ys[i] * ys[i + 1] < 0:
            t = ys[i] / (ys[i] - ys[i + 1])
            crossings.append(xs[i] + t * (xs[i + 1] - xs[i]))
    if not crossings:
        return None, crossings
    return min(crossings, key=lambda c: abs(c - spot)), crossings


def flip_profile(spot, a, weight_col):
    K, sign, iv, w = a[:, 0], a[:, 1], a[:, 2], a[:, weight_col]
    T = np.maximum(a[:, 5], 0.25) / 365.0
    grid = spot * np.linspace(0.92, 1.08, 321)
    gex = np.empty_like(grid)
    sw = sign * w * 100.0 * 0.01
    for i, S in enumerate(grid):
        gex[i] = np.sum(sw * bs_gamma(S, K, iv, T)) * S**2
    flip, crossings = zero_crossing_nearest(grid, gex, spot)
    gex_spot = float(np.sum(sw * bs_gamma(spot, K, iv, T)) * spot**2)
    return flip, crossings, gex_spot


def flip_cumulative(spot, a, weight_col):
    K, sign, iv, w = a[:, 0], a[:, 1], a[:, 2], a[:, weight_col]
    T = np.maximum(a[:, 5], 0.25) / 365.0
    g = bs_gamma(spot, K, iv, T)
    per = sign * g * w * 100.0 * spot**2 * 0.01
    strikes = np.unique(K)
    net = np.array([per[K == k].sum() for k in strikes])
    cum = np.cumsum(net)
    flip, crossings = zero_crossing_nearest(strikes, cum, spot)
    return flip, crossings, float(per.sum())


EXPIRY_SETS = {
    "all":   lambda dte: dte >= 0,
    "0dte":  lambda dte: dte == 0,
    "front7": lambda dte: dte <= 7,
    "le30d": lambda dte: dte <= 30,
}


def main():
    do_fetch = "--fetch" in sys.argv
    results = {}
    for sym in SYMBOLS:
        payload = load(sym, do_fetch)
        spot, ts, a = parse(sym, payload)
        mkt = MAP[sym]
        F = RRT[mkt]["settlement"]
        print(f"\n=== {sym} -> RRT {mkt} | spot {spot:.2f} | ts {ts} | "
              f"contracts kept {len(a)} | RRT settlement {F} "
              f"vol_switch {RRT[mkt]['vol_switch']} "
              f"({(RRT[mkt]['vol_switch']/F-1)*100:+.2f}% vs settlement, "
              f"{RRT[mkt]['label']}) ===")
        results[sym] = {"spot": spot, "timestamp": ts, "variants": {}}
        for set_name, pred in EXPIRY_SETS.items():
            sub = a[pred(a[:, 5])]
            if len(sub) == 0:
                continue
            for wname, wcol in (("oi", 3), ("vol", 4)):
                if sub[:, wcol].sum() <= 0:
                    continue
                for method, fn in (("profile", flip_profile),
                                   ("cumul", flip_cumulative)):
                    flip, crossings, gex_spot = fn(spot, sub, wcol)
                    key = f"{set_name}/{wname}/{method}"
                    if flip is None:
                        print(f"  {key:18s} n={len(sub):6d} no crossing "
                              f"in range; GEX@spot {gex_spot/1e9:+.2f}bn")
                        results[sym]["variants"][key] = None
                        continue
                    dist_pct = (flip / spot - 1) * 100
                    add = flip + (F - spot)
                    prop = flip * F / spot
                    regime = "Steady(+GEX)" if spot > flip else "Volatile(-GEX)"
                    print(f"  {key:18s} n={len(sub):6d} flip {flip:10.2f} "
                          f"({dist_pct:+.2f}% vs spot) fut-add {add:10.2f} "
                          f"fut-prop {prop:10.2f} regime {regime} "
                          f"GEX@spot {gex_spot/1e9:+.2f}bn "
                          f"crossings {len(crossings)}")
                    results[sym]["variants"][key] = {
                        "flip": flip, "dist_pct": dist_pct,
                        "fut_additive": add, "fut_proportional": prop,
                        "gex_spot_bn": gex_spot / 1e9, "n": int(len(sub)),
                        "n_crossings": len(crossings)}
    payload = {"date": str(TODAY), "rrt_date": RRT_DATE, "rrt": RRT,
               "results": results}
    for out in (os.path.join(HERE, f"gamma_flip_results_{TODAY}.json"),
                os.path.join(HERE, "gamma_flip_results.json")):
        with open(out, "w") as f:
            json.dump(payload, f, indent=1)
        print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
