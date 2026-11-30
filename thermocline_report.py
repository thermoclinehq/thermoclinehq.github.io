#!/usr/bin/env python3
"""Thermocline — weekly report (backend).

Pipeline:
  [--fetch] thermocline_fetch.py      raw data -> radar_data/
  thermo (Rust, thermo-core/)         metrics, z-scores, signals -> radar_data/signals.json
  this script                         signal log, Hyperliquid snapshot archive, report + chart + thread

Usage:
  python3 thermocline_report.py [--fetch]      draft: run the engine, update the signal log, write the report
  python3 thermocline_report.py --render DATE  re-render the report of DATE from reports/data/DATE-signals.json
                                               (used after the editor's take is added; no fetch, no log changes)
Outputs:
  reports/<date>-thermocline-report.md   the report (English)
  reports/<date>-radar.png               chart of the z-scores
  reports/<date>-thread.txt              X / Telegram / Farcaster version
  reports/data/<date>-signals.json       engine output the report was built from (lets it be re-rendered exactly)
  log/signal_log.csv                     public track record: every signal, timestamped when first reported
  log/hl_snapshots/<date>.json           Hyperliquid markets, to detect new listings week over week
  site/                                  Jekyll site (only reports with an editor's take)
  build/pr_body.md                       draft mode: description of the review pull request
Editor's take: write it in reports/notes/<date>.md (a report without it is never published).
"""
import csv
import datetime as dt
import glob
import json
import os
import shutil
import subprocess
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "radar_data")
ENGINE_DIR = os.path.join(ROOT, "thermo-core")
ENGINE = os.path.join(ENGINE_DIR, "target", "release", "thermo")
LOG = os.path.join(ROOT, "log")
SIGNAL_LOG = os.path.join(LOG, "signal_log.csv")
SNAPSHOTS = os.path.join(LOG, "hl_snapshots")
REPORTS = os.path.join(ROOT, "reports")
REPORT_DATA = os.path.join(REPORTS, "data")
SITE = os.path.join(ROOT, "site")   # Jekyll source, deployed by .github/workflows/publish.yml
SITE_URL = "https://thermoclinehq.github.io"
BUILD = os.path.join(ROOT, "build")

LOG_WINDOW_DAYS = 14   # signals newer than this (vs data end) enter the log; older ones are backtest territory
STALE_DAYS = 3
LOG_FIELDS = ["logged_on", "metric_id", "label", "direction", "signal_date", "value", "z", "data_end"]
POST_LIMIT = 280


# ---------- pipeline steps ----------

def fetch():
    subprocess.run([sys.executable, os.path.join(ROOT, "thermocline_fetch.py")], check=True)


def build_engine():
    """cargo build --release when the binary is missing or older than its sources."""
    srcs = glob.glob(os.path.join(ENGINE_DIR, "src", "*.rs")) + [os.path.join(ENGINE_DIR, "Cargo.toml")]
    if os.path.exists(ENGINE) and os.path.getmtime(ENGINE) >= max(map(os.path.getmtime, srcs)):
        return
    subprocess.run(["cargo", "build", "--release", "--quiet"], cwd=ENGINE_DIR, check=True)


def run_engine():
    out = os.path.join(DATA, "signals.json")
    subprocess.run([ENGINE, "--data", DATA, "--out", out], check=True)
    with open(out) as f:
        return json.load(f)


def read_log():
    if not os.path.exists(SIGNAL_LOG):
        return []
    with open(SIGNAL_LOG, newline="") as f:
        return list(csv.DictReader(f))


def update_signal_log(sig, today):
    """Append signals not logged yet. Key: (metric, direction, signal date). Returns the new rows."""
    os.makedirs(LOG, exist_ok=True)
    rows = read_log()
    seen = {(r["metric_id"], r["direction"], r["signal_date"]) for r in rows}
    end = dt.date.fromisoformat(sig["data_end"])
    new = []
    for m in sig["metrics"]:
        spark0 = dt.date.fromisoformat(m["spark_start"])
        live = {("up", m["last_signal"]) if m["status"] == "signal" else None,
                ("down", m["last_cooling"]) if m["status"] == "cooling" else None}
        for direction, dates in (("up", m["signals"]), ("down", m["cooling"])):
            for d in dates:
                recent = (end - dt.date.fromisoformat(d)).days <= LOG_WINDOW_DAYS
                if (m["id"], direction, d) in seen or not (recent or (direction, d) in live):
                    continue
                # value and z on the day the signal fired (the spark covers the last 120 days)
                i = (dt.date.fromisoformat(d) - spark0).days
                v = m["spark"][i] if 0 <= i < len(m["spark"]) else None
                z = m["spark_z"][i] if 0 <= i < len(m["spark_z"]) else None
                new.append({"logged_on": today, "metric_id": m["id"], "label": m["label"], "direction": direction,
                            "signal_date": d, "value": "" if v is None else f"{v:.6f}", "z": "" if z is None else f"{z:.2f}",
                            "data_end": sig["data_end"]})
    if new:
        exists = os.path.exists(SIGNAL_LOG)
        with open(SIGNAL_LOG, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            if not exists:
                w.writeheader()
            w.writerows(new)
    return new


def archive_snapshot(sig):
    """Save today's Hyperliquid markets and diff them against the previous snapshot."""
    os.makedirs(SNAPSHOTS, exist_ok=True)
    snap = {d["name"]: {"full_name": d["full_name"], "markets": sorted(d["market_names"]),
                        "oi_usd": d["oi_usd"], "vol24h": d["vol24h"]} for d in sig["hyperliquid"]["dexes"]}
    path = os.path.join(SNAPSHOTS, f"{sig['data_end']}.json")
    with open(path, "w") as f:
        json.dump(snap, f, indent=1)
    older = sorted(p for p in glob.glob(os.path.join(SNAPSHOTS, "*.json")) if os.path.basename(p) < os.path.basename(path))
    if not older:
        return None
    with open(older[-1]) as f:
        prev = json.load(f)
    diff = {"since": os.path.basename(older[-1])[:-5], "new_dexes": [], "new_markets": [], "removed_markets": []}
    for name, d in snap.items():
        if name not in prev:
            diff["new_dexes"].append(f"{d['full_name']} ({name})")
            continue
        old = set(prev[name]["markets"])
        diff["new_markets"] += [m for m in d["markets"] if m not in old]
        diff["removed_markets"] += [m for m in old if m not in set(d["markets"])]
    return diff


# ---------- formatting ----------

def usd(x, sign=False):
    if x is None:
        return "n/a"
    s = "+" if sign and x > 0 else ("-" if x < 0 else "")
    a = abs(x)
    for div, suf in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if a >= div:
            return f"{s}${a / div:.1f}{suf}"
    return f"{s}${a:.0f}"


def pct(x, digits=1):
    return "n/a" if x is None else f"{100 * x:.{digits}f}%"


def pp(x):
    return "n/a" if x is None else f"{100 * x:+.2f}pp"


def zs(x):
    return "n/a" if x is None else f"{x:+.1f}"


STATUS = {"signal": "▲ signal", "cooling": "▼ cooling", "watch_up": "↗ watch", "watch_down": "↘ watch", "quiet": "·"}


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


# ---------- chart ----------

def chart(sig, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ms = [m for m in sig["metrics"] if m["z"] is not None and (abs(m["z"]) >= 1.5 or m["status"] in ("signal", "cooling"))]
    ms = sorted(sorted(ms, key=lambda m: -abs(m["z"]))[:20], key=lambda m: m["z"])
    if not ms:
        return False
    fig, ax = plt.subplots(figsize=(9, 0.38 * len(ms) + 1.6), dpi=150)
    colors = [{"signal": "#d9480f", "cooling": "#1c7ed6"}.get(m["status"], "#adb5bd") for m in ms]
    ax.barh([m["label"].replace(" share of ", " / ") for m in ms], [m["z"] for m in ms], color=colors)
    for x in (-2, 2):
        ax.axvline(x, color="#495057", lw=0.8, ls="--")
    ax.axvline(0, color="#212529", lw=0.8)
    ax.set_xlabel("z-score of the 30-day change in share (vs previous 180 days)")
    ax.set_title(f"Thermocline radar — {sig['data_end']}", loc="left", fontsize=12, fontweight="bold")
    ax.tick_params(axis="y", labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.005, "Orange = signal, blue = cooling (|z| ≥ 2 for 3+ days), grey = watch · "
             "Data: DefiLlama, Hyperliquid API · not financial advice",
             fontsize=7, color="#6c757d")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path)
    plt.close(fig)
    return True


# ---------- report ----------

def render(sig, issue, notes, new_rows, log_rows, diff, chart_name):
    mets = {m["id"]: m for m in sig["metrics"]}
    st = sig["stablecoins"]
    tot = st["total"]
    L = [f"# Thermocline Report #{issue:03d} — {sig['data_end']}", "",
         "*What is accelerating in on-chain liquidity this week. Early detection, not prediction.*", ""]

    L += ["## Editor's take", "", notes.strip() if notes else "<!-- EDITOR: 3-5 sentences on what matters this week. -->", ""]

    active = sorted((m for m in sig["metrics"] if m["status"] != "quiet"), key=lambda m: -abs(m["z"] or 0))
    L += ["## Signals this week", "",
          "A **signal** fires when the 30-day change of a share sits 2+ standard deviations above its own last 180 days "
          # no "|" in prose: Jekyll's kramdown turns any line containing pipes into a table
          "for 3 days in a row (**cooling** = the same, downwards). *Watch* = z beyond ±1.5, not yet a signal. "
          "*Now* = 7-day share; the tables below use 30-day windows, so the two can point in different directions.", ""]
    L += [table(["Status", "Metric", "Now", "Δ 30d", "z", "Last fired"],
                [[STATUS[m["status"]], m["label"], pct(m["value"], 2), pp(m["delta30"]), zs(m["z"]),
                  (m["last_signal"] if m["status"] in ("signal", "watch_up") else m["last_cooling"]) or "–"] for m in active])
          if active else "No metric outside its normal range this week.", ""]
    if chart_name:
        L += [f"![Thermocline radar]({chart_name})", ""]

    # 1. Fuel
    L += ["## 1. Fuel — stablecoin flows", "",
          f"Total stablecoin supply: **{usd(tot['supply'])}** ({usd(tot['d7'], True)} in 7 days, {usd(tot['d30'], True)} in 30 days).", ""]
    chains = sorted(st["chains"], key=lambda c: -abs(c["d30"] or 0))[:10]
    L += [table(["Chain", "Supply", "Δ 7d", "Δ 30d", "Share", "Share z"],
                [[c["name"], usd(c["supply"]), usd(c["d7"], True), usd(c["d30"], True), pct(c["share"], 2),
                  zs(mets.get(f"stable_share:{c['name']}", {}).get("z"))] for c in chains]), "",
          "*Top 10 chains by size of the 30-day move. A chain can gain share while losing dollars when the total shrinks.*", ""]

    # 2. Momentum
    L += ["## 2. Momentum — where volume and fees are rotating", "", "**DEX volume by chain** (30 days)", ""]
    L += [table(["Chain", "Volume 30d", "Share", "vs prior 30d", "z"],
                [[r["name"], usd(r["last30"]), pct(r["share30"]), pp(r["share30"] - r["prev_share30"]),
                  zs(mets.get(f"dex_share:{r['name']}", {}).get("z"))] for r in sig["dex_chains"][:8]]), ""]
    L += ["**DEX volume by category**", ""]
    L += [table(["Category", "Volume 30d", "Share", "vs prior 30d"],
                [[r["name"], usd(r["last30"]), pct(r["share30"]), pp(r["share30"] - r["prev_share30"])]
                 for r in sig["dex_categories"] if r["share30"] >= 0.002][:8]), ""]
    meme = mets.get("dexcat_share:Launchpad+Trading App")
    if meme:
        L += [f"Memecoin rails (launchpads + trading apps): **{pct(meme['value'], 2)}** of DEX volume "
              f"({pp(meme['delta30'])} in 30 days, z {zs(meme['z'])}).", ""]
    L += ["**Fees by category** (30 days)", ""]
    L += [table(["Category", "Fees 30d", "Share", "vs prior 30d", "z"],
                [[r["name"], usd(r["last30"]), pct(r["share30"]), pp(r["share30"] - r["prev_share30"]),
                  zs(mets.get(f"feecat_share:{r['name']}", {}).get("z"))] for r in sig["fee_categories"][:10]]), ""]

    # 3. Hyperliquid
    oi = sig["open_interest"]
    L += ["## 3. Inside Hyperliquid — crypto vs stocks and commodities (HIP-3)", ""]
    for mid in ("hip3_oi_share", "hip3_fee_share", "hl_oi_share"):
        m = mets.get(mid)
        if m:
            L.append(f"- {m['label']}: **{pct(m['value'])}** ({pp(m['delta30'])} in 30 days, z {zs(m['z'])})")
    hip_total = sum(v for k, v in oi.items() if k.startswith("hip3:"))
    L += ["", f"Open interest (DefiLlama): Hyperliquid crypto perps {usd(oi.get('hyperliquid_perps'))}, "
              f"HIP-3 markets {usd(hip_total)}; all on-chain perp venues excluding HIP-3 {usd(oi.get('onchain_total'))}.", "",
          "**Live snapshot of Hyperliquid perp dexes** (Hyperliquid API; open interest = contracts × mark price, "
          "so it differs from DefiLlama's figures)", ""]
    dexes = [d for d in sig["hyperliquid"]["dexes"] if d["markets"] > 0]
    L += [table(["Dex", "Markets", "Open interest", "24h volume", "Most traded"],
                [[f"{d['full_name']} (`{d['name']}`)", d["markets"], usd(d["oi_usd"]), usd(d["vol24h"]),
                  ", ".join(t["name"].split(":")[-1] for t in d["top"][:3])] for d in dexes]), ""]
    if diff is None:
        L += ["*New listings: baseline snapshot recorded this week; changes will be tracked from the next issue.*", ""]
    else:
        L += [f"**New since {diff['since']}:** "
              + ("; ".join(filter(None, [
                  ("dexes: " + ", ".join(diff["new_dexes"])) if diff["new_dexes"] else "",
                  ("markets: " + ", ".join(diff["new_markets"][:30])) if diff["new_markets"] else "",
                  ("delisted: " + ", ".join(diff["removed_markets"][:30])) if diff["removed_markets"] else ""])) or "nothing."), ""]
    crowd = sig["hyperliquid"]["crowded"]
    if crowd:
        L += ["**Most crowded positioning** (largest funding, markets with ≥ $5M open interest)", ""]
        L += [table(["Market", "Funding (annualised)", "Who pays", "Open interest"],
                    [[c["name"], pct(c["funding_apr"], 0), "longs" if c["funding_apr"] > 0 else "shorts", usd(c["oi_usd"])]
                     for c in crowd[:6]]), ""]

    # Signal log
    L += ["## Signal log (public track record)", "",
          "Every signal is logged the first time it is reported. In 12 weeks we will check which ones led to a real rotation.", ""]
    L += [table(["Logged", "Metric", "Direction", "Fired on", "z"],
                [[r["logged_on"], r["label"], "▲ up" if r["direction"] == "up" else "▼ down", r["signal_date"], r["z"]]
                 for r in sorted(log_rows, key=lambda r: (r["logged_on"], r["signal_date"]), reverse=True)])
          if log_rows else "No signals logged yet.", ""]
    if new_rows:
        L += [f"*{len(new_rows)} new this week.*", ""]

    L += ["## Method", "",
          "- Shares of stablecoin supply, DEX volume, fees and open interest by chain and category, computed daily.",
          "- Signal: z-score of the 30-day change in share vs the previous 180 days ≥ 2 for 3 consecutive days.",
          "- Backtested on three past rotations (memecoins 2024-25, perp DEXs 2025, stocks/commodities on Hyperliquid 2026): "
          "the signals caught 2 of 3, typically when the move was 25-50% done — **early detection, not prediction**.",
          "- Data: DefiLlama, Hyperliquid API. Not financial advice.", ""]
    return "\n".join(L)


def thread(sig, issue):
    mets = {m["id"]: m for m in sig["metrics"]}
    up = sum(m["status"] == "signal" for m in sig["metrics"])
    cool = sum(m["status"] == "cooling" for m in sig["metrics"])
    watch = sum(m["status"].startswith("watch") for m in sig["metrics"])
    tot = sig["stablecoins"]["total"]
    ch = sig["stablecoins"]["chains"]
    inflow = max(ch, key=lambda c: c["d30"] or 0)
    outflow = min(ch, key=lambda c: c["d30"] or 0)
    dx = sorted(sig["dex_chains"][:10], key=lambda r: r["share30"] - r["prev_share30"])
    cats = sorted((r for r in sig["dex_categories"] if r["share30"] >= 0.005), key=lambda r: r["share30"] - r["prev_share30"])
    hip = mets.get("hip3_oi_share")
    posts = [
        f"Thermocline Report #{issue:03d} ({sig['data_end']}): what is accelerating in on-chain liquidity.\n\n"
        f"Stablecoin supply: {usd(tot['supply'])}, {usd(tot['d30'], True)} in 30 days.\n"
        f"{up} metrics accelerating, {cool} cooling, {watch} more on watch. 🧵",
        f"1/ Fuel. Biggest 30-day stablecoin inflow: {inflow['name']} ({usd(inflow['d30'], True)}). "
        f"Biggest outflow: {outflow['name']} ({usd(outflow['d30'], True)}).",
        f"2/ Momentum. DEX volume share, 30 days vs the 30 before: {dx[-1]['name']} {pp(dx[-1]['share30'] - dx[-1]['prev_share30'])}, "
        f"{dx[0]['name']} {pp(dx[0]['share30'] - dx[0]['prev_share30'])}. "
        f"Fastest-growing category: {cats[-1]['name']} ({pct(cats[-1]['share30'])} of DEX volume, "
        f"{pp(cats[-1]['share30'] - cats[-1]['prev_share30'])}).",
    ]
    if hip:
        posts.append(f"3/ Inside Hyperliquid. Stock and commodity perps (HIP-3) are now {pct(hip['value'])} of Hyperliquid open interest, "
                     f"{pp(hip['delta30'])} in 30 days (z {zs(hip['z'])}).")
    posts.append("Early detection, not prediction: every signal is logged with its date and checked later.\n"
                 f"Full report: {SITE_URL}/reports/{sig['data_end']}-thermocline-report.html\n"
                 "Data: DefiLlama, Hyperliquid API. Not financial advice.")
    return posts


SITE_CONFIG = f"""title: Thermocline
description: What is accelerating in on-chain liquidity. Early detection, not prediction.
url: {SITE_URL}
theme: minima
header_pages:
  - signals.md
"""


def build_site(log_rows):
    """Rebuild the Jekyll site in site/. Reports still carrying the editor placeholder are not published."""
    os.makedirs(os.path.join(SITE, "reports"), exist_ok=True)
    published, skipped = [], []
    for path in sorted(glob.glob(os.path.join(REPORTS, "*-thermocline-report.md")), reverse=True):
        with open(path) as f:
            md = f.read()
        if "<!-- EDITOR:" in md:
            skipped.append(os.path.basename(path))
            continue
        title, body = md.split("\n", 1)
        title = title.lstrip("# ").strip()
        name = os.path.basename(path)
        with open(os.path.join(SITE, "reports", name), "w") as f:
            f.write(f"---\nlayout: page\ntitle: \"{title}\"\n---\n{body}")
        png = path.replace("-thermocline-report.md", "-radar.png")
        if os.path.exists(png):
            shutil.copy2(png, os.path.join(SITE, "reports", os.path.basename(png)))
        published.append((title, f"reports/{name[:-3]}.html"))

    with open(os.path.join(SITE, "_config.yml"), "w") as f:
        f.write(SITE_CONFIG)
    reports_list = "\n".join(f"- [{t}]({u})" for t, u in published) or "First issue coming soon."
    with open(os.path.join(SITE, "index.md"), "w") as f:
        f.write(f"""---
layout: default
---
# Thermocline

**What is accelerating in on-chain liquidity.** A weekly radar of stablecoin flows, volume and fee rotation
by chain and category, and the shift inside Hyperliquid from crypto to stocks and commodities.

*Early detection, not prediction.* Backtested on three past rotations, the signals caught two, typically when the move
was 25-50% done. Every signal is logged the day it is first reported, so the track record is public.

## Reports

{reports_list}

## Track record

[Signal log](signals.html) · [CSV](signals.csv)

---

Data: DefiLlama, Hyperliquid API. Not financial advice.
""")
    rows = sorted(log_rows, key=lambda r: (r["logged_on"], r["signal_date"]), reverse=True)
    with open(os.path.join(SITE, "signals.md"), "w") as f:
        f.write("---\nlayout: page\ntitle: Signal log\n---\n"
                "Every signal is logged the first time it is reported and never edited afterwards. "
                "After 12 weeks each one is checked against what actually happened.\n\n"
                + (table(["Logged", "Metric", "Direction", "Fired on", "z on that day"],
                         [[r["logged_on"], r["label"], "▲ up" if r["direction"] == "up" else "▼ down",
                           r["signal_date"], r["z"]] for r in rows]) if rows else "No signals yet.")
                + "\n\n[Download CSV](signals.csv)\n")
    if os.path.exists(SIGNAL_LOG):
        shutil.copy2(SIGNAL_LOG, os.path.join(SITE, "signals.csv"))
    return published, skipped


def x_intent(text):
    """Link that opens the X composer pre-filled (posting through the API is paid since 2026)."""
    return "https://x.com/intent/post?text=" + quote(text, safe="")


FARCASTER_CAST_BYTES = 1024


def farcaster_cast(posts, date):
    """Farcaster gets one cast, not a thread: all posts if they fit, else the first and the last.
    Embed: the report page, live once the site is deployed (its preview card already shows the chart).
    shortcut: manual posting via compose link — automated casting needs a paid Neynar plan and an on-chain signer."""
    # farcaster.xyz's composer crashes on "%" in the text when embeds are present (it decodes twice; tested 2026-11-30):
    # the fullwidth percent sign looks the same and survives either way.
    posts = [p.replace("%", "％") for p in posts]
    text = "\n\n".join(posts)
    if len(text.encode()) > FARCASTER_CAST_BYTES:
        text = posts[0] + "\n\n" + posts[-1]
    embeds = [f"{SITE_URL}/reports/{date}-thermocline-report.html"]
    return text, "https://farcaster.xyz/~/compose?text=" + quote(text, safe="") + "".join(
        "&embeds[]=" + quote(e, safe="") for e in embeds)


def pr_body(sig, issue, posts, new_count, notes_path):
    st = {s: sum(m["status"] == s for m in sig["metrics"]) for s in ("signal", "cooling")}
    watch = sum(m["status"].startswith("watch") for m in sig["metrics"])
    date = sig["data_end"]
    L = [f"## Thermocline Report #{issue:03d} — {date} (draft)", "",
         f"{st['signal']} signals up, {st['cooling']} cooling, {watch} on watch; {new_count} new rows in the signal log.", "",
         "### To publish", "",
         f"1. Read `reports/{date}-thermocline-report.md` (and the chart `reports/{date}-radar.png`).",
         f"2. Write the editor's take in `{notes_path}` on this branch (*Add file* in the GitHub UI, 3-5 sentences).",
         "3. **Merge.** The merge re-renders the report with the take, deploys the site and posts it to Telegram.",
         "4. After the publish run: post the thread on X (1/ first, then each one as a reply) and the cast on Farcaster, "
         "with the links below (also in the run summary).", "",
         "Close the PR without merging to skip this week.", "", "### Thread for X", ""]
    for i, p in enumerate(posts, 1):
        L += [f"**{i}/{len(posts)}** ({len(p)} chars) · [open in X]({x_intent(p)})", "", "```", p, "```", ""]
    cast, link = farcaster_cast(posts, date)
    L += ["### Cast for Farcaster", "", f"One cast ({len(cast.encode())} bytes) with the report (and its chart) attached · "
          f"[open in Farcaster]({link})", ""]
    return "\n".join(L)


def main():
    args = sys.argv[1:]
    today = dt.date.today().isoformat()
    draft = "--render" not in args
    if draft:
        if "--fetch" in args:
            fetch()
        build_engine()
        sig = run_engine()
        age = (dt.date.today() - dt.date.fromisoformat(sig["data_end"])).days
        if age > STALE_DAYS:
            print(f"WARNING: data ends {sig['data_end']} ({age} days ago). Run with --fetch.")
        update_signal_log(sig, today)
        os.makedirs(REPORT_DATA, exist_ok=True)
        shutil.copy2(os.path.join(DATA, "signals.json"), os.path.join(REPORT_DATA, f"{sig['data_end']}-signals.json"))
    else:
        with open(os.path.join(REPORT_DATA, f"{args[args.index('--render') + 1]}-signals.json")) as f:
            sig = json.load(f)
    for w in sig["warnings"]:
        print("engine warning:", w)

    date = sig["data_end"]
    # the report shows the log as it stood for its own date, so re-rendering later gives the same page
    all_rows = read_log()
    log_rows = [r for r in all_rows if r["data_end"] <= date]
    new_rows = [r for r in log_rows if r["data_end"] == date]
    diff = archive_snapshot(sig)

    os.makedirs(REPORTS, exist_ok=True)
    issue = len([p for p in glob.glob(os.path.join(REPORTS, "*-thermocline-report.md")) if os.path.basename(p)[:10] < date]) + 1
    notes_path = os.path.join(REPORTS, "notes", f"{date}.md")
    notes = open(notes_path).read() if os.path.exists(notes_path) else None
    chart_name = f"{date}-radar.png"
    has_chart = chart(sig, os.path.join(REPORTS, chart_name))
    md = render(sig, issue, notes, new_rows, log_rows, diff, chart_name if has_chart else None)
    report_path = os.path.join(REPORTS, f"{date}-thermocline-report.md")
    with open(report_path, "w") as f:
        f.write(md)

    n_active = sum(m["status"] != "quiet" for m in sig["metrics"])
    posts = thread(sig, issue)
    with open(os.path.join(REPORTS, f"{date}-thread.txt"), "w") as f:
        f.write("\n\n---\n\n".join(posts) + "\n")
    long_posts = [i for i, p in enumerate(posts) if len(p) > POST_LIMIT]

    print(f"Report #{issue:03d} -> {os.path.relpath(report_path, ROOT)}")
    print(f"engine {sig['timings_ms']['total']:.0f} ms · {len(sig['metrics'])} metrics · {n_active} not quiet · "
          f"{len(new_rows)} signals logged for this date")
    if notes is None:
        print(f"NOTE: no editor's take yet -> write {os.path.relpath(notes_path, ROOT)} and rerun.")
    if long_posts:
        print(f"WARNING: thread posts over {POST_LIMIT} chars: {[i + 1 for i in long_posts]}")
    if draft:
        os.makedirs(BUILD, exist_ok=True)
        with open(os.path.join(BUILD, "pr_body.md"), "w") as f:
            f.write(pr_body(sig, issue, posts, len(new_rows), os.path.relpath(notes_path, ROOT)))
        with open(os.path.join(BUILD, "report_date"), "w") as f:
            f.write(date)

    published, skipped = build_site(all_rows)
    print(f"site/ rebuilt: {len(published)} reports" + (f", NOT published (no editor's take): {skipped}" if skipped else ""))


if __name__ == "__main__":
    main()
