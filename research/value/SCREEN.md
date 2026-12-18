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
| 2026-12-10 | v1 (first try) | 0 | Robinhood's operating-margin filter took "10" as a ratio of 10 (1,000%), so nothing passed. A query bug, not a rule change. |
| 2026-12-10 | v1 | 15 (14 companies) | Same rules with operating margin ≥ 0.10. Results: [`screen_v1_2026-12-10.csv`](screen_v1_2026-12-10.csv). |

## v1 results (2026-12-10 close)

The 15 rows are 14 companies, since Fox has two share classes. The hand checks put them in three groups.

**Kept (5).**

| Stock | Price | Fwd P/E | Sales growth (latest qtr) | Off 52-wk high | Analyst mean target | What the check found |
|---|---|---|---|---|---|---|
| WDAY Workday | 166.35 | 12.9 | +11% | −27% | 204.55 (+23%) | Fell 9% on 11/25 after a soft Q4 subscription guide. GAAP net income fell 6%; the low P/E is on adjusted EPS, which leaves out large stock pay. |
| THC Tenet Healthcare | 278.40 | 14.6 | +19% | −8% | 309.62 (+11%) | Adjusted EPS +79%. GAAP EPS ($12.41) is inflated by a non-operating item, so the screen's 237% EPS growth overstates it. Raised its 2026 outlook. |
| ALSN Allison Transmission | 123.01 | 11.5 | +121% | −11% | 142.22 (+16%) | Most of the growth is the Dana off-highway purchase (closed 1/1/2026). The new unit earns thin margins so far (5% in Q3). Raised guidance. |
| GCT GigaCloud | 68.76 | 11.2 | +27% | −6% | none in Robinhood | Revenue up year on year in each of the last 4 quarters (Q3 +27%, net income +36%), no debt, $418M liquidity, buybacks. Short sellers alleged overstated revenue in 2023 and 2024; the company denied it. |
| ANF Abercrombie & Fitch | 178.24 | 12.1 | +11% | −8% | 189.64 (+6%) | EPS +62% includes a $0.40 one-time tariff refund; about +45% without it. Already up 156% from its May low. |

**Dropped (1 company): Fox (FOXA/FOX).** Its 22% growth came from the 2026 World Cup and record midterm political ads, which won't repeat in 2027.

**Cyclical (8), kept on the list but flagged.** DINO, OVV, RRC, INSW, STNG, TRMD, HAFN and LPG earn what oil, gas, refining or tanker rates allow. Their P/Es of 4–11 are on boom-year earnings, and cyclicals often look cheapest at the top of the cycle. The pre-registered drop rules don't cover this, so they aren't dropped, only labeled.

No probabilities of success are given. The analyst targets are other people's estimates, not a forecast from this screen.

## Screen v2: small caps, with live money (written 2026-12-18, before running)

The user asked on 2026-12-18: "Can you look at small market cap stocks that have potential upside and you can live trade with the money in the account". That is explicit permission for real orders in the agent's Robinhood account, which held $54.62 cash and no positions on 2026-12-18.

**Filters.** v1's rules are unchanged except three:
- market cap $300M–$2B (was $2B–$50B)
- 30-day average volume > 300,000 shares (was 500,000)
- price ≥ $3, so no penny stocks

**Checks.** The hand checks are the same as v1: one-off growth or cash flow, known red flags, and the cyclical label.

**Buy rules.**
1. Only "kept" names can be bought. Cyclicals (earnings set by oil, gas, refining, shipping or metal prices) and dropped names are not bought.
2. Rank the kept names by PEG, lowest first, and buy the top 3.
3. Split the cash equally, keeping about $1 back for price moves.
4. Use dollar-based (fractional) orders where Robinhood allows them; otherwise whole shares when one fits the budget. No margin, no options.
5. If fewer than 3 names survive, buy fewer. If none survive: NO TRADE.

**Exit rules.**
- Review each holding after its next quarterly report. Sell if it would no longer pass the screen, or if the check finds a red flag.
- Sell if a holding closes 30% or more below its buy price.
- Otherwise hold for up to 12 months, then re-run the screen.

These are screening rules, not proof of future returns. All of the $54.62 can be lost.

### v2 run log

| Date | Version | Stocks passing | Notes |
|---|---|---|---|
| 2026-12-18 | v2 | 1 | Ridgepost Capital (RPC). Run after the close on Friday 12/18. |
| 2026-12-18 | v2b (information only, no buys) | 4 | v2 without the 200-day trend test: ANIP, INOD, EZPW, RPC. Run to see what the trend test removed. Not used for buying, per the buy rules. |

**RPC: Ridgepost Capital** (renamed from P10, Inc. on 2026-02-11), a private-markets asset manager in Dallas. Kept; not cyclical.

| Item | Value |
|---|---|
| Price | $9.13 (12/18 close) |
| Market cap | $995M |
| Forward P/E | 7.8 |
| PEG | 0.46 |
| Price / free cash flow | 8.9 |
| Latest-quarter revenue growth | +17% |
| Latest-quarter EPS growth | +16% |
| Operating margin | 27% |
| Price vs 200-day average | +9.6% |
| 52-week range | $6.79–$11.47 |
| Dividend | $0.04 per quarter |

The hand check found:
- **Growth is real but partly bought.** Fee-paying assets under management rose 21% to $35.2B in Q3; it was 11% without the Stellus purchase. Fee-related earnings rose 19%.
- **The P/E rests on adjusted earnings.** GAAP P/E is 29; adjusted EPS leaves out amortization from acquisitions and stock pay.
- **No analyst targets** in Robinhood's data.
- **No red flags found** in a search for probes or lawsuits. That isn't proof there are none.
- **Buybacks:** 1.78M shares bought back in Q3 at about $8.36.

**Buy decision under the rules:** one name survived, so $53.62 of the $54.62 goes into RPC with a dollar-based market order. Robinhood's order check passed with no alerts and doesn't require app approval. Placed after Friday's close, the order would fill at Monday 12/21's open. The order waits for the user to confirm it.

| Ticker | v2b price | Fwd P/E | Sales growth | vs 200-day |
|---|---|---|---|---|
| ANIP | 75.08 | 7.1 | +28% | −1% |
| INOD | 33.50 | 13.9 | +53% | −43% |
| EZPW | 23.45 | 10.8 | +33% | −22% |
