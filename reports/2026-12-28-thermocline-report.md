# Thermocline Report #002 — 2026-12-28

*What is accelerating in on-chain liquidity this week. Early detection, not prediction.*

## Editor's take

<!-- EDITOR: 3-5 sentences on what matters this week. -->

## Signals this week

A **signal** fires when the 30-day change of a share sits 2+ standard deviations above its own last 180 days for 3 days in a row (**cooling** = the same, downwards). *Watch* = z beyond ±1.5, not yet a signal. *Now* = 7-day share; the tables below use 30-day windows, so the two can point in different directions.

| Status | Metric | Now | Δ 30d | z | Last fired |
|---|---|---|---|---|---|
| ▲ signal | Ink share of DEX volume | 0.57% | +0.49pp | +4.5 | 2026-12-26 |
| ▲ signal | NFT Marketplace share of fees | 3.07% | +1.22pp | +3.9 | 2026-12-27 |
| ▲ signal | Ethereum share of stablecoin supply | 46.84% | +1.22pp | +3.0 | 2026-12-21 |
| ▼ cooling | Tron share of stablecoin supply | 32.30% | -0.69pp | -2.9 | 2026-12-23 |
| ▲ signal | Stellar share of stablecoin supply | 0.22% | +0.07pp | +2.5 | 2026-12-26 |
| ▲ signal | Base share of stablecoin supply | 1.85% | +0.13pp | +2.5 | 2026-12-28 |
| ↗ watch | Bridge share of DEX volume | 2.76% | +0.87pp | +2.0 | 2026-12-05 |
| ↗ watch | Avalanche share of stablecoin supply | 0.34% | +0.04pp | +1.8 | 2026-12-13 |
| ↘ watch | Polygon share of stablecoin supply | 1.07% | -0.13pp | -1.6 | 2026-08-12 |

![Thermocline radar](2026-12-28-radar.png)

## 1. Fuel — stablecoin flows

Total stablecoin supply: **$281.6B** (+$82.6M in 7 days, -$1.5B in 30 days).

| Chain | Supply | Δ 7d | Δ 30d | Share | Share z |
|---|---|---|---|---|---|
| Ethereum | $132.2B | +$343.9M | +$2.7B | 46.96% | +3.0 |
| Tron | $90.8B | -$114.3M | -$2.4B | 32.25% | -2.9 |
| Arbitrum | $3.0B | -$172.0M | -$1.0B | 1.07% | -1.4 |
| Solana | $12.7B | -$119.2M | -$653.7M | 4.52% | -0.7 |
| Polygon | $2.9B | -$288.1M | -$495.9M | 1.03% | -1.6 |
| Plasma | $752.5M | -$38.6M | -$356.5M | 0.27% | -1.3 |
| Base | $5.2B | +$53.0M | +$340.7M | 1.85% | +2.5 |
| Ink | $743.0M | -$13.5M | +$312.3M | 0.26% | +1.2 |
| Tempo | $1.1B | +$6.3M | +$290.7M | 0.39% | +0.8 |
| Aptos | $687.5M | +$23.1M | -$287.6M | 0.24% | -1.4 |

*Top 10 chains by size of the 30-day move. A chain can gain share while losing dollars when the total shrinks.*

## 2. Momentum — where volume and fees are rotating

**DEX volume by chain** (30 days)

| Chain | Volume 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Ethereum | $44.0B | 20.9% | +0.06pp | +0.1 |
| Solana | $36.5B | 17.3% | -0.93pp | +1.2 |
| Base | $31.2B | 14.8% | +1.84pp | +0.5 |
| BSC | $21.6B | 10.3% | -0.64pp | +0.0 |
| Robinhood Chain | $9.0B | 4.3% | -2.79pp | -0.7 |
| Hyperliquid L1 | $8.3B | 3.9% | +0.40pp | -0.1 |
| Arbitrum | $4.9B | 2.3% | +0.01pp | +1.4 |
| Polygon | $4.2B | 2.0% | -0.06pp | -0.4 |

**DEX volume by category**

| Category | Volume 30d | Share | vs prior 30d |
|---|---|---|---|
| Dexs | $171.4B | 81.3% | -2.86pp |
| Prediction Market | $27.6B | 13.1% | +2.02pp |
| Bridge | $5.0B | 2.4% | +0.64pp |
| Launchpad | $3.0B | 1.4% | -0.12pp |
| Yield | $971.3M | 0.5% | +0.12pp |
| Crypto Card Issuer | $715.4M | 0.3% | +0.05pp |
| RWA | $503.2M | 0.2% | +0.00pp |
| DEX Aggregator | $493.3M | 0.2% | -0.04pp |

Memecoin rails (launchpads + trading apps): **1.72%** of DEX volume (+0.06pp in 30 days, z -0.1).

**Fees by category** (30 days)

| Category | Fees 30d | Share | vs prior 30d | z |
|---|---|---|---|---|
| Stablecoin Issuer | $741.6M | 38.2% | +2.19pp | +0.7 |
| Derivatives | $163.4M | 8.4% | -0.26pp | -0.5 |
| Dexs | $159.1M | 8.2% | -1.60pp | -0.2 |
| Lending | $156.9M | 8.1% | +1.61pp | -0.7 |
| Prediction Market | $149.9M | 7.7% | +0.39pp | -0.5 |
| Liquid Staking | $94.6M | 4.9% | -1.35pp | -0.3 |
| RWA | $75.5M | 3.9% | -0.02pp | -0.3 |
| Launchpad | $54.9M | 2.8% | -0.37pp | -0.1 |
| Staking Pool | $52.8M | 2.7% | -0.20pp | +1.4 |
| NFT Marketplace | $40.4M | 2.1% | +0.23pp | +3.9 |

## 3. Inside Hyperliquid — crypto vs stocks and commodities (HIP-3)

- HIP-3 share of Hyperliquid open interest: **29.6%** (+0.73pp in 30 days, z -0.1)
- HIP-3 (stocks, commodities) share of Hyperliquid fees: **6.0%** (-5.65pp in 30 days, z -0.9)
- Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3): **39.6%** (+2.75pp in 30 days, z +1.1)

Open interest (DefiLlama): Hyperliquid crypto perps $5.6B, HIP-3 markets $2.4B; all on-chain perp venues excluding HIP-3 $13.4B.

**Live snapshot of Hyperliquid perp dexes** (Hyperliquid API; open interest = contracts × mark price, so it differs from DefiLlama's figures)

| Dex | Markets | Open interest | 24h volume | Most traded |
|---|---|---|---|---|
| Hyperliquid crypto (`main`) | 177 | $6.4B | $4.6B | BTC, ETH, ZEC |
| XYZ (`xyz`) | 147 | $4.6B | $2.0B | XYZ100, SP500, ANT |
| EntropyIO (`io`) | 33 | $77.1M | $41.4M | NVDA, SNDK, ANTH |
| Paragon (`para`) | 34 | $10.3M | $4.6M | UNITREE, LRCX, ANTH |

**New since 2026-11-30:** markets: xyz:ACN, xyz:ADVANTEST, xyz:AMEC, xyz:ANDURIL, xyz:APP, xyz:COHR, xyz:IBIDEN, xyz:KALSHI, xyz:KRAKEN, xyz:KRE, xyz:MELI, xyz:NU, xyz:OPENAI, xyz:POLY, xyz:RAMP, xyz:RBLX, xyz:SMCI, xyz:SNOW, xyz:STRIPE, xyz:STX, xyz:TENCENT, xyz:U, xyz:WULF, io:AMD, io:ANDURIL, io:BA, io:KLSH, io:KRAK, io:LMT, io:MSFT; delisted: PNUT, APEX, xyz:OURA, para:ANSEM, mkts:BVIV

**Most crowded positioning** (largest funding, markets with ≥ $5M open interest)

| Market | Funding (annualised) | Who pays | Open interest |
|---|---|---|---|
| xyz:KORU | -1640% | shorts | $26.2M |
| xyz:CXMT | 451% | longs | $8.1M |
| xyz:KIOXIA | 435% | longs | $7.9M |
| xyz:SKHX | 354% | longs | $193.6M |
| xyz:SOXS | -345% | shorts | $10.1M |
| xyz:SMSN | 302% | longs | $60.1M |

## Signal log (public track record)

Every signal is logged the first time it is reported. In 12 weeks we will check which ones led to a real rotation.

| Logged | Metric | Direction | Fired on | z |
|---|---|---|---|---|
| 2026-12-28 | Base share of stablecoin supply | ▲ up | 2026-12-28 | 2.50 |
| 2026-12-28 | NFT Marketplace share of fees | ▲ up | 2026-12-27 | 3.70 |
| 2026-12-28 | Stellar share of stablecoin supply | ▲ up | 2026-12-26 | 2.31 |
| 2026-12-28 | Ink share of DEX volume | ▲ up | 2026-12-26 | 3.19 |
| 2026-12-28 | Tron share of stablecoin supply | ▼ down | 2026-12-23 | -2.61 |
| 2026-12-28 | Ethereum share of stablecoin supply | ▲ up | 2026-12-21 | 2.45 |
| 2026-11-30 | Tron share of DEX volume | ▼ down | 2026-11-30 | -3.36 |
| 2026-11-30 | Ink share of DEX volume | ▲ up | 2026-11-27 | 2.72 |
| 2026-11-30 | Aptos share of stablecoin supply | ▲ up | 2026-11-26 | 2.30 |
| 2026-11-30 | Ethereum share of stablecoin supply | ▼ down | 2026-11-25 | -2.24 |
| 2026-11-30 | Sui share of stablecoin supply | ▲ up | 2026-11-23 | 2.77 |
| 2026-11-30 | Ink share of stablecoin supply | ▲ up | 2026-11-19 | 3.91 |
| 2026-11-30 | HIP-3 share of Hyperliquid open interest | ▲ up | 2026-11-17 | 2.20 |
| 2026-11-30 | Lending share of fees | ▲ up | 2026-11-16 | 2.12 |
| 2026-11-30 | Tron share of stablecoin supply | ▲ up | 2026-11-10 | 2.14 |

*6 new this week.*

## Method

- Shares of stablecoin supply, DEX volume, fees and open interest by chain and category, computed daily.
- Signal: z-score of the 30-day change in share vs the previous 180 days ≥ 2 for 3 consecutive days.
- Backtested on three past rotations (memecoins 2024-25, perp DEXs 2025, stocks/commodities on Hyperliquid 2026): the signals caught 2 of 3, typically when the move was 25-50% done — **early detection, not prediction**.
- Data: DefiLlama, Hyperliquid API. Not financial advice.
