"""
build_positioning.py — Futures Positioning builder, CALIBRATED v3 (exact).

EXACT FORMULA (solved 11 Dec 2026 against RRT's shipped 104-week rank series,
admin_ajax.txt, asOf 01 Dec 2026, 32 markets; see CALIBRATION_V2.md):
  rank_t = 100 x (# history weeks with net <= net_t) / (# history weeks)
  i.e. a WEAK STATIC percentile of RAW NET (Managed Money / Leveraged Funds
  long - short, futures-only) against the FULL history available at
  publication — the same final reference set for every chart week (not an
  expanding window). Unrounded fit: full-series MAE 0.026 pts, 3328/3328
  within +/-1.5; latest-rank MAE 0.022. Residual is RRT's 1-decimal rounding
  (Dow series MAE 0.06 is the worst market).
  The same static weak percentile reproduces the OI % series (chart MAE
  0.002, 3322/3328 exact as integers), flat level (% of reference weeks
  with net < 0) and average level (weak percentile of mean net).

VENDOR SERIES MAPPING (verified by exact crowd / longs-shorts / OI matches):
  Nasdaq  = E-mini (209742) before 2010-06-15, then NASDAQ-100 Consolidated
            (20974+) as-is; no rescaling at the splice or at CFTC's
            2023-05-02 consolidated scale change.
  Dow     = DJIA Consolidated (12460+) only, from 2010-06-15.
  Russell = CME E-mini (239742) post-relisting segment only, from 2017-08-15.
  Ether   = main Ether Cash Settled (146021) futures-only, from 2021-04-06.
  S&P 500 = E-mini (13874A), not consolidated.
  All other markets: single CFTC code as listed in MARKETS_CONFIG.

12-WEEK STATS (near-exact, MAE 0.05 / 0.19): over historical weeks in the
same zone as today, avgChange12w = mean((net_{t+12} - net_t) / OI_t) x 100,
positionsHigher12w = % of those weeks with net_{t+12} > net_t. Small
residual remains (worst avg error 0.25), so these are still approximate.

HISTORY: Disaggregated + TFF start 13 Jun 2006. Per-year files only exist
2010+; 2006-2009 comes from the combined hist files
fut_disagg_txt_hist_2006_2016.zip / fin_fut_txt_2006_2016.zip.
Note: historical chart ranks shift slightly each week as the reference set
grows — that is RRT's own behaviour under a static full-history percentile.

Cache: cftc_cache_v2/ beside this script (shared with calibration runs).
Output: positioning_data.json beside this script.
Usage: python3 build_positioning.py [--as-of YYYY-MM-DD] [--refresh]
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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE_DIR, "cftc_cache_v2")
OUTPUT_JSON = os.path.join(BASE_DIR, "positioning_data.json")
CHART_WEEKS = 104      # Show last 2 years (104 weeks) on chart
FORWARD_WEEKS = 12     # 12-week historical forward lookahead
HIST_START_YEAR = 2006  # CFTC Disaggregated/TFF history starts 13 Jun 2006
# Exact formula: weak static full-history percentile of raw net (see header).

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
                    {"id": "nasdaq", "name": "Nasdaq 100", "sub": "Leveraged Funds · Financials",
                     "series": [("209742", None, "2010-06-15"), ("20974+", "2010-06-15", None)]},
                    {"id": "dow", "name": "Dow Jones (US30)", "sub": "Leveraged Funds · Financials",
                     "series": [("12460+", "2010-06-15", None)]},
                    {"id": "russell", "name": "Russell 2000", "sub": "Leveraged Funds · Financials",
                     "series": [("239742", "2017-08-15", None)]},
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


def select_market_series(src_df, meta):
    """Vendor series mapping: single code, or spliced (code, from, to) segments.

    Segment bounds are [from, to) on the report date; None means unbounded.
    Values are taken as-is — no rescaling at any splice.
    """
    if "series" not in meta:
        return src_df[src_df["code"] == meta["code"].zfill(6)]
    parts = []
    for code, start, end in meta["series"]:
        seg = src_df[src_df["code"] == code.zfill(6)]
        if start:
            seg = seg[seg["date"] >= start]
        if end:
            seg = seg[seg["date"] < end]
        parts.append(seg)
    return (pd.concat(parts, ignore_index=True)
              .sort_values("date")
              .drop_duplicates(subset=["date"], keep="last"))


def static_weak_percentile(vals):
    """rank_t = 100 * (# history weeks with value <= value_t) / # history weeks.

    Static: every week is scored against the same final reference set (the
    full history in `vals`), exactly as RRT publishes it. Returns unrounded
    percentiles; callers round only for display.
    """
    vals = np.asarray(vals, dtype=float)
    ordered = np.sort(vals)
    return np.searchsorted(ordered, vals, side="right") / len(vals) * 100.0


def weak_percentile_of(reference, x):
    """Weak percentile of a single value x within the reference set."""
    return float(np.mean(np.asarray(reference, dtype=float) <= x) * 100.0)


def compute_market_metrics(df_m, meta, as_of_date=None):
    df_m = df_m.sort_values("date").reset_index(drop=True)
    if as_of_date:
        df_m = df_m[df_m["date"] <= as_of_date].reset_index(drop=True)
    if len(df_m) < 30:
        return None

    df_m["net"] = df_m["long"] - df_m["short"]
    df_m["crowd"] = np.where(df_m["oi"] > 0, (df_m["net"] / df_m["oi"]) * 100.0, 0.0)

    # Exact formula: weak static percentile vs full history (see header).
    ranks_raw = static_weak_percentile(df_m["net"].values)
    oi_raw = static_weak_percentile(df_m["oi"].values)
    ranks = np.round(ranks_raw, 1)

    df_m["rank"] = ranks
    df_m["rank_raw"] = ranks_raw
    df_m["oi_pct"] = oi_raw
    df_m["zone"] = [get_zone(r)[0] for r in ranks_raw]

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
    # OI level is a pure percentile band (verified 32/32 vs RRT):
    # low <25, normal 25-50, building 50-75, high >=75.
    oi_level = ("high" if oi_now >= 75 else "building" if oi_now >= 50
                else "low" if oi_now < 25 else "normal")
    # OI direction follows the sign of the change, same as RRT:
    # any positive change is "up", any negative is "down", exactly 0 is "flat".
    oi_dir = "up" if oi_4w_pct > 0 else ("down" if oi_4w_pct < 0 else "flat")

    zone_key, zone_label = get_zone(latest["rank_raw"])
    avg_rank = round(weak_percentile_of(df_m["net"].values, df_m["net"].mean()), 1)
    pill_left = round(float(np.clip(latest["rank"], 12, 88)), 1)

    # Longs vs Shorts share + relative % change in raw contract counts
    tot_now = latest["long"] + latest["short"]
    l_share = (latest["long"] / tot_now * 100.0) if tot_now > 0 else 50.0
    s_share = (latest["short"] / tot_now * 100.0) if tot_now > 0 else 50.0
    l_chg = ((latest["long"] - prev["long"]) / prev["long"] * 100.0) if prev["long"] > 0 else 0.0
    s_chg = ((latest["short"] - prev["short"]) / prev["short"] * 100.0) if prev["short"] > 0 else 0.0

    # 12-week stats (near-exact): same-zone historical weeks, forward 12w.
    # avgChange12w = mean((net_{t+12} - net_t) / OI_t) * 100;
    # positionsHigher12w = % of those weeks with net_{t+12} > net_t.
    net_vals = df_m["net"].values.astype(float)
    oi_vals = df_m["oi"].values.astype(float)
    sample_idx = np.where(
        (df_m["zone"].values == zone_key)
        & (np.arange(len(df_m)) <= len(df_m) - FORWARD_WEEKS - 1)
    )[0]
    if len(sample_idx) >= 3:
        avg_12w = float(np.mean(
            (net_vals[sample_idx + FORWARD_WEEKS] - net_vals[sample_idx])
            / oi_vals[sample_idx] * 100.0))
        hit_12w = float(np.mean(
            net_vals[sample_idx + FORWARD_WEEKS] > net_vals[sample_idx]) * 100.0)
        avg_12w_str = f"{avg_12w:+.2f}%"
        hit_12w_str = f"{hit_12w:.1f}%"
    else:
        avg_12w_str = "—"
        hit_12w_str = "—"

    chart_slice = df_m.tail(CHART_WEEKS)
    flat_now = round(float(np.mean(df_m["net"].values < 0) * 100.0), 1)
    crowded_lvl = round(weak_percentile_of(
        df_m["net"].values, np.quantile(df_m["net"].values, 0.90, method="inverted_cdf")), 1)
    capitulation_lvl = round(weak_percentile_of(
        df_m["net"].values, np.quantile(df_m["net"].values, 0.10, method="inverted_cdf")), 1)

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
                "crowded": crowded_lvl,
                "average": avg_rank,
                "capitulation": capitulation_lvl,
                "flat": flat_now,
            },
        },
    }



def main():
    parser = argparse.ArgumentParser(description="Build Futures Positioning JSON from official CFTC data (calibrated v3, exact)")
    parser.add_argument("--refresh", action="store_true", help="Force re-download current year CFTC file")
    parser.add_argument("--as-of", default=None, metavar="YYYY-MM-DD",
                        help="Only use COT weeks up to this date (default: latest available)")
    args = parser.parse_args()

    cur_year = datetime.utcnow().year
    start_year = HIST_START_YEAR  # 2006: full CFTC history (calibration winner)

    disagg_df = load_report_history("disagg", start_year, cur_year, force_refresh=args.refresh)
    tff_df = load_report_history("tff", start_year, cur_year, force_refresh=args.refresh)

    # Exact formula (11 Dec 2026): weak static full-history percentile. See header.

    tabs_out, order_out, latest_dates = [], [], []
    for tab_cfg in MARKETS_CONFIG:
        src_df = disagg_df if tab_cfg["report"] == "disagg" else tff_df
        groups_out = []
        for grp in tab_cfg["groups"]:
            mkts_out = []
            for m in grp["markets"]:
                sub_df = select_market_series(src_df, m)
                metrics = compute_market_metrics(sub_df, m, as_of_date=args.as_of)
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