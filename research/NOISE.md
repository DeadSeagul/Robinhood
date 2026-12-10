# Noise-area momentum: forward paper test (QQQ shares)

> **Stopped 2026-12-10.** The user: "Can we scrap this whole idea. Let's move on to finding companies trading undervalue who have potential to take off". Both daily scheduled tasks (8:50am and 1:17pm ET) were disabled that day, not deleted. Final real-time record: 18 trades, P&L −$2,113.58, balance $7,886.42; the go-live bar (total P&L > 0 after 20 trades) was failed. Noise test final: 7 days, 5 trades, +$78.16. The next project is in [`value/SCREEN.md`](value/SCREEN.md).

The user asked on 2026-12-02: "Find and try out a new strategy". This is that strategy's forward test.

- **Backtest:** [`history30/PREREG5.md`](history30/PREREG5.md), [`history30/results5.md`](history30/results5.md), and part 5 of [`HISTORY30.md`](HISTORY30.md).
- **PAPER ONLY.** Nothing here places, changes or cancels a real order. Real money needs the user's explicit go-ahead.
- The QQQ options ORB routine ([`REALTIME.md`](REALTIME.md)) is unchanged and runs alongside it.

## Rules (exactly the backtest's, no changes)

- **Bands:** at each decision time T, compute σ(T), the average |close at T / 9:30 open − 1| over the previous 14 sessions.
  - Upper = max(today's open, yesterday's close) × (1 + σ).
  - Lower = min(today's open, yesterday's close) × (1 − σ).
- **Decision times:** 10:00, 10:30 … 15:30 ET. The price P is the close of the 5-minute bar ending at T. VWAP is cumulative from 9:30.
- **Position at each decision time:**
  - long if P > Upper and P > VWAP;
  - short if P < Lower and P < VWAP;
  - otherwise flat.
- **End of day:** flat at 16:00.
- **Paper account:**
  - $10,000 starting 2026-12-02, 1x: shares = equity ÷ today's 9:30 open.
  - Fills at the live price about 20 seconds after T.
  - $0.01 a share each side.
  - The backtest's P is logged next to each fill, so the cost of trading it live is measured, not assumed.
- **Shares, not options.** The edge is a few basis points a day. A next-day option's spread and time decay would eat it.

## The routine (Monday to Friday; this strategy has no Friday exclusion)

1. **Start.** During the morning task, after the ORB wait is launched, run:

   ```
   python3 -I research/noise_paper.py run
   ```

   Run it with Bash `run_in_background` and a timeout of 7,200,000 ms. It sleeps until each decision time, decides, and logs to `noise_paper.csv`. It exits on its own after 110 minutes, so it stays inside the 2-hour background limit.
2. **Relaunch.** When it prints `state=window_done next=HH:MM`, commit and push, then run the same command again. Repeat until it prints `state=day_done`, which comes after the 16:00 close. That's about 4 windows a day.
   - A decision time more than 5 minutes late is logged as missed, never filled late.
   - The rules have no memory, so a missed time only skips that decision.
3. **Notify.** Send a push note only when a position opens, flips or closes, and once with the day's result after 16:00. Commit and push after each window.
4. **Report.** `python3 -I research/noise_paper.py report` is included in the 1:17pm summary and in the end-of-day note.

## What the forward test can and can't show (pre-registered 2026-12-02)

- **Purpose:** check that the live version matches the backtest, and track paper P&L. It is not proof.
  - The backtest's mean is about +4 bp a day with a daily spread of about 55 bp.
  - So 3 months of results can't tell a real edge from luck. The 1-standard-deviation band over 60 days is about ±4%.
- **Checks after 60 trading days:**
  - **(a) Mechanics:** decisions recomputed later from Alpaca bars agree with the live ones on at least 95% of decision times.
  - **(b) Fills:** the average live fill minus the backtest price, against the trade's side, costs less than 2 bp.
  - **(c) P&L:** total paper P&L is above 0.
- **Outcome:** if (a) or (b) fails, the backtest doesn't describe what we can actually trade, and it stops. Passing all three only earns a conversation about real money. Then the account rules below matter.

## Account limits to settle before any real money

- **Margin account under $25,000:** the pattern-day-trader rule allows only 3 day trades in 5 business days. This strategy trades about 0.85 times a day.
- **Cash account:** no pattern-day-trader limit, but no shorting, so it would be long-only. In the backtest the long leg alone made +2.3 bp a day (t = +3.4). Trades also have to use settled cash.
