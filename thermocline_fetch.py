#!/usr/bin/env python3
"""Thermocline — raw data fetch.

Downloads raw DefiLlama + Hyperliquid data into radar_data/ and writes
radar_data/manifest.json with the outcome of every request.
Stdlib + curl only (avoids Python SSL certificate issues on macOS).

Usage: python3 thermocline_fetch.py [--top-chains N]
"""
import json
import os
import subprocess
import sys
import time
from urllib.parse import quote
from datetime import datetime, timezone

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "radar_data")
STABLES = "https://stablecoins.llama.fi"
LLAMA = "https://api.llama.fi"
HL = "https://api.hyperliquid.xyz/info"
FULL = "excludeTotalDataChart=false&excludeTotalDataChartBreakdown=false"
# "derivatives" (perp volume) is paid-only on DefiLlama since 2026 (HTTP 402):
# open-interest + fees (category "Derivatives") are the free proxies.
OVERVIEWS = {
    "dexs": "dataType=dailyVolume",
    "options": "dataType=dailyNotionalVolume",
    "fees": "",
    "open-interest": "",
}
# HIP-3 deployers are category "Interface": excluded from the aggregate breakdown,
# so they are fetched one by one. Key = short name used in the file name.
HIP3 = {"xyz": "trade[xyz]", "entropy": "entropy.io", "paragon": "paragon",
        "felix": "felix-perps", "ventuals": "ventuals", "hyena": "hyena"}

manifest = []


def curl(url, out_path, post_body=None, retries=3):
    cmd = ["curl", "-sS", "-L", "--max-time", "180", "-o", out_path, "-w", "%{http_code}"]
    if post_body is not None:
        cmd += ["-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(post_body)]
    cmd.append(url)
    err = ""
    for attempt in range(1, retries + 1):
        r = subprocess.run(cmd, capture_output=True, text=True)
        code = r.stdout.strip()
        if r.returncode == 0 and code == "200":
            try:
                with open(out_path) as f:
                    json.load(f)
                return True, code, ""
            except Exception as e:  # noqa: BLE001
                err = f"invalid JSON: {e}"
        else:
            err = f"curl rc={r.returncode} http={code} {r.stderr.strip()[:200]}"
        time.sleep(2 * attempt)
    return False, code, err


def fetch(name, url, post_body=None):
    path = os.path.join(OUT, name)
    ok, code, err = curl(url, path, post_body)
    size = os.path.getsize(path) if os.path.exists(path) else 0
    manifest.append({"file": name, "url": url, "body": post_body, "ok": ok,
                     "http": code, "bytes": size, "error": err})
    print(f"[{'OK ' if ok else 'ERR'}] {name:<45} {size:>12,}B {err}")
    return path if ok else None


def load(path):
    with open(path) as f:
        return json.load(f)


def main():
    top_n = 20
    if "--top-chains" in sys.argv:
        top_n = int(sys.argv[sys.argv.index("--top-chains") + 1])
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "stable_by_chain"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "dexs_by_chain"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "hl_dex"), exist_ok=True)

    # 1. Stablecoins
    p = fetch("stablecoinchains.json", f"{STABLES}/stablecoinchains")
    fetch("stablecoincharts_all.json", f"{STABLES}/stablecoincharts/all")
    chains = []
    if p:
        rows = load(p)
        rows.sort(key=lambda r: sum((r.get("totalCirculatingUSD") or {}).values()), reverse=True)
        chains = [r["name"] for r in rows[:top_n]]
        for c in chains:
            fetch(f"stable_by_chain/{c}.json", f"{STABLES}/stablecoincharts/{quote(c)}")

    # 2. Volume / fees overviews (with per-protocol breakdown)
    for o, extra in OVERVIEWS.items():
        fetch(f"overview_{o}.json", f"{LLAMA}/overview/{o}?{FULL}" + (f"&{extra}" if extra else ""))

    # 3. DEX volume per chain (memecoin rotation lives on Solana/Base/BSC)
    for c in chains:
        fetch(f"dexs_by_chain/{c}.json",
              f"{LLAMA}/overview/dexs/{quote(c)}?excludeTotalDataChart=false&excludeTotalDataChartBreakdown=true")

    # 3b. HIP-3 deployers (history of open interest and fees)
    os.makedirs(os.path.join(OUT, "hip3"), exist_ok=True)
    for short, slug in HIP3.items():
        for kind in ("open-interest", "fees"):
            tag = "oi" if kind == "open-interest" else "fees"
            fetch(f"hip3/{tag}_{short}.json", f"{LLAMA}/summary/{kind}/{quote(slug)}")

    # 4. Hyperliquid (live snapshot only)
    p = fetch("hl_perpDexs.json", HL, {"type": "perpDexs"})
    fetch("hl_dex/main.json", HL, {"type": "metaAndAssetCtxs"})
    if p:
        for d in load(p):
            if d and d.get("name"):
                fetch(f"hl_dex/{d['name']}.json", HL, {"type": "metaAndAssetCtxs", "dex": d["name"]})

    summary = {"fetched_at": datetime.now(timezone.utc).isoformat(),
               "ok": sum(m["ok"] for m in manifest), "errors": sum(not m["ok"] for m in manifest),
               "chains": chains, "requests": manifest}
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(f"\n{summary['ok']} OK, {summary['errors']} errors -> radar_data/manifest.json")
    return 0 if summary["errors"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
