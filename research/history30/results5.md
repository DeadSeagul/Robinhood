# Part 5 results: noise-area intraday momentum (every table, nothing dropped)

Rules and bar: [PREREG5.md](PREREG5.md) (commit b673922, before any code). Code: [noise_momentum.py](noise_momentum.py), checks: [noise_checks.py](noise_checks.py). Data: Alpaca 5-minute SIP bars 2016-01-04 → 2026-12-01. 1 bp = 0.01%.

### QQQ: 2016-01-19 -> 2026-12-01, 2744 sessions loaded, 2734 traded-eligible days

Trades: 2334 (0.85 a day; long 1221, short 1113); days with no trade: 41%

| Variant | Days | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop | Winning trade days | Beta |
|---|---|---|---|---|---|---|---|---|
| A, 1x, primary costs ($0.01/sh/side) — judged | 2734 | +4.32 | +4.15 | +11.1% | +1.26 | -10% | 44% | -0.01 |
| A, 1x, paper costs ($0.0045/sh/side) | 2734 | +4.71 | +4.53 | +12.2% | +1.38 | -10% | 45% | -0.01 |
| A, 1x, no costs | 2734 | +5.03 | +4.85 | +13.1% | +1.47 | -10% | 46% | -0.01 |
| B, vol-target 2%/day cap 4x, primary costs | 2729 | +7.33 | +4.17 | +19.0% | +1.27 | -27% | 44% | -0.05 |
| Buy and hold (close to close) | 2734 | +7.94 | +2.93 | +19.1% | +0.89 | -36% | 56% |  |

**Splits, A with primary costs:**

| Variant | Days | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop | Winning trade days | Beta |
|---|---|---|---|---|---|---|---|---|
| 2016-01 -> 2021-06 | 1373 | +3.39 | +2.38 | +8.5% | +1.02 | -10% | 41% | -0.03 |
| 2021-07 -> 2026-12 | 1361 | +5.25 | +3.47 | +13.7% | +1.49 | -7% | 48% | +0.01 |
| Post-publication 2024-05 -> 2026-12 | 649 | +4.56 | +2.00 | +11.7% | +1.25 | -7% | 47% | -0.01 |

**Year by year, A with primary costs:**

| Year | Mean/day (bp) | t | Return | Buy and hold |
|---|---|---|---|---|
| 2016 | -2.29 | -0.89 | -5.6% | +17.5% |
| 2017 | +1.53 | +0.84 | +3.8% | +31.4% |
| 2018 | +12.11 | +2.70 | +34.7% | -1.0% |
| 2019 | +0.92 | +0.43 | +2.2% | +37.8% |
| 2020 | +3.26 | +0.71 | +7.9% | +47.5% |
| 2021 | +4.30 | +1.61 | +11.2% | +26.8% |
| 2022 | +7.30 | +1.54 | +19.3% | -33.0% |
| 2023 | +6.35 | +2.52 | +17.0% | +53.7% |
| 2024 | +5.12 | +1.98 | +13.5% | +24.8% |
| 2025 | +3.75 | +0.84 | +9.2% | +20.2% |
| 2026 | +4.94 | +1.46 | +11.7% | +9.1% |

Daily results written to qqq_noise_daily.csv

### SPY: 2016-01-19 -> 2026-12-01, 2744 sessions loaded, 2734 traded-eligible days

Trades: 2439 (0.89 a day; long 1276, short 1163); days with no trade: 40%

| Variant | Days | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop | Winning trade days | Beta |
|---|---|---|---|---|---|---|---|---|
| A, 1x, primary costs ($0.01/sh/side) — judged | 2734 | +1.98 | +2.46 | +4.9% | +0.75 | -12% | 43% | -0.02 |
| A, 1x, paper costs ($0.0045/sh/side) | 2734 | +2.26 | +2.81 | +5.6% | +0.85 | -12% | 44% | -0.02 |
| A, 1x, no costs | 2734 | +2.49 | +3.10 | +6.2% | +0.94 | -12% | 44% | -0.02 |
| B, vol-target 2%/day cap 4x, primary costs | 2729 | +5.24 | +3.00 | +12.9% | +0.91 | -29% | 43% | -0.07 |
| Buy and hold (close to close) | 2734 | +5.65 | +2.62 | +13.5% | +0.80 | -34% | 55% |  |

**Splits, A with primary costs:**

| Variant | Days | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop | Winning trade days | Beta |
|---|---|---|---|---|---|---|---|---|
| 2016-01 -> 2021-06 | 1373 | +1.14 | +0.99 | +2.7% | +0.42 | -12% | 40% | -0.02 |
| 2021-07 -> 2026-12 | 1361 | +2.82 | +2.53 | +7.1% | +1.09 | -10% | 47% | -0.01 |
| Post-publication 2024-05 -> 2026-12 | 649 | +0.75 | +0.49 | +1.7% | +0.31 | -10% | 43% | -0.04 |

**Year by year, A with primary costs:**

| Year | Mean/day (bp) | t | Return | Buy and hold |
|---|---|---|---|---|
| 2016 | -2.68 | -1.21 | -6.4% | +19.0% |
| 2017 | -1.40 | -1.18 | -3.5% | +19.4% |
| 2018 | +8.18 | +2.36 | +22.3% | -6.3% |
| 2019 | +0.02 | +0.01 | -0.0% | +28.7% |
| 2020 | +0.18 | +0.04 | -0.1% | +16.1% |
| 2021 | +3.70 | +1.93 | +9.7% | +27.0% |
| 2022 | +5.81 | +1.51 | +15.2% | -19.5% |
| 2023 | +4.37 | +2.23 | +11.4% | +24.3% |
| 2024 | +1.98 | +1.01 | +5.0% | +23.3% |
| 2025 | +0.48 | +0.18 | +1.0% | +16.4% |
| 2026 | +0.89 | +0.35 | +1.9% | +8.4% |

Daily results written to spy_noise_daily.csv

## After-the-fact checks (not pre-registered; how fragile is it?)

### QQQ: after-the-fact checks (1x)

| Check | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop |
|---|---|---|---|---|---|
| Base: fill at the decision price, $0.01/sh/side | +4.32 | +4.15 | +11.1% | +1.26 | -10% |
| Fill 5 minutes later (next bar's close), $0.01/sh/side | +3.38 | +3.35 | +8.5% | +1.02 | -11% |
| Costs 2 bp of price per side | +1.62 | +1.55 | +3.8% | +0.47 | -15% |
| Costs $0.02/sh per side | +3.60 | +3.46 | +9.1% | +1.05 | -13% |
| Long trades only | +2.33 | +3.38 | +5.9% | +1.03 | -5% |
| Short trades only | +1.98 | +2.52 | +4.9% | +0.77 | -7% |
| Without the best 1% of days (above 193 bp) | +1.39 | +1.63 | +3.3% | +0.50 | -13% |
| Post-publication, 5-minute-late fills | +3.50 | +1.58 | +8.8% | +0.99 | -9% |

### SPY: after-the-fact checks (1x)

| Check | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop |
|---|---|---|---|---|---|
| Base: fill at the decision price, $0.01/sh/side | +1.98 | +2.46 | +4.9% | +0.75 | -12% |
| Fill 5 minutes later (next bar's close), $0.01/sh/side | +1.51 | +1.91 | +3.7% | +0.58 | -10% |
| Costs 2 bp of price per side | -1.08 | -1.33 | -2.9% | -0.40 | -31% |
| Costs $0.02/sh per side | +1.47 | +1.83 | +3.5% | +0.55 | -13% |
| Long trades only | +1.20 | +2.46 | +3.0% | +0.75 | -5% |
| Short trades only | +0.78 | +1.22 | +1.8% | +0.37 | -11% |
| Without the best 1% of days (above 157 bp) | -0.33 | -0.48 | -1.0% | -0.15 | -21% |
| Post-publication, 5-minute-late fills | +0.17 | +0.12 | +0.3% | +0.08 | -9% |
