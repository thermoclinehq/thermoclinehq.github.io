#!/usr/bin/env python3
"""Thermocline — backtest of the MVP metrics against the 3 historical rotations.

Rules are fixed in backtest_protocol.md (written before seeing results).
Input: radar_data/ (from thermocline_fetch.py). Output: printed report + radar_data/backtest_result.json
"""
import json
import os

import numpy as np
import pandas as pd

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "radar_data")

# ---- protocol parameters (do not tune after seeing results) ----
Z_WIN, Z_MIN, Z_THR, Z_RUN = 180, 60, 2.0, 3
LEAD_MIN, LEAD_MAX = 14, 120
EPISODE_GAP, HIT_HORIZON, HIT_RISE = 30, 120, 0.25
T0_FRACS = (0.50, 0.25)


def j(name):
    with open(os.path.join(D, name)) as f:
        return json.load(f)


def chart(rows):
    s = pd.Series({pd.to_datetime(int(t), unit="s").normalize(): float(v) for t, v in rows})
    return s.sort_index().asfreq("D")


def stable(name):
    rows = j(name)
    return chart([(r["date"], sum((r.get("totalCirculatingUSD") or {}).values())) for r in rows])


def breakdown_by_category(name):
    d = j(name)
    cat = {p["name"]: p.get("category") or "?" for p in d["protocols"]}
    rows = {pd.to_datetime(t, unit="s").normalize(): b for t, b in d["totalDataChartBreakdown"]}
    df = pd.DataFrame.from_dict(rows, orient="index").sort_index().asfreq("D").fillna(0.0)
    by_cat = df.T.groupby(df.columns.map(lambda n: cat.get(n, "?"))).sum().T
    return df, by_cat


def summary_series(prefix, keys):
    out = None
    for k in keys:
        p = os.path.join(D, "hip3", f"{prefix}_{k}.json")
        if not os.path.exists(p):
            continue
        s = chart(j(f"hip3/{prefix}_{k}.json").get("totalDataChart") or [])
        out = s if out is None else out.add(s, fill_value=0)
    return out


def share(num, den, win):
    """Share computed on rolling sums (flows) — robust to daily noise."""
    n = num.rolling(win, min_periods=max(1, win // 2)).sum()
    d = den.rolling(win, min_periods=max(1, win // 2)).sum()
    return (n / d.replace(0, np.nan)).dropna()


def stock_share(num, den, win=7):
    return (num / den).rolling(win, min_periods=3).mean().dropna()


def zscore_signal(metric):
    delta = metric - metric.shift(30)
    hist = delta.shift(1).rolling(Z_WIN, min_periods=Z_MIN)
    # Flat history (std 0, e.g. a share stuck at 0 before launch) gives ±inf: undefined, not a signal.
    z = ((delta - hist.mean()) / hist.std()).replace([np.inf, -np.inf], np.nan)
    above = (z >= Z_THR).astype(int)
    run = above.groupby((above != above.shift()).cumsum()).cumsum()
    return z, run[run == Z_RUN].index  # signal fires on the Z_RUN-th consecutive day


def episodes(dates):
    eps = []
    for d in dates:
        if not eps or (d - eps[-1][-1]).days > EPISODE_GAP:
            eps.append([d])
        else:
            eps[-1].append(d)
    return [e[0] for e in eps]


def t0(y, start, end, frac):
    w = y[start:end]
    peak_d = w.idxmax()
    base = y[peak_d - pd.Timedelta(days=180):peak_d].min()
    lvl = base + frac * (w.max() - base)
    hit = y[peak_d - pd.Timedelta(days=180):peak_d]
    return hit[hit >= lvl].index[0], peak_d, base, w.max()


def precision(y, starts):
    hits = 0
    for s in starts:
        if s not in y.index:
            continue
        fut = y[s:s + pd.Timedelta(days=HIT_HORIZON)]
        hits += bool(fut.max() / y[s] - 1 >= HIT_RISE)
    n = sum(s in y.index for s in starts)
    return hits, n


def build_rotations():
    # ---- raw series ----
    st_all = stable("stablecoincharts_all.json")
    st_sol = stable("stable_by_chain/Solana.json")
    st_hl = stable("stable_by_chain/Hyperliquid L1.json")
    dex_tot = chart(j("overview_dexs.json")["totalDataChart"])
    dex_sol = chart(j("dexs_by_chain/Solana.json")["totalDataChart"])
    _, dex_cat = breakdown_by_category("overview_dexs.json")
    fees_raw, fees_cat = breakdown_by_category("overview_fees.json")
    oi_raw, _ = breakdown_by_category("overview_open-interest.json")
    hip_keys = ["xyz", "entropy", "paragon", "felix", "ventuals", "hyena"]
    hip_fees, hip_oi = summary_series("fees", hip_keys), summary_series("oi", hip_keys)
    hl_fees = fees_raw["Hyperliquid Perps"]
    hl_oi = oi_raw["Hyperliquid Perps"]
    oi_tot = oi_raw.sum(axis=1)

    meme = dex_cat.get("Launchpad", 0) + dex_cat.get("Trading App", 0)
    idx_hl = hl_fees.index.union(hip_fees.index)
    hl_f, hip_f = hl_fees.reindex(idx_hl).fillna(0), hip_fees.reindex(idx_hl).fillna(0)
    idx_oi = hl_oi.index.union(hip_oi.index)
    hl_o, hip_o = hl_oi.reindex(idx_oi), hip_oi.reindex(idx_oi).fillna(0)
    hl_o = hl_o.where(hl_o > 0)

    rotations = [
        dict(id="R1", name="Memecoin 2024-25", y=share(dex_sol, dex_tot, 30),
             win=("2024-01-01", "2025-03-31"), metrics={
                 "M1 stable share Solana": stock_share(st_sol, st_all),
                 "M2 Launchpad+TradingApp share of DEX vol": share(meme, dex_tot, 7)}),
        dict(id="R2", name="Perp DEX 2025", y=share(fees_cat["Derivatives"], fees_cat.sum(axis=1), 30),
             win=("2025-01-01", "2025-12-31"), metrics={
                 "M1 stable share Hyperliquid L1": stock_share(st_hl, st_all),
                 "M2 Derivatives share of fees": share(fees_cat["Derivatives"], fees_cat.sum(axis=1), 7),
                 "M4 Hyperliquid share of on-chain OI": stock_share(hl_oi, oi_tot)}),
        dict(id="R3", name="Stocks/commodities on HL 2026", y=share(hip_f, hip_f + hl_f, 30),
             win=("2025-11-01", "2026-11-30"), metrics={
                 "M1 stable share Hyperliquid L1": stock_share(st_hl, st_all),
                 "M4a HIP-3 share of HL fees": share(hip_f, hip_f + hl_f, 7),
                 "M4b HIP-3 share of HL OI": stock_share(hip_o, hip_o + hl_o)}),
    ]
    return rotations


def main():
    rotations = build_rotations()
    result ={"params": dict(Z_WIN=Z_WIN, Z_THR=Z_THR, Z_RUN=Z_RUN, LEAD=[LEAD_MIN, LEAD_MAX]), "rotations": []}
    passed = {f: 0 for f in T0_FRACS}
    for r in rotations:
        y = r["y"]
        print(f"\n=== {r['id']} {r['name']}  (Y data {y.index[0].date()} → {y.index[-1].date()})")
        rr = {"id": r["id"], "name": r["name"], "t0": {}, "metrics": {}}
        t0s = {}
        for f in T0_FRACS:
            t, pk, b, p = t0(y, *r["win"], f)
            t0s[f] = t
            rr["t0"][str(f)] = str(t.date())
            print(f"  T0@{int(f*100)}% = {t.date()}   (base {b:.3f} → peak {p:.3f} on {pk.date()})")
        anticip = {f: False for f in T0_FRACS}
        for mname, m in r["metrics"].items():
            z, sig = zscore_signal(m)
            eps = episodes(list(sig))
            hits, n = precision(y, eps)
            row = {"data_from": str(m.index[0].date()), "first_z_day": str(z.dropna().index[0].date()) if z.notna().any() else None,
                   "episodes": [str(e.date()) for e in eps], "precision": f"{hits}/{n}", "lead_days": {}}
            for f, t in t0s.items():
                inwin = [s for s in sig if LEAD_MIN <= (t - s).days <= LEAD_MAX]
                lead = (t - inwin[0]).days if inwin else None
                row["lead_days"][str(f)] = lead
                anticip[f] |= lead is not None
            rr["metrics"][mname] = row
            print(f"  {mname:<42} data≥{row['data_from']}  z from {row['first_z_day']}  "
                  f"lead@50%={row['lead_days']['0.5']}  lead@25%={row['lead_days']['0.25']}  "
                  f"episodes={len(eps)} precision={hits}/{n}")
            print(f"      episodes: {', '.join(row['episodes']) or '-'}")
        for f in T0_FRACS:
            passed[f] += anticip[f]
        rr["anticipated"] = {str(f): anticip[f] for f in T0_FRACS}
        print(f"  → anticipated @50%: {anticip[0.5]}   @25%: {anticip[0.25]}")
        result["rotations"].append(rr)

    result["score"] = {str(f): f"{passed[f]}/3" for f in T0_FRACS}
    print(f"\nSCORE  @50%: {passed[0.5]}/3   @25%: {passed[0.25]}/3   (stop threshold: 2/3)")
    with open(os.path.join(D, "backtest_result.json"), "w") as fh:
        json.dump(result, fh, indent=1)


if __name__ == "__main__":
    main()
