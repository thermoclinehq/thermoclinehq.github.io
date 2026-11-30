---
layout: page
title: "Thermocline Report #001 — 2026-11-30"
---

*What is accelerating in on-chain liquidity this week. Early detection, not prediction.*

## Editor's take

Liquidity is leaving, and what stays is getting selective. Stablecoin supply fell $16.1B in 30 days, $12.8B of it from Ethereum: some "rising shares" this week (Tron) are chains losing dollars more slowly than Ethereum, so read the Fuel table in dollars too.

The one rotation with real size is inside Hyperliquid. Stock and commodity perps (HIP-3) now hold 45% of its open interest, +10 points in a month, with trade[XYZ] alone above $4B. Their share of fees is only 12.7%: open interest is outrunning trading activity, which means positioning more than churn.

Prediction markets are on watch at 11.6% of DEX volume (+2.2 points in 30 days). Solana lost 5.6 points of DEX share and memecoin rails sit near 2% of volume: no sign of a memecoin return.

The small-chain signals (Sui, Aptos, Ink; Aptos and Ink each gained about $340M of stablecoins) are the noisiest kind of signal. They are logged with today's date and will be checked against what happens next, not recommended.

## Signals this week

A **signal** fires when the 30-day change of a share sits 2+ standard deviations above its own last 180 days for 3 days in a row (**cooling** = the same, downwards). *Watch* = z beyond ±1.5, not yet a signal. *Now* = 7-day share; the tables below use 30-day windows, so the two can point in different directions.

| Status | Metric | Now | Δ 30d | z | Last fired |
|---|---|---|---|---|---|
| ▲ signal | Sui share of stablecoin supply | 0.22% | +0.08pp | +4.1 | 2026-11-23 |
| ▲ signal | Ink share of stablecoin supply | 0.17% | +0.11pp | +3.9 | 2026-11-19 |
| ▼ cooling | Tron share of DEX volume | 1.01% | -1.19pp | -3.4 | 2026-11-30 |
| ▲ signal | Aptos share of stablecoin supply | 0.34% | +0.12pp | +2.6 | 2026-11-26 |
| ↘ watch | Ethereum share of DEX volume | 15.89% | -10.16pp | -2.6 | 2026-05-23 |
| ▲ signal | Tron share of stablecoin supply | 32.94% | +1.45pp | +2.5 | 2026-11-10 |
| ▲ signal | Ink share of DEX volume | 0.09% | +0.05pp | +2.2 | 2026-11-27 |
| ↗ watch | Basis Trading share of fees | 1.42% | +0.58pp | +2.1 | 2026-08-10 |
| ▼ cooling | Ethereum share of stablecoin supply | 45.74% | -1.83pp | -2.1 | 2026-11-25 |
| ▲ signal | HIP-3 share of Hyperliquid open interest | 45.03% | +10.31pp | +2.0 | 2026-11-17 |
| ↘ watch | Liquid Staking share of fees | 5.22% | -1.87pp | -1.8 | 2026-02-04 |
| ↗ watch | Stablecoin Issuer share of fees | 41.49% | +9.68pp | +1.8 | 2026-10-08 |
| ↘ watch | Monad share of stablecoin supply | 0.20% | -0.02pp | -1.7 | – |
| ↘ watch | Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3) | 36.97% | -5.33pp | -1.7 | 2026-09-02 |
| ↘ watch | Solana share of stablecoin supply | 4.68% | -0.26pp | -1.7 | 2024-05-20 |
| ↗ watch | Polygon share of DEX volume | 3.67% | +1.34pp | +1.7 | 2026-04-01 |
| ↘ watch | Dexs share of DEX volume | 80.23% | -5.43pp | -1.6 | 2026-07-04 |
| ↗ watch | CDP share of fees | 1.70% | +0.34pp | +1.6 | 2026-10-24 |
| ↗ watch | Prediction Market share of DEX volume | 14.70% | +5.27pp | +1.6 | 2026-06-17 |

![Thermocline radar](2026-11-30-radar.png)

## 1. Fuel — stablecoin flows

Total stablecoin supply: **$282.2B** (-$2.3B in 7 days, -$16.1B in 30 days).

| Chain | Supply | Δ 7d | Δ 30d | Share | Share z |
|---|---|---|---|---|---|
| Ethereum | $129.0B | -$1.1B | -$12.8B | 45.71% | -2.1 |
| Solana | $12.9B | -$521.6M | -$1.8B | 4.57% | -1.7 |
| Tron | $93.2B | -$390.9M | -$1.3B | 33.03% | +2.5 |
| Hyperliquid L1 | $5.9B | +$12.9M | -$883.5M | 2.10% | -1.4 |
| Arc | $1.7B | +$190.2M | +$631.0M | 0.62% | n/a |
| BSC | $13.8B | -$109.1M | -$355.3M | 4.88% | +1.2 |
| Ink | $507.5M | -$33.9M | +$346.1M | 0.18% | +3.9 |
| Aptos | $980.2M | +$31.9M | +$342.1M | 0.35% | +2.6 |
| Base | $4.9B | -$69.9M | -$301.9M | 1.72% | -1.3 |
| Plasma | $1.1B | -$41.9M | -$238.6M | 0.39% | -1.5 |

*Top 10 chains by size of the 30-day move. A chain can gain share while losing dollars when the total shrinks.*

## 2. Momentum — where volume and fees are rotating

**DEX volume by chain** (30 days)

| Chain | Volume 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Ethereum | $47.8B | 19.8% | +2.78pp | -2.6 |
| Solana | $43.6B | 18.1% | -5.59pp | -0.1 |
| Base | $32.1B | 13.3% | +1.50pp | +1.3 |
| BSC | $26.9B | 11.2% | -0.03pp | +0.0 |
| Robinhood Chain | $17.0B | 7.1% | -2.73pp | -0.1 |
| Hyperliquid L1 | $8.3B | 3.5% | +0.70pp | +0.0 |
| Arbitrum | $5.6B | 2.3% | +0.31pp | -0.4 |
| Polygon | $5.4B | 2.3% | -0.06pp | +1.7 |

**DEX volume by category**

| Category | Volume 30d | Share | vs prior 30d |
|---|---|---|---|
| Dexs | $201.1B | 83.5% | -1.14pp |
| Prediction Market | $27.9B | 11.6% | +2.17pp |
| Bridge | $4.2B | 1.7% | +0.17pp |
| Launchpad | $3.9B | 1.6% | -0.72pp |
| Crypto Card Issuer | $949.8M | 0.4% | +0.05pp |
| Yield | $862.3M | 0.4% | -0.07pp |
| DEX Aggregator | $591.4M | 0.2% | -0.17pp |
| RWA | $561.1M | 0.2% | +0.03pp |

Memecoin rails (launchpads + trading apps): **1.98%** of DEX volume (+0.31pp in 30 days, z +0.4).

**Fees by category** (30 days)

| Category | Fees 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Stablecoin Issuer | $736.4M | 37.6% | +4.89pp | +1.8 |
| Dexs | $188.5M | 9.6% | -2.95pp | -1.2 |
| Derivatives | $161.4M | 8.2% | -0.36pp | -0.3 |
| Prediction Market | $146.7M | 7.5% | +1.57pp | +1.2 |
| Lending | $131.7M | 6.7% | +1.57pp | -0.2 |
| Liquid Staking | $107.0M | 5.5% | -0.51pp | -1.8 |
| Launchpad | $69.7M | 3.6% | -1.42pp | -0.0 |
| RWA | $68.8M | 3.5% | -0.10pp | +0.3 |
| Staking Pool | $58.3M | 3.0% | -0.06pp | -0.3 |
| NFT Marketplace | $36.4M | 1.9% | +0.19pp | +0.5 |

## 3. Inside Hyperliquid — crypto vs stocks and commodities (HIP-3)

- HIP-3 share of Hyperliquid open interest: **45.0%** (+10.31pp in 30 days, z +2.0)
- HIP-3 (stocks, commodities) share of Hyperliquid fees: **12.7%** (+3.53pp in 30 days, z +0.5)
- Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3): **37.0%** (-5.33pp in 30 days, z -1.7)

Open interest (DefiLlama): Hyperliquid crypto perps $5.3B, HIP-3 markets $4.3B; all on-chain perp venues excluding HIP-3 $14.0B.

**Live snapshot of Hyperliquid perp dexes** (Hyperliquid API; open interest = contracts × mark price, so it differs from DefiLlama's figures)

| Dex | Markets | Open interest | 24h volume | Most traded |
|---|---|---|---|---|
| Hyperliquid crypto (`main`) | 179 | $6.1B | $5.9B | BTC, ETH, HYPE |
| XYZ (`xyz`) | 125 | $4.2B | $2.7B | SKHX, XYZ100, SP500 |
| EntropyIO (`io`) | 19 | $109.9M | $47.9M | ANTH, NVDA, SNDK |
| Paragon (`para`) | 33 | $13.4M | $3.3M | STX, UNITREE, ANTH |
| Markets By Kinetiq (`mkts`) | 1 | $138.0K | $111.6K | BVIV |

*New listings: baseline snapshot recorded this week; changes will be tracked from the next issue.*

**Most crowded positioning** (largest funding, markets with ≥ $5M open interest)

| Market | Funding (annualised) | Who pays | Open interest |
|---|---|---|---|
| WLFI | -622% | shorts | $6.8M |
| xyz:ZHIPU | -248% | shorts | $5.7M |
| xyz:CXMT | -234% | shorts | $13.7M |
| xyz:PURRDAT | 100% | longs | $13.0M |
| io:PRL | 76% | longs | $9.1M |
| TRUMP | -73% | shorts | $9.5M |

## Signal log (public track record)

Every signal is logged the first time it is reported. In 12 weeks we will check which ones led to a real rotation.

| Logged | Metric | Direction | Fired on | z |
|---|---|---|---|---|
| 2026-11-30 | Tron share of DEX volume | ▼ down | 2026-11-30 | -3.36 |
| 2026-11-30 | Ink share of DEX volume | ▲ up | 2026-11-27 | 2.72 |
| 2026-11-30 | Aptos share of stablecoin supply | ▲ up | 2026-11-26 | 2.30 |
| 2026-11-30 | Ethereum share of stablecoin supply | ▼ down | 2026-11-25 | -2.24 |
| 2026-11-30 | Sui share of stablecoin supply | ▲ up | 2026-11-23 | 2.77 |
| 2026-11-30 | Ink share of stablecoin supply | ▲ up | 2026-11-19 | 3.91 |
| 2026-11-30 | HIP-3 share of Hyperliquid open interest | ▲ up | 2026-11-17 | 2.20 |
| 2026-11-30 | Lending share of fees | ▲ up | 2026-11-16 | 2.12 |
| 2026-11-30 | Tron share of stablecoin supply | ▲ up | 2026-11-10 | 2.14 |

*9 new this week.*

## Method

- Shares of stablecoin supply, DEX volume, fees and open interest by chain and category, computed daily.
- Signal: z-score of the 30-day change in share vs the previous 180 days ≥ 2 for 3 consecutive days.
- Backtested on three past rotations (memecoins 2024-25, perp DEXs 2025, stocks/commodities on Hyperliquid 2026): the signals caught 2 of 3, typically when the move was 25-50% done — **early detection, not prediction**.
- Data: DefiLlama, Hyperliquid API. Not financial advice.
