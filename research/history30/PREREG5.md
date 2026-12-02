# Part 5: a new strategy, the "noise area" intraday momentum. Fixed before running

Written 2026-12-02, before any code for this test existed and before any result was seen. The user asked: "Find and try out a new strategy".
The user's rules still hold: paper only, no searching across settings, every test reported, and a pass here is a screening result, not proof.

## Why this strategy

- It is new to us. Parts 3 and 4 tested 14 + 22 rules, but not this one.
- It is published with fully mechanical rules: Zarattini, Aziz & Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)" (2024).
  - The rules below are taken from the paper's section 3. I read the PDF text directly.
  - The paper reports, on SPY 2007–2024 with 1-minute data:
    - the fixed-size version: 9.7% a year, Sharpe 1.24;
    - with volatility-targeted sizing: 19.6% a year, Sharpe 1.33.
- **Known before running (from independent replications found today):**
  - Two out-of-sample tests on SPY after the paper (May 2024 → March 2026) found the edge much weaker. One reports Sharpe 0.39; the other reports a Sharpe near 0 in the last two years.
  - Nobody I found has tested it on QQQ.
  - So the prior is skeptical: QQQ is new ground, and the post-publication window is the honest test.

## Rules (the paper's final model, "current band + VWAP")

All times are New York time, regular hours only.

- **Noise area.** For each decision time T and each of the previous 14 sessions, compute the move |close at T / 9:30 open − 1|. σ(T) is the average of those 14 values.
  - "Close at T" is the close of the 5-minute bar that ends at T.
  - Sessions that lack time T (half days) are skipped. σ needs at least 10 of the 14 sessions.
- **Bands.** Upper = max(today's 9:30 open, yesterday's last close) × (1 + σ(T)). Lower = min(today's 9:30 open, yesterday's last close) × (1 − σ(T)).
  - Volatility multiplier = 1, as in the paper's base case. The paper's figure 9 sweeps other multipliers; we use none of them.
- **VWAP.** Cumulative (typical price × volume) / cumulative volume from the 9:30 bar through the bar ending at T. Typical price is (high + low + close) / 3. Regular-hours bars only.
- **Decision times:** 10:00, 10:30, … 15:30 (12 a day). Nothing happens between them.
- **Position at each decision time, using the price P at T:**
  - long if P > Upper and P > VWAP;
  - short if P < Lower and P < VWAP;
  - otherwise flat.
  - This is the paper's entry rule, with its trailing stop of max(Upper, VWAP) for longs and min(Lower, VWAP) for shorts, also checked only at decision times. A change from long to short is a close plus a new entry.
- **End of day:** any position closes at the 16:00 close (the close of the 15:55 bar, or of the last bar on a half day).
- **Fills:** at P, the close of the bar ending at T, plus costs. The paper's own live test measured fills against that minute's open.
- **Sizing:**
  - **A (primary):** 100% of equity, 1x. Shares = equity / 9:30 open.
  - **B (reported, not judged):** the paper's volatility target. Exposure = min(4, 2% / σ_daily), where σ_daily is the standard deviation (ddof 1) of the last 14 daily close-to-close returns.

## Data

- Alpaca 5-minute SIP bars, `adjustment=raw`, QQQ and SPY.
- Period: 2016-01-04 → 2026-11-18, the files used in parts 2–4, plus 2026-11-19 → 2026-12-01 fetched today with the same script.
- Sessions without a 9:30 bar or with fewer than 40 regular-hours bars are dropped, as before. Bars with zero volume are kept; VWAP uses whatever volume exists.
- The first 14 sessions are used only to build σ.

## Costs

- **Primary:** $0.01 per share on each side, as in part 4. That's about 2x the paper's own $0.0035 commission plus $0.001 slippage.
- **Reported, not judged:** the paper's $0.0045 per share per side, and zero cost.

## Measures and the bar

- **Unit:** the strategy's daily return on equity, with no-trade days counted as 0.
- **Reported:**
  - mean daily return and its t;
  - growth per year, compounded;
  - Sharpe (annualized with √252);
  - worst drawdown;
  - share of trading days that made money;
  - trades per day;
  - beta to buy-and-hold over the same period.
- **Splits:**
  - halves 2016-01 → 2021-06 and 2021-07 → 2026-12;
  - the post-publication window 2024-05-01 → 2026-12-01;
  - year by year.
- **Tests judged:** 2.
  - **T1:** QQQ, sizing A, primary costs.
  - **T2:** SPY, sizing A, primary costs. This is a replication check of the paper on our data.
- **The bar for "worth trying with real money":** T1 has **t ≥ 2.24 after costs** (the 5% level corrected for 2 tests). Its mean must also be positive in **both halves** and in the **post-publication window**.
- If T1 fails, the answer is that this strategy shows no edge on QQQ that beats luck. It doesn't go live.
- If T1 passes, the next step is forward paper trading with exactly these rules. Nothing goes live without the user's explicit go-ahead.

## Not done

- No other lookbacks, multipliers, decision intervals, stops or filters.
- No options version in the backtest. The strategy can flip and hold for hours, and next-day options' spread plus time decay would swamp a per-trade edge of a few basis points. Shares are the honest wrapper.
- No re-runs with other settings after seeing results. Any bug found after the first run is fixed, and the fix and both results are written down.
