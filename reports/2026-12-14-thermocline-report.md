# Thermocline Report #002 — 2026-12-14

*What is accelerating in on-chain liquidity this week. Early detection, not prediction.*

## Editor's take

<!-- EDITOR: 3-5 sentences on what matters this week. -->

## Signals this week

A **signal** fires when the 30-day change of a share sits 2+ standard deviations above its own last 180 days for 3 days in a row (**cooling** = the same, downwards). *Watch* = z beyond ±1.5, not yet a signal. *Now* = 7-day share; the tables below use 30-day windows, so the two can point in different directions.

| Status | Metric | Now | Δ 30d | z | Last fired |
|---|---|---|---|---|---|
| ▲ signal | Ink share of DEX volume | 0.56% | +0.50pp | +9.1 | 2026-12-06 |
| ▲ signal | Ink share of stablecoin supply | 0.25% | +0.18pp | +3.4 | 2026-11-19 |
| ▼ cooling | Plasma share of stablecoin supply | 0.31% | -0.22pp | -3.3 | 2026-12-10 |
| ▼ cooling | Base share of stablecoin supply | 1.74% | -0.07pp | -3.0 | 2026-12-13 |
| ▲ signal | Avalanche share of stablecoin supply | 0.36% | +0.06pp | +2.5 | 2026-12-13 |
| ↘ watch | Dexs share of DEX volume | 78.03% | -7.06pp | -2.1 | 2026-07-04 |
| ↗ watch | OP Mainnet share of stablecoin supply | 0.18% | +0.05pp | +1.7 | 2026-10-14 |
| ↘ watch | Lending share of fees | 4.76% | -2.77pp | -1.5 | 2026-03-07 |
| ▲ signal | Block Builders share of fees | 0.32% | -0.55pp | -0.5 | 2026-12-08 |
| ▼ cooling | Risk Curators share of fees | 1.01% | -0.07pp | -0.5 | 2026-12-08 |
| ▼ cooling | Staking Pool share of fees | 2.89% | +0.02pp | +0.1 | 2026-12-07 |

![Thermocline radar](2026-12-14-radar.png)

## 1. Fuel — stablecoin flows

Total stablecoin supply: **$282.8B** (+$2.5B in 7 days, -$5.1B in 30 days).

| Chain | Supply | Δ 7d | Δ 30d | Share | Share z |
|---|---|---|---|---|---|
| Ethereum | $130.5B | +$1.9B | -$1.6B | 46.16% | +1.2 |
| Tron | $92.7B | -$410.6M | -$1.2B | 32.78% | -0.6 |
| Solana | $13.4B | +$903.8M | -$866.6M | 4.72% | -1.0 |
| Plasma | $833.6M | -$186.9M | -$807.9M | 0.29% | -3.3 |
| Hyperliquid L1 | $5.7B | -$116.5M | -$573.9M | 2.01% | -1.2 |
| Arc | $1.9B | +$103.9M | +$490.8M | 0.68% | n/a |
| Ink | $757.5M | +$155.2M | +$489.2M | 0.27% | +3.4 |
| Arbitrum | $3.6B | +$17.8M | -$390.1M | 1.26% | +0.3 |
| BSC | $13.7B | +$91.1M | -$324.1M | 4.86% | -0.4 |
| Tempo | $1.1B | +$28.1M | +$291.1M | 0.39% | +0.9 |

*Top 10 chains by size of the 30-day move. A chain can gain share while losing dollars when the total shrinks.*

## 2. Momentum — where volume and fees are rotating

**DEX volume by chain** (30 days)

| Chain | Volume 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Ethereum | $48.6B | 20.4% | -0.20pp | -0.4 |
| Solana | $41.0B | 17.2% | -3.54pp | +0.4 |
| Base | $33.4B | 14.0% | +2.22pp | +0.7 |
| BSC | $25.4B | 10.7% | -0.95pp | -0.1 |
| Robinhood Chain | $13.7B | 5.8% | -2.14pp | -0.4 |
| Hyperliquid L1 | $9.8B | 4.1% | +1.00pp | +0.0 |
| Arbitrum | $5.4B | 2.3% | +0.02pp | -0.6 |
| Polygon | $4.5B | 1.9% | -0.24pp | -0.1 |

**DEX volume by category**

| Category | Volume 30d | Share | vs prior 30d |
|---|---|---|---|
| Dexs | $198.1B | 83.2% | -1.24pp |
| Prediction Market | $27.5B | 11.6% | +1.33pp |
| Bridge | $5.1B | 2.1% | +0.58pp |
| Launchpad | $3.5B | 1.5% | -0.37pp |
| Yield | $1.1B | 0.5% | -0.08pp |
| Crypto Card Issuer | $736.8M | 0.3% | +0.03pp |
| DEX Aggregator | $654.0M | 0.3% | -0.11pp |
| RWA | $532.9M | 0.2% | -0.00pp |

Memecoin rails (launchpads + trading apps): **1.83%** of DEX volume (+0.26pp in 30 days, z +0.2).

**Fees by category** (30 days)

| Category | Fees 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Stablecoin Issuer | $740.6M | 36.9% | +2.67pp | +1.4 |
| Derivatives | $184.2M | 9.2% | +1.10pp | -1.1 |
| Dexs | $175.6M | 8.8% | -2.22pp | -0.7 |
| Lending | $175.5M | 8.8% | +2.74pp | -1.5 |
| Prediction Market | $143.4M | 7.2% | +0.49pp | +0.2 |
| Liquid Staking | $100.0M | 5.0% | -1.39pp | -0.5 |
| RWA | $72.3M | 3.6% | -0.06pp | +1.2 |
| Launchpad | $63.0M | 3.1% | -0.86pp | -0.1 |
| Staking Pool | $52.0M | 2.6% | -0.45pp | +0.1 |
| NFT Marketplace | $35.6M | 1.8% | -0.00pp | +1.2 |

## 3. Inside Hyperliquid — crypto vs stocks and commodities (HIP-3)

- HIP-3 share of Hyperliquid open interest: **46.0%** (+5.69pp in 30 days, z +0.9)
- HIP-3 (stocks, commodities) share of Hyperliquid fees: **9.0%** (-1.55pp in 30 days, z -0.3)
- Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3): **38.3%** (-2.92pp in 30 days, z -0.8)

Open interest (DefiLlama): Hyperliquid crypto perps $5.0B, HIP-3 markets $4.3B; all on-chain perp venues excluding HIP-3 $13.0B.

**Live snapshot of Hyperliquid perp dexes** (Hyperliquid API; open interest = contracts × mark price, so it differs from DefiLlama's figures)

| Dex | Markets | Open interest | 24h volume | Most traded |
|---|---|---|---|---|
| Hyperliquid crypto (`main`) | 179 | $5.6B | $5.3B | BTC, ETH, HYPE |
| XYZ (`xyz`) | 133 | $4.2B | $3.3B | ANT, SP500, XYZ100 |
| EntropyIO (`io`) | 23 | $81.0M | $71.7M | EWY, NVDA, ANTH |
| Paragon (`para`) | 35 | $10.2M | $4.5M | UNITREE, IREN, ANTH |
| Markets By Kinetiq (`mkts`) | 1 | $169.0K | $37.3K | BVIV |

**New since 2026-11-30:** markets: xyz:ACN, xyz:APP, xyz:COHR, xyz:KRE, xyz:RBLX, xyz:SMCI, xyz:SNOW, xyz:STX, xyz:WULF, io:AMD, io:NVDL, io:SOXL, io:SOXS, para:HYPE2, para:VAR; delisted: xyz:OURA

**Most crowded positioning** (largest funding, markets with ≥ $5M open interest)

| Market | Funding (annualised) | Who pays | Open interest |
|---|---|---|---|
| io:EWY | -4380% | shorts | $6.5M |
| xyz:EWY | -2721% | shorts | $98.0M |
| xyz:EWZ | -927% | shorts | $6.8M |
| STRK | -234% | shorts | $13.0M |
| xyz:NET | 113% | longs | $10.8M |
| xyz:SKHX | 91% | longs | $161.2M |

## Signal log (public track record)

Every signal is logged the first time it is reported. In 12 weeks we will check which ones led to a real rotation.

| Logged | Metric | Direction | Fired on | z |
|---|---|---|---|---|
| 2026-12-15 | Avalanche share of stablecoin supply | ▲ up | 2026-12-13 | 2.15 |
| 2026-12-15 | Base share of stablecoin supply | ▼ down | 2026-12-13 | -2.84 |
| 2026-12-15 | Plasma share of stablecoin supply | ▼ down | 2026-12-10 | -2.57 |
| 2026-12-15 | Block Builders share of fees | ▲ up | 2026-12-08 | 2.43 |
| 2026-12-15 | Risk Curators share of fees | ▼ down | 2026-12-08 | -2.37 |
| 2026-12-15 | Staking Pool share of fees | ▼ down | 2026-12-07 | -2.80 |
| 2026-12-15 | Ink share of DEX volume | ▲ up | 2026-12-06 | 2.16 |
| 2026-12-15 | Lending share of fees | ▲ up | 2026-12-06 | 6.59 |
| 2026-12-15 | Base share of stablecoin supply | ▼ down | 2026-12-05 | -2.30 |
| 2026-12-15 | Bridge share of DEX volume | ▲ up | 2026-12-05 | 2.80 |
| 2026-12-15 | Solana share of stablecoin supply | ▼ down | 2026-12-04 | -2.19 |
| 2026-12-15 | Liquid Staking share of fees | ▼ down | 2026-12-03 | -2.32 |
| 2026-12-15 | Ethereum share of DEX volume | ▼ down | 2026-12-01 | -2.67 |
| 2026-12-15 | Block Builders share of fees | ▼ down | 2026-11-30 | -4.80 |
| 2026-11-30 | Tron share of DEX volume | ▼ down | 2026-11-30 | -3.36 |
| 2026-11-30 | Ink share of DEX volume | ▲ up | 2026-11-27 | 2.72 |
| 2026-11-30 | Aptos share of stablecoin supply | ▲ up | 2026-11-26 | 2.30 |
| 2026-11-30 | Ethereum share of stablecoin supply | ▼ down | 2026-11-25 | -2.24 |
| 2026-11-30 | Sui share of stablecoin supply | ▲ up | 2026-11-23 | 2.77 |
| 2026-11-30 | Ink share of stablecoin supply | ▲ up | 2026-11-19 | 3.91 |
| 2026-11-30 | HIP-3 share of Hyperliquid open interest | ▲ up | 2026-11-17 | 2.20 |
| 2026-11-30 | Lending share of fees | ▲ up | 2026-11-16 | 2.12 |
| 2026-11-30 | Tron share of stablecoin supply | ▲ up | 2026-11-10 | 2.14 |

*14 new this week.*

## Method

- Shares of stablecoin supply, DEX volume, fees and open interest by chain and category, computed daily.
- Signal: z-score of the 30-day change in share vs the previous 180 days ≥ 2 for 3 consecutive days.
- Backtested on three past rotations (memecoins 2024-25, perp DEXs 2025, stocks/commodities on Hyperliquid 2026): the signals caught 2 of 3, typically when the move was 25-50% done — **early detection, not prediction**.
- Data: DefiLlama, Hyperliquid API. Not financial advice.
