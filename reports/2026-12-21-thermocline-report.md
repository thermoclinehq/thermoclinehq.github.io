# Thermocline Report #002 — 2026-12-21

*What is accelerating in on-chain liquidity this week. Early detection, not prediction.*

## Editor's take

<!-- EDITOR: 3-5 sentences on what matters this week. -->

## Signals this week

A **signal** fires when the 30-day change of a share sits 2+ standard deviations above its own last 180 days for 3 days in a row (**cooling** = the same, downwards). *Watch* = z beyond ±1.5, not yet a signal. *Now* = 7-day share; the tables below use 30-day windows, so the two can point in different directions.

| Status | Metric | Now | Δ 30d | z | Last fired |
|---|---|---|---|---|---|
| ▼ cooling | Plasma share of stablecoin supply | 0.28% | -0.26pp | -3.0 | 2026-12-10 |
| ▲ signal | Ethereum share of stablecoin supply | 46.57% | +0.66pp | +2.5 | 2026-12-21 |
| ▲ signal | Ink share of stablecoin supply | 0.27% | +0.14pp | +2.1 | 2026-11-19 |
| ↘ watch | Tron share of stablecoin supply | 32.54% | -0.19pp | -2.1 | 2025-08-31 |
| ↗ watch | Avalanche share of stablecoin supply | 0.33% | +0.04pp | +2.0 | 2026-12-13 |
| ↗ watch | OP Mainnet share of stablecoin supply | 0.19% | +0.05pp | +1.7 | 2026-10-14 |
| ↗ watch | Stellar share of stablecoin supply | 0.20% | +0.05pp | +1.6 | 2026-08-12 |
| ↗ watch | Prediction Market share of DEX volume | 15.62% | +5.31pp | +1.5 | 2026-06-17 |

![Thermocline radar](2026-12-21-radar.png)

## 1. Fuel — stablecoin flows

Total stablecoin supply: **$281.5B** (-$1.3B in 7 days, -$1.9B in 30 days).

| Chain | Supply | Δ 7d | Δ 30d | Share | Share z |
|---|---|---|---|---|---|
| Ethereum | $131.9B | +$1.3B | +$2.5B | 46.85% | +2.5 |
| Tron | $90.9B | -$1.8B | -$2.3B | 32.31% | -2.1 |
| Arbitrum | $3.2B | -$396.5M | -$998.3M | 1.13% | -0.6 |
| Plasma | $791.2M | -$42.4M | -$686.3M | 0.28% | -3.0 |
| Arc | $2.0B | +$110.5M | +$421.8M | 0.73% | -0.6 |
| Solana | $12.9B | -$505.7M | -$402.8M | 4.57% | -0.9 |
| Tempo | $1.1B | +$13.4M | +$295.4M | 0.39% | +0.8 |
| Ink | $756.6M | -$937.8K | +$288.3M | 0.27% | +2.1 |
| Aptos | $664.5M | -$65.0M | -$272.0M | 0.24% | -0.9 |
| Base | $5.2B | +$197.9M | +$196.0M | 1.83% | -0.6 |

*Top 10 chains by size of the 30-day move. A chain can gain share while losing dollars when the total shrinks.*

## 2. Momentum — where volume and fees are rotating

**DEX volume by chain** (30 days)

| Chain | Volume 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Ethereum | $45.3B | 20.4% | -1.46pp | -0.2 |
| Solana | $36.9B | 16.6% | -2.61pp | -0.1 |
| Base | $32.1B | 14.5% | +2.06pp | +1.0 |
| BSC | $23.6B | 10.6% | -0.47pp | +0.1 |
| Robinhood Chain | $11.5B | 5.2% | -1.95pp | -0.5 |
| Hyperliquid L1 | $8.8B | 3.9% | +0.52pp | -0.3 |
| Arbitrum | $4.8B | 2.2% | -0.19pp | -0.3 |
| Polygon | $4.7B | 2.1% | +0.08pp | +0.3 |

**DEX volume by category**

| Category | Volume 30d | Share | vs prior 30d |
|---|---|---|---|
| Dexs | $182.1B | 82.0% | -2.76pp |
| Prediction Market | $28.2B | 12.7% | +2.35pp |
| Bridge | $4.8B | 2.2% | +0.55pp |
| Launchpad | $3.4B | 1.5% | -0.10pp |
| Yield | $1.0B | 0.5% | +0.01pp |
| Crypto Card Issuer | $715.4M | 0.3% | +0.04pp |
| DEX Aggregator | $562.1M | 0.3% | -0.08pp |
| RWA | $486.3M | 0.2% | -0.02pp |

Memecoin rails (launchpads + trading apps): **1.59%** of DEX volume (+0.23pp in 30 days, z +0.2).

**Fees by category** (30 days)

| Category | Fees 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Stablecoin Issuer | $740.5M | 37.4% | +2.99pp | +0.7 |
| Derivatives | $169.9M | 8.6% | +0.18pp | -1.1 |
| Lending | $165.8M | 8.4% | +1.89pp | -1.0 |
| Dexs | $165.6M | 8.4% | -2.25pp | -0.5 |
| Prediction Market | $155.5M | 7.9% | +1.04pp | +0.8 |
| Liquid Staking | $98.2M | 5.0% | -1.30pp | +0.2 |
| RWA | $75.0M | 3.8% | -0.06pp | -0.1 |
| Launchpad | $61.6M | 3.1% | -0.36pp | +0.0 |
| Staking Pool | $51.6M | 2.6% | -0.34pp | +0.7 |
| NFT Marketplace | $36.0M | 1.8% | +0.05pp | +0.8 |

## 3. Inside Hyperliquid — crypto vs stocks and commodities (HIP-3)

- HIP-3 share of Hyperliquid open interest: **30.4%** (+1.88pp in 30 days, z +0.2)
- HIP-3 (stocks, commodities) share of Hyperliquid fees: **8.1%** (-2.49pp in 30 days, z -0.4)
- Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3): **39.0%** (+0.85pp in 30 days, z +0.5)

Open interest (DefiLlama): Hyperliquid crypto perps $5.3B, HIP-3 markets $2.3B; all on-chain perp venues excluding HIP-3 $13.1B.

**Live snapshot of Hyperliquid perp dexes** (Hyperliquid API; open interest = contracts × mark price, so it differs from DefiLlama's figures)

| Dex | Markets | Open interest | 24h volume | Most traded |
|---|---|---|---|---|
| Hyperliquid crypto (`main`) | 178 | $5.8B | $4.5B | BTC, ETH, HYPE |
| XYZ (`xyz`) | 135 | $4.6B | $1.7B | XYZ100, ANT, SP500 |
| EntropyIO (`io`) | 25 | $81.0M | $38.4M | NVDA, ANTH, MSFT |
| Paragon (`para`) | 34 | $10.2M | $3.7M | UNITREE, ANTH, DRV |
| Markets By Kinetiq (`mkts`) | 1 | $188.6K | $101.8K | BVIV |

**New since 2026-11-30:** markets: xyz:ACN, xyz:APP, xyz:COHR, xyz:KRE, xyz:MELI, xyz:NU, xyz:RBLX, xyz:SMCI, xyz:SNOW, xyz:STX, xyz:WULF, io:AMD, io:MSFT, io:NVDL, io:SOXL, io:SOXS, io:U, para:HYPE2, para:VAR; delisted: PNUT, xyz:OURA, para:ANSEM

**Most crowded positioning** (largest funding, markets with ≥ $5M open interest)

| Market | Funding (annualised) | Who pays | Open interest |
|---|---|---|---|
| USELESS | 211% | longs | $5.2M |
| xyz:ZHIPU | 118% | longs | $6.6M |
| TRUMP | -117% | shorts | $8.8M |
| xyz:STRC | -98% | shorts | $13.9M |
| xyz:KIOXIA | 90% | longs | $11.4M |
| xyz:PURRDAT | 79% | longs | $16.3M |

## Signal log (public track record)

Every signal is logged the first time it is reported. In 12 weeks we will check which ones led to a real rotation.

| Logged | Metric | Direction | Fired on | z |
|---|---|---|---|---|
| 2026-12-21 | Ethereum share of stablecoin supply | ▲ up | 2026-12-21 | 2.45 |
| 2026-12-21 | Avalanche share of stablecoin supply | ▲ up | 2026-12-13 | 2.15 |
| 2026-12-21 | Base share of stablecoin supply | ▼ down | 2026-12-13 | -2.84 |
| 2026-12-21 | Plasma share of stablecoin supply | ▼ down | 2026-12-10 | -2.57 |
| 2026-12-21 | Block Builders share of fees | ▲ up | 2026-12-08 | 2.42 |
| 2026-12-21 | Risk Curators share of fees | ▼ down | 2026-12-08 | -2.38 |
| 2026-12-21 | Staking Pool share of fees | ▼ down | 2026-12-07 | -2.76 |
| 2026-11-30 | Tron share of DEX volume | ▼ down | 2026-11-30 | -3.36 |
| 2026-11-30 | Ink share of DEX volume | ▲ up | 2026-11-27 | 2.72 |
| 2026-11-30 | Aptos share of stablecoin supply | ▲ up | 2026-11-26 | 2.30 |
| 2026-11-30 | Ethereum share of stablecoin supply | ▼ down | 2026-11-25 | -2.24 |
| 2026-11-30 | Sui share of stablecoin supply | ▲ up | 2026-11-23 | 2.77 |
| 2026-11-30 | Ink share of stablecoin supply | ▲ up | 2026-11-19 | 3.91 |
| 2026-11-30 | HIP-3 share of Hyperliquid open interest | ▲ up | 2026-11-17 | 2.20 |
| 2026-11-30 | Lending share of fees | ▲ up | 2026-11-16 | 2.12 |
| 2026-11-30 | Tron share of stablecoin supply | ▲ up | 2026-11-10 | 2.14 |

*7 new this week.*

## Method

- Shares of stablecoin supply, DEX volume, fees and open interest by chain and category, computed daily.
- Signal: z-score of the 30-day change in share vs the previous 180 days ≥ 2 for 3 consecutive days.
- Backtested on three past rotations (memecoins 2024-25, perp DEXs 2025, stocks/commodities on Hyperliquid 2026): the signals caught 2 of 3, typically when the move was 25-50% done — **early detection, not prediction**.
- Data: DefiLlama, Hyperliquid API. Not financial advice.
