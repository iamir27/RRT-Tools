"""
build_positioning_v2.py — Futures Positioning builder, CALIBRATED v2.

WINNING FORMULA (calibrated 10 Dec 2026 against RRT's own 104-week rank series,
~/workspace/user/files/admin_ajax.txt, asOf 01 Dec 2026, 32 markets):
  Empirical Percentile (mid-rank, kind='mean') of RAW NET (Managed Money /
  Leveraged Funds long - short, futures-only) over ALL available history,
  expanding window from each market's first CFTC week.
  Full-series fit: MAE 1.82 pts, 2222/3328 within +/-1.5; latest rank: MAE 0.72,
  29/32 within +/-1.5. (Percentile-kind weak/strict tie within 0.02 MAE.)
  Prior v1 best (10y window, 2016-2026): MAE 6.08 — the 6-point error was the
  truncated window: the 2006-2011 history (incl. financial-crisis extremes)
  anchors the percentile. 15y window already degrades to MAE 3.97.
  Min-Max, Net/OI, combined (futures+options), legacy Non-commercial and the
  shipped-104w fixed window were all tested and are all worse (see
  ~/workspace/rrt-tools/calibration_v2_results.json).
  Residual: concentrated in Nasdaq (MAE 10.2) and Ether (6.4) — no candidate
  formula fixes them; likely a vendor/data difference for those two markets,
  not a formula difference. Russell (4.6) has a 2009-2017 gap in the CFTC
  series (contract delisted/relisted); Dow 3.6. All other 28 markets <= 2.7.

HISTORY: Disaggregated + TFF start 13 Jun 2006. Per-year files only exist
2010+; 2006-2009 comes from the combined hist files
fut_disagg_txt_hist_2006_2016.zip / fin_fut_txt_2006_2016.zip.
Per-market actual coverage: most markets 2006-06-13..2026-12-01 (1069 weeks);
Russell 2000 only 605 weeks (gap 2008-2017); Bitcoin from 2018-04-10 (452w);
Ether from 2021-04-06 (296w). All 32 markets have all 104 weeks of the
2024-12-10..2026-12-01 RRT window.

Cache: ~/workspace/rrt-tools/cftc_cache_v2/ (shared with the calibration run).
Output: ~/workspace/rrt-tools/positioning_data_v2.json
Does NOT touch ~/workspace/rrt-tools/repo/ and pushes nothing to GitHub.
"""
import argparse
import io
import json
import os
import urllib.request
import zipfile
from datetime import datetime
import numpy as np
import pandas as pd

# ==========================================
# CONFIGURATION — calibrated winner, do not change without re-calibrating
# ==========================================
BASE_DIR = os.path.expanduser("~/workspace/rrt-tools")
CACHE_DIR = os.path.join(BASE_DIR, "cftc_cache_v2")
OUTPUT_JSON = os.path.join(BASE_DIR, "positioning_data_v2.json")
CHART_WEEKS = 104      # Show last 2 years (104 weeks) on chart
FORWARD_WEEKS = 12     # 12-week historical forward lookahead
HIST_START_YEAR = 2006  # CFTC Disaggregated/TFF history starts 13 Jun 2006
METHOD, BASIS, LOOKBACK = "pct", "net", None  # EmpPct | Raw Net | All-Time

# Exact 32 markets matching RRT order & IDs
MARKETS_CONFIG = [
    {
        "tab": "Managed Money",
        "report": "disagg",
        "groups": [
            {
                "label": "Metals",
                "markets": [
                    {"id": "gold", "name": "Gold", "sub": "Managed Money · Metals", "code": "088691"},
                    {"id": "silver", "name": "Silver", "sub": "Managed Money · Metals", "code": "084691"},
                    {"id": "copper", "name": "Copper", "sub": "Managed Money · Metals", "code": "085692"},
                    {"id": "platinum", "name": "Platinum", "sub": "Managed Money · Metals", "code": "076651"},
                    {"id": "palladium", "name": "Palladium", "sub": "Managed Money · Metals", "code": "075651"},
                ],
            },
            {
                "label": "Energy",
                "markets": [
                    {"id": "crude", "name": "Crude Oil (WTI)", "sub": "Managed Money · Energy", "code": "067651"},
                    {"id": "natgas", "name": "Natural Gas", "sub": "Managed Money · Energy", "code": "023651"},
                    {"id": "rbob", "name": "RBOB Gasoline", "sub": "Managed Money · Energy", "code": "111659"},
                    {"id": "heating", "name": "Heating Oil", "sub": "Managed Money · Energy", "code": "022651"},
                ],
            },
            {
                "label": "Agriculture",
                "markets": [
                    {"id": "corn", "name": "Corn", "sub": "Managed Money · Agriculture", "code": "002602"},
                    {"id": "wheat_cbot", "name": "Wheat (CBOT)", "sub": "Managed Money · Agriculture", "code": "001602"},
                    {"id": "wheat_kc", "name": "Wheat (KC)", "sub": "Managed Money · Agriculture", "code": "001612"},
                    {"id": "soybeans", "name": "Soybeans", "sub": "Managed Money · Agriculture", "code": "005602"},
                    {"id": "soy_oil", "name": "Soybean Oil", "sub": "Managed Money · Agriculture", "code": "007601"},
                    {"id": "soy_meal", "name": "Soybean Meal", "sub": "Managed Money · Agriculture", "code": "026603"},
                    {"id": "coffee", "name": "Coffee", "sub": "Managed Money · Agriculture", "code": "083731"},
                    {"id": "sugar", "name": "Sugar", "sub": "Managed Money · Agriculture", "code": "080732"},
                    {"id": "cotton", "name": "Cotton", "sub": "Managed Money · Agriculture", "code": "033661"},
                    {"id": "cocoa", "name": "Cocoa", "sub": "Managed Money · Agriculture", "code": "073732"},
                ],
            },
        ],
    },
    {
        "tab": "Leveraged Funds",
        "report": "tff",
        "groups": [
            {
                "label": "Financials",
                "markets": [
                    {"id": "sp500", "name": "S&P 500", "sub": "Leveraged Funds · Financials", "code": "13874A"},
                    {"id": "nasdaq", "name": "Nasdaq 100", "sub": "Leveraged Funds · Financials", "code": "209742"},
                    {"id": "dow", "name": "Dow Jones (US30)", "sub": "Leveraged Funds · Financials", "code": "124603"},
                    {"id": "russell", "name": "Russell 2000", "sub": "Leveraged Funds · Financials", "code": "239742"},
                ],
            },
            {
                "label": "FX",
                "markets": [
                    {"id": "eurusd", "name": "Euro (EUR/USD)", "sub": "Leveraged Funds · FX", "code": "099741"},
                    {"id": "jpyusd", "name": "Japanese Yen (JPY/USD)", "sub": "Leveraged Funds · FX", "code": "097741"},
                    {"id": "gbpusd", "name": "British Pound (GBP/USD)", "sub": "Leveraged Funds · FX", "code": "096742"},
                    {"id": "audusd", "name": "Australian Dollar (AUD/USD)", "sub": "Leveraged Funds · FX", "code": "232741"},
                    {"id": "cadusd", "name": "Canadian Dollar (CAD/USD)", "sub": "Leveraged Funds · FX", "code": "090741"},
                    {"id": "chfusd", "name": "Swiss Franc (CHF/USD)", "sub": "Leveraged Funds · FX", "code": "092741"},
                    {"id": "mxnusd", "name": "Mexican Peso (MXN/USD)", "sub": "Leveraged Funds · FX", "code": "095741"},
                ],
            },
            {
                "label": "Crypto",
                "markets": [
                    {"id": "bitcoin", "name": "Bitcoin", "sub": "Leveraged Funds · Crypto", "code": "133741"},
                    {"id": "ether", "name": "Ether", "sub": "Leveraged Funds · Crypto", "code": "146021"},
                ],
            },
        ],
    },
]


def find_col(df, candidates):
    cols_lower = {c.strip().lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in cols_lower:
            return cols_lower[cand.lower()]
    for cand in candidates:
        for k, orig in cols_lower.items():
            if cand.lower() in k:
                return orig
    raise KeyError(f"Could not find {candidates} in {list(df.columns)[:12]}")


def fetch_cftc_hist(report_type, force_refresh=False):
    """Combined 2006-2016 history file (per-year files only exist 2010+)."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_file = os.path.join(CACHE_DIR, f"{report_type}_hist_2006_2016.csv")
    if os.path.exists(cache_file) and os.path.getsize(cache_file) > 10000 and not force_refresh:
        return pd.read_csv(cache_file, low_memory=False)
    if report_type == "disagg":
        url = "https://www.cftc.gov/files/dea/history/fut_disagg_txt_hist_2006_2016.zip"
    else:
        url = "https://www.cftc.gov/files/dea/history/fin_fut_txt_2006_2016.zip"
    print(f"Downloading {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
            raw_text = zf.read(zf.namelist()[0]).decode("utf-8", errors="replace")
        df = pd.read_csv(io.StringIO(raw_text), low_memory=False)
        df.to_csv(cache_file, index=False)
        return df
    except Exception as e:
        print(f"Warning: hist ({report_type}) skipped: {e}")
        return pd.read_csv(cache_file, low_memory=False) if os.path.exists(cache_file) else pd.DataFrame()


def fetch_cftc_year(report_type, year, force_refresh=False):
    os.makedirs(CACHE_DIR, exist_ok=True)
    current_year = datetime.utcnow().year
    cache_file = os.path.join(CACHE_DIR, f"{report_type}_{year}.csv")

    if os.path.exists(cache_file) and not (force_refresh or year == current_year):
        return pd.read_csv(cache_file, low_memory=False)

    if report_type == "disagg":
        url = f"https://www.cftc.gov/files/dea/history/fut_disagg_txt_{year}.zip"
    else:
        url = f"https://www.cftc.gov/files/dea/history/fut_fin_txt_{year}.zip"

    print(f"Downloading {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            zbytes = resp.read()
        with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
            raw_text = zf.read(zf.namelist()[0]).decode("utf-8", errors="replace")
        df = pd.read_csv(io.StringIO(raw_text), low_memory=False)
        df.to_csv(cache_file, index=False)
        return df
    except Exception as e:
        print(f"Warning: {year} ({report_type}) skipped: {e}")
        return pd.read_csv(cache_file, low_memory=False) if os.path.exists(cache_file) else pd.DataFrame()


def load_report_history(report_type, start_year, end_year, force_refresh=False):
    frames = []
    # 2006-2009 only exists in the combined hist file; it also overlaps the
    # annual files 2010-2016 (dedup below keeps the annual rows).
    df_hist = fetch_cftc_hist(report_type, force_refresh=force_refresh)
    if not df_hist.empty:
        frames.append(df_hist)
    for y in range(max(start_year, 2010), end_year + 1):
        df = fetch_cftc_year(report_type, y, force_refresh=force_refresh)
        if not df.empty:
            frames.append(df)
    if not frames:
        raise RuntimeError(f"No CFTC data loaded for {report_type}")
    full = pd.concat(frames, ignore_index=True)

    date_col = find_col(full, ["Report_Date_as_YYYY-MM-DD", "Report_Date_as_MM_DD_YYYY"])
    code_col = find_col(full, ["CFTC_Contract_Market_Code"])
    oi_col = find_col(full, ["Open_Interest_All"])

    if report_type == "disagg":
        long_col = find_col(full, ["M_Money_Positions_Long_All"])
        short_col = find_col(full, ["M_Money_Positions_Short_All"])
    else:
        long_col = find_col(full, ["Lev_Money_Positions_Long_All"])
        short_col = find_col(full, ["Lev_Money_Positions_Short_All"])

    clean = pd.DataFrame({
        "date": pd.to_datetime(full[date_col]).dt.strftime("%Y-%m-%d"),
        "code": full[code_col].astype(str).str.strip().str.zfill(6),
        "oi": pd.to_numeric(full[oi_col], errors="coerce"),
        "long": pd.to_numeric(full[long_col], errors="coerce"),
        "short": pd.to_numeric(full[short_col], errors="coerce"),
    }).dropna()

    return clean.sort_values("date").drop_duplicates(subset=["code", "date"], keep="last")


def get_zone(rank_val):
    if rank_val < 10:
        return "capitulation", "Capitulation"
    elif rank_val < 25:
        return "underweight", "Underweight"
    elif rank_val < 75:
        return "neutral", "Neutral"
    elif rank_val < 90:
        return "overweight", "Overweight"
    else:
        return "crowded", "Crowded"


def score_series(vals, method="pct", lookback=None):
    """
    method='pct'    -> Empirical percentile rank (0..100)
    method='minmax' -> Min-Max range scaling (0..100)
    lookback=None   -> All available history up to index i
    """
    n = len(vals)
    ranks = np.zeros(n)
    flats = np.zeros(n)

    for i in range(n):
        start = 0 if lookback is None else max(0, i - lookback + 1)
        win = vals[start : i + 1]
        cur = vals[i]

        if method == "pct":
            # Mid-rank percentile (matches R/scipy percentileofscore kind='mean')
            less = np.sum(win < cur)
            equal = np.sum(win == cur)
            r = ((less + 0.5 * equal) / len(win)) * 100.0
            fl = (np.sum(win < 0.0) / len(win)) * 100.0
        else:
            w_min, w_max = float(np.min(win)), float(np.max(win))
            if w_max > w_min:
                r = ((cur - w_min) / (w_max - w_min)) * 100.0
                fl = ((0.0 - w_min) / (w_max - w_min)) * 100.0
            else:
                r, fl = 50.0, 50.0

        ranks[i] = round(float(np.clip(r, 0.0, 100.0)), 1)
        flats[i] = round(float(np.clip(fl, 0.0, 100.0)), 1)

    return ranks, flats


def compute_market_metrics(df_m, meta, method="pct", basis="net", lookback=None, as_of_date=None):
    df_m = df_m.sort_values("date").reset_index(drop=True)
    if as_of_date:
        df_m = df_m[df_m["date"] <= as_of_date].reset_index(drop=True)
    if len(df_m) < 30:
        return None

    df_m["net"] = df_m["long"] - df_m["short"]
    df_m["crowd"] = np.where(df_m["oi"] > 0, (df_m["net"] / df_m["oi"]) * 100.0, 0.0)

    target_vals = df_m["net"].values if basis == "net" else df_m["crowd"].values
    ranks, flats = score_series(target_vals, method=method, lookback=lookback)
    oi_pcts, _ = score_series(df_m["oi"].values, method=method, lookback=lookback)

    df_m["rank"] = ranks
    df_m["flat"] = flats
    df_m["oi_pct"] = oi_pcts
    df_m["zone"] = [get_zone(r)[0] for r in ranks]

    latest = df_m.iloc[-1]
    prev = df_m.iloc[-2]
    prev_4w = df_m.iloc[-5] if len(df_m) >= 5 else df_m.iloc[0]

    # Round-half-up to match RRT display
    now_rank = int(np.floor(latest["rank"] + 0.5))
    rank_diff = round(float(latest["rank"] - prev["rank"]), 1)
    # Direction is a tri-state: exactly 0.0 is neutral, never "up" or "down".
    rank_dir = "up" if rank_diff > 0 else ("down" if rank_diff < 0 else "flat")
    rank_chg_str = (
        f"{rank_diff:+.1f} pts this week · {latest['date']}"
        if rank_diff != 0
        else f"0.0 pts this week · {latest['date']}"
    )

    oi_now = int(np.floor(latest["oi_pct"] + 0.5))
    oi_4w_pct = ((latest["oi"] - prev_4w["oi"]) / prev_4w["oi"] * 100.0) if prev_4w["oi"] > 0 else 0.0
    oi_level = "high" if oi_now >= 75 else ("low" if oi_now <= 25 else ("building" if oi_4w_pct >= 3 else "normal"))
    # OI direction follows the sign of the change, same as RRT:
    # any positive change is "up", any negative is "down", exactly 0 is "flat".
    oi_dir = "up" if oi_4w_pct > 0 else ("down" if oi_4w_pct < 0 else "flat")

    zone_key, zone_label = get_zone(latest["rank"])
    avg_rank = round(float(df_m["rank"].mean()), 1)
    pill_left = round(float(np.clip(latest["rank"], 6, 94)), 1)

    # Longs vs Shorts share + relative % change in raw contract counts
    tot_now = latest["long"] + latest["short"]
    l_share = (latest["long"] / tot_now * 100.0) if tot_now > 0 else 50.0
    s_share = (latest["short"] / tot_now * 100.0) if tot_now > 0 else 50.0
    l_chg = ((latest["long"] - prev["long"]) / prev["long"] * 100.0) if prev["long"] > 0 else 0.0
    s_chg = ((latest["short"] - prev["short"]) / prev["short"] * 100.0) if prev["short"] > 0 else 0.0

    # 12-week forward conditional stats over full history
    df_hist = df_m.iloc[:-FORWARD_WEEKS].copy()
    df_hist["fwd_rank"] = df_m["rank"].shift(-FORWARD_WEEKS).iloc[:-FORWARD_WEEKS]
    df_hist["fwd_chg"] = df_hist["fwd_rank"] - df_hist["rank"]
    zone_samples = df_hist[df_hist["zone"] == zone_key]

    if len(zone_samples) >= 3:
        avg_12w = float(zone_samples["fwd_chg"].mean())
        hit_12w = float((zone_samples["fwd_chg"] > 0).mean() * 100.0)
        avg_12w_str = f"{avg_12w:+.2f}%"
        hit_12w_str = f"{hit_12w:.1f}%"
    else:
        avg_12w_str = "—"
        hit_12w_str = "—"

    chart_slice = df_m.tail(CHART_WEEKS)
    flat_now = round(float(chart_slice["flat"].iloc[-1]), 1)

    return {
        "id": meta["id"],
        "name": meta["name"],
        "sub": meta["sub"],
        "rank": {
            "text": f"{now_rank} / 100",
            "change": rank_chg_str,
            "up": rank_diff > 0,
            "dir": rank_dir,
        },
        "oi": {
            "pct": oi_now,
            "level": oi_level,
            "text": f"{oi_now}%",
            "change": f"{'▼' if oi_4w_pct < 0 else ('▲' if oi_4w_pct > 0 else '→')} {oi_4w_pct:+.1f}% 4w",
            "dir": oi_dir,
        },
        "range": {
            "zone": zone_key,
            "avg": avg_rank,
            "now": round(float(latest["rank"]), 1),
            "pill": f"Now: {zone_label} · {now_rank}",
            "pillLeft": pill_left,
        },
        "longsShorts": [
            {
                "name": "Longs",
                "share": f"{round(l_share):.0f}%",
                "change": f"{l_chg:+.1f}%",
                "dir": "up" if l_chg > 0.1 else ("down" if l_chg < -0.1 else "flat"),
            },
            {
                "name": "Shorts",
                "share": f"{round(s_share):.0f}%",
                "change": f"{s_chg:+.1f}%",
                "dir": "up" if s_chg > 0.1 else ("down" if s_chg < -0.1 else "flat"),
            },
        ],
        "avgChange12w": avg_12w_str,
        "positionsHigher12w": hit_12w_str,
        "crowdLevel": f"{latest['crowd']:.2f}%",
        "chart": {
            "dates": chart_slice["date"].tolist(),
            "net": chart_slice["rank"].tolist(),
            "oi": [int(np.floor(x + 0.5)) for x in chart_slice["oi_pct"].tolist()],
            "levels": {
                "crowded": 90,
                "average": avg_rank,
                "capitulation": 10,
                "flat": flat_now,
            },
        },
    }


def find_best_formula(disagg_df, tff_df, ref_path):
    with open(ref_path, "r", encoding="utf-8") as f:
        ref = json.load(f)

    ref_date = None
    ref_ranks = {}
    for t in ref.get("tabs", []):
        for g in t.get("groups", []):
            for m in g.get("markets", []):
                if m.get("chart", {}).get("dates"):
                    ref_date = m["chart"]["dates"][-1]
                ref_ranks[m["id"]] = float(m["range"]["now"])

    candidates = [
        ("pct", "net", None, "Empirical Percentile | Raw Net | All-Time (10y)"),
        ("pct", "net", 520, "Empirical Percentile | Raw Net | 10-Year (520w)"),
        ("pct", "net", 260, "Empirical Percentile | Raw Net | 5-Year (260w)"),
        ("pct", "net", 156, "Empirical Percentile | Raw Net | 3-Year (156w)"),
        ("pct", "crowd", None, "Empirical Percentile | Net/OI | All-Time (10y)"),
        ("pct", "crowd", 260, "Empirical Percentile | Net/OI | 5-Year (260w)"),
        ("minmax", "net", None, "Min-Max Range | Raw Net | All-Time (10y)"),
        ("minmax", "net", 260, "Min-Max Range | Raw Net | 5-Year (260w)"),
        ("minmax", "crowd", None, "Min-Max Range | Net/OI | All-Time (10y)"),
    ]

    print(f"\n=== Auto-Calibrating Against Reference ({ref_date}, {len(ref_ranks)} markets) ===")
    best = None
    for method, basis, lb, label in candidates:
        errs = []
        for tab_cfg in MARKETS_CONFIG:
            src_df = disagg_df if tab_cfg["report"] == "disagg" else tff_df
            for grp in tab_cfg["groups"]:
                for m in grp["markets"]:
                    if m["id"] not in ref_ranks:
                        continue
                    sub_df = src_df[src_df["code"] == m["code"].zfill(6)]
                    res = compute_market_metrics(sub_df, m, method=method, basis=basis, lookback=lb, as_of_date=ref_date)
                    if res:
                        errs.append(abs(res["range"]["now"] - ref_ranks[m["id"]]))
        mae = float(np.mean(errs)) if errs else 999.0
        exact = sum(1 for e in errs if e <= 1.5)
        print(f"MAE: {mae:5.2f} pts | Exact(±1.5): {exact:2d}/{len(errs)} | {label}")
        if best is None or mae < best[0]:
            best = (mae, method, basis, lb, label)

    print(f"\n>>> WINNING FORMULA: {best[4]} (MAE = {best[0]:.2f} pts)\n")
    return best[1], best[2], best[3], ref_date


def main():
    parser = argparse.ArgumentParser(description="Build Futures Positioning JSON from official CFTC data (calibrated v2)")
    parser.add_argument("--refresh", action="store_true", help="Force re-download current year CFTC file")
    args = parser.parse_args()

    cur_year = datetime.utcnow().year
    start_year = HIST_START_YEAR  # 2006: full CFTC history (calibration winner)

    disagg_df = load_report_history("disagg", start_year, cur_year, force_refresh=args.refresh)
    tff_df = load_report_history("tff", start_year, cur_year, force_refresh=args.refresh)

    # Calibrated winner (10 Dec 2026): EmpPct | Raw Net | All-Time. See header.
    method, basis, lookback = METHOD, BASIS, LOOKBACK

    tabs_out, order_out, latest_dates = [], [], []
    for tab_cfg in MARKETS_CONFIG:
        src_df = disagg_df if tab_cfg["report"] == "disagg" else tff_df
        groups_out = []
        for grp in tab_cfg["groups"]:
            mkts_out = []
            for m in grp["markets"]:
                sub_df = src_df[src_df["code"] == m["code"].zfill(6)]
                metrics = compute_market_metrics(sub_df, m, method=method, basis=basis, lookback=lookback)
                if metrics:
                    mkts_out.append(metrics)
                    order_out.append(m["id"])
                    if metrics["chart"]["dates"]:
                        latest_dates.append(metrics["chart"]["dates"][-1])
            groups_out.append({"label": grp["label"], "markets": mkts_out})
        tabs_out.append({"label": tab_cfg["tab"], "groups": groups_out})

    as_of_raw = max(latest_dates) if latest_dates else datetime.utcnow().strftime("%Y-%m-%d")
    as_of_fmt = datetime.strptime(as_of_raw, "%Y-%m-%d").strftime("%d %b %Y")

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"asOf": as_of_fmt, "order": order_out, "tabs": tabs_out}, f, indent=2)

    print(f"Saved {OUTPUT_JSON} ({len(order_out)}/32 markets, as of {as_of_fmt}).")


if __name__ == "__main__":
    main()