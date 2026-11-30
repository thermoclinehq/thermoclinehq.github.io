# Thermocline

What is accelerating in on-chain liquidity. A weekly radar of stablecoin flows, volume and fee rotation by chain
and category, and the shift inside Hyperliquid from crypto to stocks and commodities.
**Early detection, not prediction.** Reports: https://thermoclinehq.github.io

## How it works

| Step | Code | What it does |
|---|---|---|
| Fetch | `thermocline_fetch.py` | Raw data from DefiLlama and the Hyperliquid API into `radar_data/` (stdlib + curl). |
| Engine | `thermo-core/` (Rust) | Parses the large JSON files, computes every share, z-score and signal → `radar_data/signals.json` (~0.1 s for 64 metrics). |
| Report | `thermocline_report.py` | Signal log, Hyperliquid snapshot diff, report + chart + thread, Jekyll site in `site/`. |
| Announce | `thermocline_publish.py` | Posts to Telegram; prints "open in X" and "open in Farcaster" links (automated posting there is paid). |
| Research | `thermocline_backtest.py` | Backtest on three past rotations; `tests/check_parity.py` keeps the Rust engine equal to it. |

**Signal:** z-score of the 30-day change in a share, against the previous 180 days, ≥ 2 (or ≤ −2) for 3 consecutive days.
Every signal is logged the first time it is reported (`log/signal_log.csv`) and never edited afterwards.

## Weekly cycle (GitHub Actions)

1. **Monday 06:00 UTC** — `weekly-report.yml` fetches the data, runs tests and the engine, and opens a draft pull request.
2. **Review** — an editor reads the draft and adds a 3-5 sentence take in `reports/notes/<date>.md`.
3. **Merge** — `publish.yml` re-renders the report with the take, deploys the site and posts to Telegram.
   The run summary has the links to post the thread on X and the cast on Farcaster.

A report without an editor's take is never published.

## Run locally

```bash
python3 thermocline_report.py --fetch      # draft (needs Rust + matplotlib)
python3 thermocline_report.py --render DATE
python3 thermocline_publish.py DATE --dry-run
cargo test --manifest-path thermo-core/Cargo.toml && python3 tests/check_parity.py
```

Data: DefiLlama, Hyperliquid API. Not financial advice.
