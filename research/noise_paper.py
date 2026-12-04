"""Forward PAPER test of the noise-area momentum on QQQ shares (rules: history30/PREREG5.md, routine: NOISE.md).

Paper only. Nothing here talks to a broker; it reads Yahoo's public chart data and writes research/noise_paper.csv.

  python3 -I research/noise_paper.py run    # handle decision times for up to 110 minutes, then exit (background)
  python3 -I research/noise_paper.py report

At each decision time T (10:00 .. 15:30) it waits until T + 20 s, pulls the last month of 5-minute bars, rebuilds the bands
from the previous 14 sessions exactly as the backtest does, and sets the position. The backtest's price at T is the
close of the bar ending at T ("p"); the forward test fills at the live price a few seconds later ("fill") and pays
$0.01 a share each side, so the gap between the two is the real cost of trading it. At 16:00 any position closes.
"""
import argparse
import importlib.util
import json
import math
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
LOG = HERE / "noise_paper.csv"
START_EQUITY = 10_000.0
COST = 0.01  # $ per share per side
COLS = ["date", "t", "logged_at_et", "p", "fill", "vwap", "upper", "lower", "sigma", "want", "pos_before", "action",
        "shares", "realized", "equity"]

spec = importlib.util.spec_from_file_location("noise_momentum", HERE / "history30" / "noise_momentum.py")
nm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nm)


def now_et() -> pd.Timestamp:
    return pd.Timestamp.now(tz="America/New_York")


def chart(interval: str, rng: str) -> dict:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/QQQ?interval={interval}&range={rng}"
    for k in range(4):
        out = subprocess.run(["curl", "-sS", "-m", "20", "-A", "Mozilla/5.0", url], capture_output=True, text=True)
        if not out.returncode:
            try:
                return json.loads(out.stdout)["chart"]["result"][0]
            except (KeyError, IndexError, TypeError, json.JSONDecodeError):
                pass
        time.sleep(3 * (k + 1))
    raise RuntimeError("Yahoo chart request failed")


def bars_from(res: dict) -> pd.DataFrame:
    q = res["indicators"]["quote"][0]
    idx = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    b = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"],
                      "volume": q["volume"]}, index=pd.DatetimeIndex(idx)).dropna(subset=["close"])
    b["volume"] = b["volume"].fillna(0)
    return b[~b.index.duplicated()].between_time("09:30", "15:55")


def sessions(b: pd.DataFrame, today) -> dict:
    """Complete past sessions (>= 40 bars from 9:30, as in the backtest) plus today's partial session."""
    out = {}
    for d, g in b.groupby(b.index.date):
        if g.index[0].strftime("%H:%M") != "09:30":
            continue
        if d == today or len(g) >= 40:
            out[pd.Timestamp(d)] = g
    return dict(sorted(out.items()))


def decide(t: str, b: pd.DataFrame, today) -> dict:
    """The backtest's decision at time t for today, from bars that close by t."""
    cut = pd.Timestamp(f"{today} {t}").tz_localize("America/New_York")
    b = b[b.index < cut - pd.Timedelta(minutes=0)]  # bars that START before t; the bar starting at t-5 ends at t
    days = sessions(b, today)
    f = nm.build(days)
    key = pd.Timestamp(today)
    if key not in f.index:
        raise RuntimeError(f"no 9:30 bar yet for {today}")
    row = f.loc[key]
    p, v, s = row[f"p{t}"], row[f"v{t}"], row[f"s{t}"]
    upper, lower = nm.bands(row["open"], row["prev_last"], s)
    return {"p": p, "vwap": v, "sigma": s, "upper": upper, "lower": lower, "open": row["open"],
            "want": nm.position_at(p, v, upper, lower) if not math.isnan(p) else 0,
            "prior_sessions": int(f.index.get_loc(key))}


def read_log() -> pd.DataFrame:
    if LOG.exists():
        return pd.read_csv(LOG, dtype={"date": str, "t": str})
    return pd.DataFrame(columns=COLS)


def state(log: pd.DataFrame, today: str):
    """Equity before today, today's open position (side, entry fill, shares) and the times already handled."""
    equity = START_EQUITY
    past = log[log.date < today]
    if len(past):
        equity = float(past.equity.iloc[-1])
    tlog = log[log.date == today]
    pos, entry, shares = 0, None, 0
    for _, r in tlog.iterrows():
        equity = float(r.equity)
        if r.action in ("open", "flip"):
            pos, entry, shares = int(r.want), float(r.fill), int(r.shares)
        elif r.action in ("close", "eod_close"):
            pos, entry, shares = 0, None, 0
    return equity, pos, entry, shares, set(tlog.t)


def append(row: dict) -> None:
    log = read_log()
    log = pd.concat([log, pd.DataFrame([row], columns=COLS)], ignore_index=True)
    log.to_csv(LOG, index=False, float_format="%.10g")


def live_price() -> float:
    return float(chart("1m", "1d")["meta"]["regularMarketPrice"])


def step(t: str, today: str) -> str:
    log = read_log()
    equity, pos, entry, shares, done = state(log, today)
    if t in done:
        return f"{t} already logged"
    b = bars_from(chart("5m", "1mo"))
    d = decide(t, b, pd.Timestamp(today).date())
    fill = live_price()
    want = d["want"]
    realized, action, new_shares = 0.0, "hold" if want == pos and pos else ("flat" if want == pos else ""), shares
    if want != pos:
        if pos:
            realized = pos * (fill - entry) * shares - COST * shares
            equity += realized
        if want:
            new_shares = int(equity // d["open"])
            equity -= COST * new_shares
            realized -= COST * new_shares
            action = "flip" if pos else "open"
        else:
            action, new_shares = "close", 0
    append({"date": today, "t": t, "logged_at_et": now_et().strftime("%Y-%m-%d %H:%M:%S"), "p": d["p"],
            "fill": fill, "vwap": d["vwap"], "upper": d["upper"], "lower": d["lower"], "sigma": d["sigma"],
            "want": want, "pos_before": pos, "action": action, "shares": new_shares if want else shares,
            "realized": realized, "equity": equity})
    return (f"{t} p={d['p']:.2f} fill={fill:.2f} vwap={d['vwap']:.2f} band={d['lower']:.2f}-{d['upper']:.2f} "
            f"want={want:+d} pos_before={pos:+d} action={action} equity={equity:.2f}")


def eod(today: str) -> str:
    log = read_log()
    equity, pos, entry, shares, done = state(log, today)
    if "16:00" in done:
        return "16:00 already logged"
    res = chart("5m", "1d")
    b = bars_from(res)
    last = float(b.close.iloc[-1]) if len(b) else live_price()
    realized = 0.0
    if pos:
        realized = pos * (last - entry) * shares - COST * shares
        equity += realized
    append({"date": today, "t": "16:00", "logged_at_et": now_et().strftime("%Y-%m-%d %H:%M:%S"), "p": last,
            "fill": last, "vwap": np.nan, "upper": np.nan, "lower": np.nan, "sigma": np.nan, "want": 0,
            "pos_before": pos, "action": "eod_close" if pos else "flat", "shares": 0, "realized": realized,
            "equity": equity})
    return f"16:00 close at {last:.2f} pos_before={pos:+d} realized={realized:+.2f} equity={equity:.2f}"


def run(args) -> None:
    now = now_et()
    today = now.strftime("%Y-%m-%d")
    # never outlive the 2-hour background limit: stop by max_minutes after launch, whatever --until says
    until = min(pd.Timestamp(f"{today} {args.until}").tz_localize("America/New_York"),
                now + pd.Timedelta(minutes=args.max_minutes))
    times = nm.DECISIONS + ["16:00"]
    done = state(read_log(), today)[4]
    pending = []
    for t in times:
        at = pd.Timestamp(f"{today} {t}").tz_localize("America/New_York") + pd.Timedelta(seconds=20)
        if t in done:
            continue
        if at > until:
            pending.append(t)
            continue
        if now_et() > at + pd.Timedelta(minutes=5):
            print(f"{t} missed (more than 5 minutes late)", flush=True)
            continue
        wait = (at - now_et()).total_seconds()
        if wait > 0:
            time.sleep(wait)
        try:
            print(eod(today) if t == "16:00" else step(t, today), flush=True)
        except Exception as e:  # one bad fetch must not kill the rest of the window
            print(f"{t} error: {e}", flush=True)
    if pending:
        print(f"state=window_done next={pending[0]} at {now_et().strftime('%H:%M:%S')}: relaunch run", flush=True)
    else:
        print(f"state=day_done at {now_et().strftime('%H:%M:%S')}", flush=True)


def report(args) -> None:
    log = read_log()
    if not len(log):
        print("no forward trades yet")
        return
    days = log.groupby("date").agg(realized=("realized", "sum"), equity=("equity", "last"),
                                   trades=("action", lambda a: int(sum(x in ("open", "flip") for x in a))))
    print(days.to_string())
    gap = (log.fill - log.p)[log.action.isin(["open", "flip", "close"])]
    print(f"\n{len(days)} days, {int(days.trades.sum())} trades, P&L ${days.realized.sum():+,.2f}, "
          f"equity ${days.equity.iloc[-1]:,.2f} (start ${START_EQUITY:,.0f})")
    if len(gap):
        print(f"live fill minus backtest price at trades: mean {gap.mean():+.3f}, n={len(gap)}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--until", default="16:01")
    r.add_argument("--max-minutes", type=float, default=110.0)
    sub.add_parser("report")
    a = ap.parse_args(argv)
    {"run": run, "report": report}[a.cmd](a)


if __name__ == "__main__":
    main()
