# Thermocline Report #002 — 2026-12-07

*What is accelerating in on-chain liquidity this week. Early detection, not prediction.*

## Editor's take

<!-- EDITOR: 3-5 sentences on what matters this week. -->

## Signals this week

A **signal** fires when the 30-day change of a share sits 2+ standard deviations above its own last 180 days for 3 days in a row (**cooling** = the same, downwards). *Watch* = z beyond ±1.5, not yet a signal. *Now* = 7-day share; the tables below use 30-day windows, so the two can point in different directions.

| Status | Metric | Now | Δ 30d | z | Last fired |
|---|---|---|---|---|---|
| ▲ signal | Lending share of fees | 16.02% | +9.93pp | +6.0 | 2026-12-06 |
| ▲ signal | Ink share of stablecoin supply | 0.21% | +0.15pp | +3.8 | 2026-11-19 |
| ▼ cooling | Staking Pool share of fees | 2.06% | -1.30pp | -2.9 | 2026-12-07 |
| ▲ signal | Bridge share of DEX volume | 2.53% | +0.95pp | +2.7 | 2026-12-05 |
| ▼ cooling | Solana share of stablecoin supply | 4.46% | -0.49pp | -2.6 | 2026-12-04 |
| ▼ cooling | Block Builders share of fees | 4.01% | +3.38pp | +2.5 | 2026-11-30 |
| ▲ signal | Ink share of DEX volume | 0.10% | +0.05pp | +2.2 | 2026-12-06 |
| ↘ watch | Risk Curators share of fees | 0.76% | -0.30pp | -2.2 | 2026-04-02 |
| ▼ cooling | NFT Marketplace share of fees | 1.42% | -0.52pp | -2.1 | 2026-12-07 |
| ▼ cooling | Base share of stablecoin supply | 1.74% | -0.03pp | -2.0 | 2026-12-05 |
| ▲ signal | Aptos share of stablecoin supply | 0.33% | +0.11pp | +2.0 | 2026-11-26 |
| ↘ watch | Plasma share of stablecoin supply | 0.37% | -0.10pp | -2.0 | – |
| ↘ watch | Tempo share of DEX volume | 0.00% | -0.02pp | -1.8 | 2026-09-12 |
| ↗ watch | Sui share of stablecoin supply | 0.22% | +0.05pp | +1.8 | 2026-11-23 |
| ▼ cooling | Liquid Staking share of fees | 4.41% | -2.09pp | -1.8 | 2026-12-02 |
| ↗ watch | Hyperliquid L1 share of DEX volume | 5.34% | +2.24pp | +1.6 | 2026-05-21 |
| ↗ watch | Avalanche share of stablecoin supply | 0.34% | +0.03pp | +1.6 | 2024-04-01 |
| ▲ signal | Basis Trading share of fees | 0.82% | -0.20pp | -0.8 | 2026-12-01 |
| ▼ cooling | Ethereum share of DEX volume | 24.50% | +2.66pp | +0.5 | 2026-12-01 |
| ▼ cooling | Tron share of DEX volume | 1.15% | +0.19pp | +0.5 | 2026-11-30 |

![Thermocline radar](2026-12-07-radar.png)

## 1. Fuel — stablecoin flows

Total stablecoin supply: **$280.4B** (-$1.8B in 7 days, -$11.6B in 30 days).

| Chain | Supply | Δ 7d | Δ 30d | Share | Share z |
|---|---|---|---|---|---|
| Ethereum | $128.7B | -$285.0M | -$6.8B | 45.89% | -0.7 |
| Solana | $12.5B | -$431.8M | -$2.1B | 4.44% | -2.6 |
| Tron | $93.1B | -$40.4M | -$1.1B | 33.22% | +1.2 |
| Hyperliquid L1 | $5.8B | -$124.7M | -$872.1M | 2.07% | -1.2 |
| Arc | $1.8B | +$80.4M | +$532.0M | 0.65% | n/a |
| BSC | $13.6B | -$107.9M | -$474.9M | 4.87% | +0.4 |
| Plasma | $1.0B | -$68.9M | -$455.0M | 0.36% | -2.0 |
| Ink | $602.5M | +$95.0M | +$435.3M | 0.21% | +3.8 |
| Polygon | $3.2B | -$160.6M | -$251.6M | 1.14% | +0.2 |
| Tempo | $1.1B | +$248.6M | +$250.6M | 0.38% | +1.0 |

*Top 10 chains by size of the 30-day move. A chain can gain share while losing dollars when the total shrinks.*

## 2. Momentum — where volume and fees are rotating

**DEX volume by chain** (30 days)

| Chain | Volume 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Ethereum | $53.9B | 20.8% | +1.84pp | +0.5 |
| Solana | $44.4B | 17.1% | -5.63pp | -0.4 |
| Base | $35.7B | 13.7% | +2.23pp | +0.8 |
| BSC | $28.3B | 10.9% | -0.19pp | -0.1 |
| Robinhood Chain | $16.0B | 6.1% | -2.64pp | -0.6 |
| Hyperliquid L1 | $10.7B | 4.1% | +1.23pp | +1.6 |
| Arbitrum | $6.2B | 2.4% | +0.23pp | +0.6 |
| Polygon | $5.0B | 1.9% | -0.29pp | -0.6 |

**DEX volume by category**

| Category | Volume 30d | Share | vs prior 30d |
|---|---|---|---|
| Dexs | $218.9B | 84.3% | +0.02pp |
| Prediction Market | $28.0B | 10.8% | +0.83pp |
| Bridge | $5.2B | 2.0% | +0.43pp |
| Launchpad | $3.7B | 1.4% | -0.62pp |
| Crypto Card Issuer | $1.1B | 0.4% | +0.05pp |
| DEX Aggregator | $700.3M | 0.3% | -0.06pp |
| Yield | $596.1M | 0.2% | -0.36pp |
| RWA | $566.4M | 0.2% | -0.00pp |

Memecoin rails (launchpads + trading apps): **1.05%** of DEX volume (-0.70pp in 30 days, z -1.3).

**Fees by category** (30 days)

| Category | Fees 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Stablecoin Issuer | $739.3M | 35.5% | +2.02pp | -0.9 |
| Derivatives | $196.8M | 9.4% | +0.45pp | +1.2 |
| Lending | $195.8M | 9.4% | +3.99pp | +6.0 |
| Dexs | $194.7M | 9.3% | -2.11pp | -0.3 |
| Prediction Market | $146.1M | 7.0% | +0.67pp | -1.1 |
| Liquid Staking | $107.8M | 5.2% | -1.21pp | -1.8 |
| RWA | $71.7M | 3.4% | -0.36pp | -1.2 |
| Launchpad | $66.5M | 3.2% | -1.10pp | -0.5 |
| Staking Pool | $54.3M | 2.6% | -0.45pp | -2.9 |
| NFT Marketplace | $35.7M | 1.7% | -0.03pp | -2.1 |

## 3. Inside Hyperliquid — crypto vs stocks and commodities (HIP-3)

- HIP-3 share of Hyperliquid open interest: **44.5%** (+7.21pp in 30 days, z +1.2)
- HIP-3 (stocks, commodities) share of Hyperliquid fees: **6.1%** (-7.36pp in 30 days, z -1.3)
- Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3): **38.3%** (-4.16pp in 30 days, z -1.3)

Open interest (DefiLlama): Hyperliquid crypto perps $5.0B, HIP-3 markets $3.9B; all on-chain perp venues excluding HIP-3 $13.3B.

**Live snapshot of Hyperliquid perp dexes** (Hyperliquid API; open interest = contracts × mark price, so it differs from DefiLlama's figures)

| Dex | Markets | Open interest | 24h volume | Most traded |
|---|---|---|---|---|
| Hyperliquid crypto (`main`) | 179 | $5.8B | $7.5B | BTC, ETH, HYPE |
| XYZ (`xyz`) | 128 | $3.8B | $3.7B | XYZ100, SP500, ANT |
| EntropyIO (`io`) | 22 | $72.9M | $67.6M | NVDA, ANTH, SNDK |
| Paragon (`para`) | 35 | $10.0M | $4.0M | UNITREE, DRV, NET |
| Markets By Kinetiq (`mkts`) | 1 | $256.2K | $155.2K | BVIV |

**New since 2026-11-30:** markets: xyz:RBLX, xyz:SMCI, xyz:SNOW, xyz:WULF, io:NVDL, io:SOXL, io:SOXS, para:HYPE2, para:VAR; delisted: xyz:OURA

**Most crowded positioning** (largest funding, markets with ≥ $5M open interest)

| Market | Funding (annualised) | Who pays | Open interest |
|---|---|---|---|
| xyz:NATGAS | -1357% | shorts | $19.8M |
| xyz:BRENTOIL | -278% | shorts | $136.4M |
| xyz:CL | -121% | shorts | $126.0M |
| WLFI | -106% | shorts | $5.5M |
| xyz:ZHIPU | -102% | shorts | $5.1M |
| xyz:STRC | 61% | longs | $22.4M |

## Signal log (public track record)

Every signal is logged the first time it is reported. In 12 weeks we will check which ones led to a real rotation.

| Logged | Metric | Direction | Fired on | z |
|---|---|---|---|---|
| 2026-12-07 | Staking Pool share of fees | ▼ down | 2026-12-07 | -2.86 |
| 2026-12-07 | NFT Marketplace share of fees | ▼ down | 2026-12-07 | -2.07 |
| 2026-12-07 | Ink share of DEX volume | ▲ up | 2026-12-06 | 2.16 |
| 2026-12-07 | Lending share of fees | ▲ up | 2026-12-06 | 6.54 |
| 2026-12-07 | Base share of stablecoin supply | ▼ down | 2026-12-05 | -2.30 |
| 2026-12-07 | Bridge share of DEX volume | ▲ up | 2026-12-05 | 2.78 |
| 2026-12-07 | Solana share of stablecoin supply | ▼ down | 2026-12-04 | -2.19 |
| 2026-12-07 | Liquid Staking share of fees | ▼ down | 2026-12-02 | -2.18 |
| 2026-12-07 | Ethereum share of DEX volume | ▼ down | 2026-12-01 | -2.67 |
| 2026-12-07 | Basis Trading share of fees | ▲ up | 2026-12-01 | 2.03 |
| 2026-12-07 | Block Builders share of fees | ▼ down | 2026-11-30 | -4.80 |
| 2026-11-30 | Tron share of DEX volume | ▼ down | 2026-11-30 | -3.36 |
| 2026-11-30 | Ink share of DEX volume | ▲ up | 2026-11-27 | 2.72 |
| 2026-11-30 | Aptos share of stablecoin supply | ▲ up | 2026-11-26 | 2.30 |
| 2026-11-30 | Ethereum share of stablecoin supply | ▼ down | 2026-11-25 | -2.24 |
| 2026-11-30 | Sui share of stablecoin supply | ▲ up | 2026-11-23 | 2.77 |
| 2026-11-30 | Ink share of stablecoin supply | ▲ up | 2026-11-19 | 3.91 |
| 2026-11-30 | HIP-3 share of Hyperliquid open interest | ▲ up | 2026-11-17 | 2.20 |
| 2026-11-30 | Lending share of fees | ▲ up | 2026-11-16 | 2.12 |
| 2026-11-30 | Tron share of stablecoin supply | ▲ up | 2026-11-10 | 2.14 |

*11 new this week.*

## Method

- Shares of stablecoin supply, DEX volume, fees and open interest by chain and category, computed daily.
- Signal: z-score of the 30-day change in share vs the previous 180 days ≥ 2 for 3 consecutive days.
- Backtested on three past rotations (memecoins 2024-25, perp DEXs 2025, stocks/commodities on Hyperliquid 2026): the signals caught 2 of 3, typically when the move was 25-50% done — **early detection, not prediction**.
- Data: DefiLlama, Hyperliquid API. Not financial advice.
