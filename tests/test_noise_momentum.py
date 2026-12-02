"""Tests for part 5's noise-area momentum (research/history30/noise_momentum.py)."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent.parent / "research" / "history30"
spec = importlib.util.spec_from_file_location("noise_momentum", ROOT / "noise_momentum.py")
nm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nm)


def session(day, closes, volume=1000.0):
    """A 78-bar session with flat bars at the given closes (one per 5-minute bar)."""
    idx = pd.date_range(pd.Timestamp(day).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30),
                        periods=len(closes), freq="5min")
    c = np.asarray(closes, float)
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c), "low": np.minimum(o, c), "close": c,
                         "volume": volume}, index=idx)


def test_price_and_vwap_use_the_bar_ending_at_the_decision_time():
    closes = np.full(78, 100.0)
    closes[5] = 101.0  # the 09:55 bar ends at 10:00
    g = session("2026-01-05", closes)
    op, last, price, vwap = nm.session_features(g)
    assert op == 100.0 and last == 100.0
    assert price["10:00"] == 101.0
    # VWAP through the 09:55 bar: five bars at 100 and one bar with typical price (100+101+101)/3
    assert abs(vwap["10:00"] - (5 * 100 + (100 + 101 + 101) / 3) / 6) < 1e-12


def test_sigma_uses_only_previous_sessions():
    rows = {}
    days = pd.bdate_range("2026-01-05", periods=16)
    for k, d in enumerate(days):
        closes = np.full(78, 100.0)
        closes[5:] = 100.0 * (1 + 0.01 * (k + 1))  # day k moves (k+1)% by 10:00 and stays
        rows[d] = session(d, closes)
    f = nm.build(rows)
    # day 15 (index 14): sigma at 10:00 = mean of days 1..14 moves = mean(1..14)% = 7.5%
    assert abs(f["s10:00"].iloc[14] - 0.075) < 1e-12
    # with fewer than 10 prior sessions there is no sigma
    assert np.isnan(f["s10:00"].iloc[9]) and not np.isnan(f["s10:00"].iloc[10])


def test_position_rules_flip_and_close_at_the_end():
    row = {"open": 100.0, "prev_last": 100.0, "last": 97.0}
    path = {"10:00": 102.0, "10:30": 100.5, "11:00": 98.0}  # long, then flat inside the band, then short
    for t in nm.DECISIONS:
        row[f"p{t}"] = path.get(t, 98.0)
        row[f"v{t}"] = 100.0
        row[f"s{t}"] = 0.01
    tr = nm.day_trades(pd.Series(row))
    assert tr == [(1, 102.0, 100.5), (-1, 98.0, 97.0)]


def test_long_needs_price_above_vwap_too():
    row = {"open": 100.0, "prev_last": 99.0, "last": 103.0}
    for t in nm.DECISIONS:
        row[f"p{t}"], row[f"v{t}"], row[f"s{t}"] = 102.0, 102.5, 0.01  # above the band, below VWAP
    assert nm.day_trades(pd.Series(row)) == []


def test_gap_widens_the_band_on_the_gap_side():
    # gap up: open 102 over yesterday's 100, so the lower band anchors at 100 and the upper at 102
    row = {"open": 102.0, "prev_last": 100.0, "last": 99.5}
    for t in nm.DECISIONS:
        row[f"p{t}"], row[f"v{t}"], row[f"s{t}"] = 99.5, 101.0, 0.004  # lower band = 99.6
    assert nm.day_trades(pd.Series(row)) == [(-1, 99.5, 99.5)]
    row = {"open": 102.0, "prev_last": 100.0, "last": 99.5}
    for t in nm.DECISIONS:
        row[f"p{t}"], row[f"v{t}"], row[f"s{t}"] = 99.7, 101.0, 0.004  # inside the gap-widened band
    assert nm.day_trades(pd.Series(row)) == []


def test_costs_count_both_sides_of_every_trade():
    f = pd.DataFrame([{"open": 100.0, "prev_last": 100.0, "last": 100.0, "sd14": 0.01, "bh": 0.0,
                       **{f"p{t}": 102.0 for t in nm.DECISIONS}, **{f"v{t}": 100.0 for t in nm.DECISIONS},
                       **{f"s{t}": 0.01 for t in nm.DECISIONS}}], index=[pd.Timestamp("2026-01-05")])
    sim = nm.simulate(f)
    assert sim.trades.iat[0] == 1
    assert abs(sim.gross.iat[0] - (-2.0 / 100.0)) < 1e-12  # long at 102, closed at the 100 last close
    assert abs(sim.per_share_sides.iat[0] - 2 / 100.0) < 1e-12
    assert sim.lev_b.iat[0] == 2.0


def test_paper_account_books_flips_and_costs(tmp_path, monkeypatch):
    spec2 = importlib.util.spec_from_file_location("noise_paper", ROOT.parent / "noise_paper.py")
    npp = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(npp)
    monkeypatch.setattr(npp, "LOG", tmp_path / "log.csv")
    decisions = iter([{"want": 1, "p": 101.0}, {"want": -1, "p": 99.0}])
    fills = iter([101.0, 99.0])

    def fake_decide(t, b, today):
        d = next(decisions)
        return {**d, "vwap": 100.0, "sigma": 0.005, "upper": 100.5, "lower": 99.5, "open": 100.0, "prior_sessions": 14}

    monkeypatch.setattr(npp, "decide", fake_decide)
    monkeypatch.setattr(npp, "chart", lambda interval, rng: {})
    monkeypatch.setattr(npp, "bars_from", lambda res: None)
    monkeypatch.setattr(npp, "live_price", lambda: next(fills))
    npp.step("10:00", "2026-12-02")  # open long 100 shares at 101: equity 10000 - 1.00 cost
    npp.step("10:30", "2026-12-02")  # flip: long loses 2*100 + 1 exit cost, short opens 97 shares (9798 // 100) - 0.97
    log = npp.read_log()
    assert list(log.action) == ["open", "flip"]
    assert int(log.shares.iloc[0]) == 100 and int(log.shares.iloc[1]) == 97
    eq, pos, entry, shares, done = npp.state(log, "2026-12-02")
    assert pos == -1 and entry == 99.0 and shares == 97 and done == {"10:00", "10:30"}
    assert abs(eq - (10_000 - 1.0 - 200 - 1.0 - 0.97)) < 1e-9
