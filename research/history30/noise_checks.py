"""Part 5 after-the-fact checks on the noise-area momentum (not pre-registered; they test how fragile the result is).

Usage: python3 -I research/history30/noise_checks.py <SYMBOL> <5min csv> [<more 5min csv> ...]

Checks, all at 1x with $0.01/share/side unless named:
  1. Slower fills: decide at T, fill at the close of the NEXT 5-minute bar (a 5-minute delay), exits too.
  2. Higher costs: 2 bp of price per side (part 3's cost), and $0.02/share per side.
  3. Long-only and short-only legs.
  4. Lumpiness: the mean without the best 1% of days.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("noise_momentum", Path(__file__).with_name("noise_momentum.py"))
nm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nm)


def next_bar_prices(g):
    """Close of the bar starting at T (the fill 5 minutes after the decision). NaN if missing."""
    hhmm = g.index.strftime("%H:%M")
    return {t: (g.close.iat[np.flatnonzero(hhmm == t)[0]] if (hhmm == t).any() else np.nan) for t in nm.DECISIONS}


def delayed_day(row, fills):
    hi_anchor, lo_anchor = max(row["open"], row["prev_last"]), min(row["open"], row["prev_last"])
    pos, entry, trades = 0, None, []
    for t in nm.DECISIONS:
        p, v, s = row[f"p{t}"], row[f"v{t}"], row[f"s{t}"]
        if np.isnan(p):
            break
        fill = fills[t] if not np.isnan(fills[t]) else row["last"]
        want = 0 if np.isnan(s) else (1 if (p > hi_anchor * (1 + s) and p > v) else
                                      (-1 if (p < lo_anchor * (1 - s) and p < v) else 0))
        if want != pos:
            if pos != 0:
                trades.append((pos, entry, fill))
            pos, entry = want, (fill if want != 0 else None)
    if pos != 0:
        trades.append((pos, entry, row["last"]))
    return trades


def line(name, r):
    s = nm.stats(r)
    return (f"| {name} | {s['mean_bp']:+.2f} | {s['t']:+.2f} | {100*s['growth_yr']:+.1f}% | {s['sharpe']:+.2f} | "
            f"{100*s['max_dd']:.0f}% |")


def main():
    sym, paths = sys.argv[1], sys.argv[2:]
    days = nm.load(paths)
    f = nm.build(days)
    base = nm.simulate(f)
    r = base.gross - nm.COST_PRIMARY * base.per_share_sides
    rows = []
    for d, row in f.loc[base.index].iterrows():
        tr = delayed_day(row, next_bar_prices(days[d]))
        rows.append({"date": d, "gross": sum(sd * (x - e) for sd, e, x in tr) / row["open"],
                     "sides": 2 * len(tr) / row["open"]})
    dl = pd.DataFrame(rows).set_index("date")
    r_delay = dl.gross - nm.COST_PRIMARY * dl.sides
    # cost in bp of price: each side costs 2 bp of the traded notional; per-share sides / open * price ~ sides count
    sides_count = base.per_share_sides * f.loc[base.index, "open"]
    r_2bp = base.gross - 0.0002 * sides_count
    r_2c = base.gross - 0.02 * base.per_share_sides
    # long-only / short-only legs: rebuild per day
    legs = {1: [], -1: []}
    for d, row in f.loc[base.index].iterrows():
        tr = nm.day_trades(row)
        for side in (1, -1):
            t2 = [x for x in tr if x[0] == side]
            legs[side].append((sum(side * (x - e) for _, e, x in t2) - nm.COST_PRIMARY * 2 * len(t2)) / row["open"])
    r_long = pd.Series(legs[1], index=base.index)
    r_short = pd.Series(legs[-1], index=base.index)
    cut = r.quantile(0.99)
    print(f"## {sym}: after-the-fact checks (1x)\n")
    print("| Check | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop |\n|---|---|---|---|---|---|")
    print(line("Base: fill at the decision price, $0.01/sh/side", r))
    print(line("Fill 5 minutes later (next bar's close), $0.01/sh/side", r_delay))
    print(line("Costs 2 bp of price per side", r_2bp))
    print(line("Costs $0.02/sh per side", r_2c))
    print(line("Long trades only", r_long))
    print(line("Short trades only", r_short))
    print(line(f"Without the best 1% of days (above {1e4*cut:.0f} bp)", r[r <= cut]))
    post = r.index >= nm.POST_PUB
    print(line("Post-publication, 5-minute-late fills", r_delay[post]))


if __name__ == "__main__":
    main()
