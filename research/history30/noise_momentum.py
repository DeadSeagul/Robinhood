"""Part 5: the "noise area" intraday momentum (Zarattini, Aziz & Barbon 2024) on QQQ and SPY. Rules: PREREG5.md.

Usage: python3 -I research/history30/noise_momentum.py <SYMBOL> <5min csv> [<more 5min csv> ...]
Prints the result tables as markdown and writes <symbol>_noise_daily.csv next to this file.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DECISIONS = [f"{h:02d}:{m:02d}" for h in range(10, 16) for m in (0, 30)]  # 10:00 .. 15:30
LOOKBACK, MIN_DAYS = 14, 10
COST_PRIMARY, COST_PAPER = 0.01, 0.0045  # $ per share per side
VOL_TARGET, MAX_LEV = 0.02, 4.0
HALF_SPLIT = pd.Timestamp("2021-07-01")
POST_PUB = pd.Timestamp("2024-05-01")


def load(paths):
    df = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
    idx = pd.to_datetime(df.t, utc=True).dt.tz_convert("America/New_York")
    b = pd.DataFrame({"open": df.o.values, "high": df.h.values, "low": df.l.values,
                      "close": df.c.values, "volume": df.v.values}, index=pd.DatetimeIndex(idx)).sort_index()
    b = b[~b.index.duplicated()].between_time("09:30", "15:55")
    days = {}
    for d, g in b.groupby(b.index.date):
        if len(g) >= 40 and g.index[0].strftime("%H:%M") == "09:30":
            days[pd.Timestamp(d)] = g
    return dict(sorted(days.items()))


def session_features(g):
    """Per session: 9:30 open, last close, and at each decision time T the price (close of the bar ending at T),
    the cumulative VWAP through that bar, and the move |P / open - 1|. Times the session doesn't reach are NaN."""
    hhmm = g.index.strftime("%H:%M")
    tp = (g.high + g.low + g.close) / 3
    cv = g.volume.cumsum().to_numpy()
    cpv = (tp * g.volume).cumsum().to_numpy()
    op = g.open.iat[0]
    price, vwap = {}, {}
    for t in DECISIONS:
        bar_start = (pd.Timestamp("2000-01-01 " + t) - pd.Timedelta(minutes=5)).strftime("%H:%M")
        m = np.flatnonzero(hhmm == bar_start)
        if len(m):
            i = m[0]
            price[t] = g.close.iat[i]
            vwap[t] = cpv[i] / cv[i] if cv[i] > 0 else g.close.iat[i]
        else:
            price[t] = vwap[t] = np.nan
    return op, g.close.iat[-1], price, vwap


def build(days):
    dates = list(days)
    rows = []
    for d in dates:
        op, last, price, vwap = session_features(days[d])
        rows.append({"date": d, "open": op, "last": last,
                     **{f"p{t}": price[t] for t in DECISIONS}, **{f"v{t}": vwap[t] for t in DECISIONS}})
    f = pd.DataFrame(rows).set_index("date")
    for t in DECISIONS:
        move = (f[f"p{t}"] / f["open"] - 1).abs()
        # sigma for day t uses only the previous 14 sessions (shift(1)); half days without time T are skipped
        f[f"s{t}"] = move.shift(1).rolling(LOOKBACK, min_periods=MIN_DAYS).mean()
    f["prev_last"] = f["last"].shift(1)
    ret = f["last"].pct_change()
    f["sd14"] = ret.shift(1).rolling(LOOKBACK).std(ddof=1)  # daily vol known before today's open
    f["bh"] = ret  # buy-and-hold close-to-close, for beta
    return f


def bands(open_, prev_last, sigma):
    """Upper and lower noise-area bands for one decision time (gap-adjusted, volatility multiplier 1)."""
    return max(open_, prev_last) * (1 + sigma), min(open_, prev_last) * (1 - sigma)


def position_at(price, vwap, upper, lower):
    """+1 above the upper band and VWAP, -1 below the lower band and VWAP, else 0."""
    if np.isnan(upper) or np.isnan(lower):
        return 0
    return 1 if (price > upper and price > vwap) else (-1 if (price < lower and price < vwap) else 0)


def day_trades(row):
    """Return the list of (side, entry_price, exit_price) for one session."""
    pos, entry, trades = 0, None, []
    for t in DECISIONS:
        p, v, s = row[f"p{t}"], row[f"v{t}"], row[f"s{t}"]
        if np.isnan(p):
            break  # half day: no more decision times
        want = position_at(p, v, *bands(row["open"], row["prev_last"], s))
        if want != pos:
            if pos != 0:
                trades.append((pos, entry, p))
            pos, entry = want, (p if want != 0 else None)
    if pos != 0:
        trades.append((pos, entry, row["last"]))
    return trades


def simulate(f):
    """Daily returns per $1 of equity at 1x, before costs, plus the per-share cost load."""
    out = []
    for d, row in f.iterrows():
        if np.isnan(row["prev_last"]) or np.isnan(row[f"s{DECISIONS[0]}"]):
            continue
        tr = day_trades(row)
        gross = sum(side * (x - e) for side, e, x in tr) / row["open"]
        sides = 2 * len(tr)
        out.append({"date": d, "gross": gross, "per_share_sides": sides / row["open"], "trades": len(tr),
                    "long": sum(1 for s, _, _ in tr if s == 1), "short": sum(1 for s, _, _ in tr if s == -1),
                    "lev_b": min(MAX_LEV, VOL_TARGET / row["sd14"]) if row["sd14"] > 0 else np.nan,
                    "bh": row["bh"]})
    return pd.DataFrame(out).set_index("date")


def stats(r, bh=None):
    r = r.dropna()
    n = len(r)
    mean, sd = r.mean(), r.std(ddof=1)
    eq = (1 + r).cumprod()
    years = n / 252
    traded = r[r != 0]
    res = {"days": n, "mean_bp": 1e4 * mean, "t": mean / sd * np.sqrt(n) if sd > 0 else np.nan,
           "growth_yr": eq.iat[-1] ** (1 / years) - 1 if n else np.nan,
           "sharpe": mean / sd * np.sqrt(252) if sd > 0 else np.nan,
           "max_dd": (eq / eq.cummax() - 1).min(), "win_days": (traded > 0).mean() if len(traded) else np.nan}
    if bh is not None:
        b = bh.reindex(r.index)
        ok = b.notna()
        res["beta"] = np.polyfit(b[ok], r[ok], 1)[0] if ok.sum() > 2 else np.nan
    return res


def fmt(name, s):
    beta = f"{s['beta']:+.2f}" if "beta" in s else ""
    return (f"| {name} | {s['days']} | {s['mean_bp']:+.2f} | {s['t']:+.2f} | {100*s['growth_yr']:+.1f}% | "
            f"{s['sharpe']:+.2f} | {100*s['max_dd']:.0f}% | {100*s['win_days']:.0f}% | {beta} |")


HEAD = ("| Variant | Days | Mean/day (bp) | t | Growth/yr | Sharpe | Worst drop | Winning trade days | Beta |\n"
        "|---|---|---|---|---|---|---|---|---|")


def main():
    sym, paths = sys.argv[1], sys.argv[2:]
    days = load(paths)
    f = build(days)
    sim = simulate(f)
    r_primary = sim.gross - COST_PRIMARY * sim.per_share_sides
    r_paper = sim.gross - COST_PAPER * sim.per_share_sides
    r_b = r_primary * sim.lev_b
    sim["r_primary"], sim["r_paper"], sim["r_b"] = r_primary, r_paper, r_b
    print(f"## {sym}: {sim.index[0].date()} -> {sim.index[-1].date()}, {len(days)} sessions loaded, "
          f"{len(sim)} traded-eligible days\n")
    print(f"Trades: {int(sim.trades.sum())} ({sim.trades.mean():.2f} a day; long {int(sim.long.sum())}, "
          f"short {int(sim.short.sum())}); days with no trade: {(sim.trades == 0).mean():.0%}\n")
    print(HEAD)
    print(fmt("A, 1x, primary costs ($0.01/sh/side) — judged", stats(r_primary, sim.bh)))
    print(fmt("A, 1x, paper costs ($0.0045/sh/side)", stats(r_paper, sim.bh)))
    print(fmt("A, 1x, no costs", stats(sim.gross, sim.bh)))
    print(fmt("B, vol-target 2%/day cap 4x, primary costs", stats(r_b, sim.bh)))
    print(fmt("Buy and hold (close to close)", stats(sim.bh)))
    print("\n**Splits, A with primary costs:**\n")
    print(HEAD)
    for name, m in [("2016-01 -> 2021-06", sim.index < HALF_SPLIT), ("2021-07 -> 2026-12", sim.index >= HALF_SPLIT),
                    ("Post-publication 2024-05 -> 2026-12", sim.index >= POST_PUB)]:
        print(fmt(name, stats(r_primary[m], sim.bh)))
    print("\n**Year by year, A with primary costs:**\n")
    print("| Year | Mean/day (bp) | t | Return | Buy and hold |\n|---|---|---|---|---|")
    for y, g in r_primary.groupby(r_primary.index.year):
        s = stats(g)
        bh = (1 + sim.bh[g.index].fillna(0)).prod() - 1
        print(f"| {y} | {s['mean_bp']:+.2f} | {s['t']:+.2f} | {100*((1+g).prod()-1):+.1f}% | {100*bh:+.1f}% |")
    out = Path(__file__).with_name(f"{sym.lower()}_noise_daily.csv")
    sim.to_csv(out, float_format="%.8g")
    print(f"\nDaily results written to {out.name}")


if __name__ == "__main__":
    main()
