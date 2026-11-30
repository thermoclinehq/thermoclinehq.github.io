#!/usr/bin/env python3
"""Parity check: the Rust engine (thermo) must reproduce the backtest metrics of thermocline_backtest.py.

Compares, for each backtest metric, the full value series, the z-score series and the signal days.
Run from the project root: python3 tests/check_parity.py
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import thermocline_backtest as bt  # noqa: E402

# backtest metric name -> Rust metric id
MAP = {
    "M1 stable share Solana": "stable_share:Solana",
    "M2 Launchpad+TradingApp share of DEX vol": "dexcat_share:Launchpad+Trading App",
    "M1 stable share Hyperliquid L1": "stable_share:Hyperliquid L1",
    "M2 Derivatives share of fees": "feecat_share:Derivatives",
    "M4 Hyperliquid share of on-chain OI": "hl_oi_share",
    "M4a HIP-3 share of HL fees": "hip3_fee_share",
    "M4b HIP-3 share of HL OI": "hip3_oi_share",
}
VAL_TOL, Z_TOL = 1e-9, 1e-6


def rust_series(m, key):
    idx = pd.date_range(m["spark_start"], periods=len(m[key]), freq="D")
    return pd.Series([np.nan if x is None else x for x in m[key]], index=idx, dtype=float)


def main():
    binary = os.path.join(ROOT, "thermo-core", "target", "release", "thermo")
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "signals.json")
        subprocess.run([binary, "--data", os.path.join(ROOT, "radar_data"), "--out", out, "--spark-days", "100000"], check=True)
        rust = {m["id"]: m for m in json.load(open(out))["metrics"]}

    failures = 0
    seen = set()
    for rot in bt.build_rotations():
        for name, py in rot["metrics"].items():
            if name in seen:
                continue
            seen.add(name)
            r = rust[MAP[name]]
            py = py.asfreq("D")  # day-based, like the engine
            rv = rust_series(r, "spark")
            idx = py.index.intersection(rv.index)
            dv = np.nanmax(np.abs(py[idx] - rv[idx]) / np.maximum(np.abs(py[idx]), 1e-12))
            pz = bt.zscore_signal(py)[0]
            rz = rust_series(r, "spark_z")
            zi = pz.dropna().index.intersection(rz.dropna().index)
            dz = np.nanmax(np.abs(pz[zi] - rz[zi])) if len(zi) else 0.0
            py_sig = [str(d.date()) for d in bt.zscore_signal(py)[1]]
            ok = (len(idx) > 0 and dv <= VAL_TOL and dz <= Z_TOL and py_sig == r["signals"]
                  and pz.notna().sum() == rz.notna().sum())
            failures += not ok
            print(f"[{'OK ' if ok else 'ERR'}] {name:<42} days={len(idx):>5} max rel Δvalue={dv:.1e} "
                  f"max Δz={dz:.1e} z-days py/rust={pz.notna().sum()}/{rz.notna().sum()} signals py/rust={len(py_sig)}/{len(r['signals'])}")
            if py_sig != r["signals"]:
                print("      python:", py_sig, "\n      rust:  ", r["signals"])
    print("\nPARITY OK" if not failures else f"\nPARITY FAILED ({failures})")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
