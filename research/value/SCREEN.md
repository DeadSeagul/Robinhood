# Undervalued companies with room to run: screen v1

The user asked on 2026-12-10: "Let's move on to finding companies trading undervalue who have potential to take off".

These rules were written down before the ranked results were read. Any later change becomes a new version (v2, v3 …) and is logged below with its result count. A variant is never swapped in quietly because it gave a nicer list.

## What "undervalued with potential to take off" means here

A company passes when it is **cheap against its own earnings growth** (value), **growing now** (not just cheap), **profitable with real cash flow** (so it isn't a value trap kept alive by accounting), and **not in a long-term downtrend** (the price has started to agree).

Research basis: value and momentum each earned excess returns over long samples, and combining them worked better than either alone (Asness, Moskowitz & Pedersen, "Value and Momentum Everywhere", 2013). Requiring profitability and cash flow on top of cheapness cuts the worst value traps (Novy-Marx, "The Other Side of Value", 2013; Piotroski's F-score, 2000). None of this guarantees anything for any single stock.

## Screen v1 filters (Robinhood scanner, run on 2026-12-10 after the close)

| # | Test | Rule | Why |
|---|---|---|---|
| 1 | Asset type | stock (no ETFs) | |
| 2 | Size | market cap $2B–$50B | room to grow but still liquid; skips micro-caps |
| 3 | Liquidity | 30-day average volume > 500,000 shares | can be bought and sold at a fair spread |
| 4 | Cheap on next year's earnings | forward P/E between 1 and 15 | the S&P 500 typically trades near 20–22× |
| 5 | Cheap against growth | PEG between 0.01 and 1 | P/E below the growth rate |
| 6 | Real cash | price / free cash flow between 0 and 20 | positive free cash flow, at a ≥5% FCF yield |
| 7 | Growing sales | latest quarter's revenue up ≥ 10% year on year | |
| 8 | Growing earnings | latest quarter's EPS up ≥ 15% year on year | |
| 9 | Profitable business | operating margin ≥ 10% | |
| 10 | Trend agrees | last price above its 200-day average close | avoids catching a falling knife |

Known gaps:
- Banks and insurers usually have no operating margin in this data, so test 9 drops them. They need a different screen (price/book, return on equity).
- One-off gains can inflate quarterly EPS growth. Each finalist's last 8 quarters are checked by hand.
- Forward P/E rests on analyst estimates, which can be wrong or stale.

## Steps after the screen

1. Rank the passing stocks by PEG, lowest first.
2. For the top names, pull 8 quarters of revenue and net income (`get_financials`), analyst ratings and price targets (`get_equity_analyst_ratings`), and recent news. Drop any name whose growth is a one-off, whose cash flow comes from a one-time item, or that has a known red flag (fraud probe, going-concern doubt, pending dilution). Each drop is written down with its reason.
3. Report the survivors with the numbers behind each one. No probabilities of success or confidence percentages are given; the screen can't support them.

## Run log

| Date | Version | Stocks passing | Notes |
|---|---|---|---|
