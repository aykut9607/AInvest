"""Divergence against the previous candle and the moves after it, on hand-made candles."""
import numpy as np
import pandas as pd
import pytest

import signals.divergence.measure as dm


def candles(highs, lows, closes, rsi, cvd):
    return pd.DataFrame({"high": highs, "low": lows, "close": closes, "rsi": rsi, "cvd": cvd})


def test_divergence_is_against_the_previous_candle_only():
    # 15:00 90k RSI 80, 15:15 91k RSI 75 -> N.U on the second candle; third: higher high, higher RSI -> none
    df = candles([90, 91, 92], [89, 90, 91], [89.5, 90.5, 91.5], [80, 75, 78], [10, 12, 8])
    assert dm.divergences(df, dm.SHORT, "RSI").tolist() == [False, True, False]
    assert dm.divergences(df, dm.SHORT, "CVD").tolist() == [False, False, True]
    assert dm.divergences(df, dm.SHORT, "RSI+CVD").tolist() == [False, False, False]
    # long: lower low, higher RSI
    df = candles([10, 9.5], [9, 8], [9.5, 8.5], [30, 35], [0, -1])
    assert dm.divergences(df, dm.LONG, "RSI").tolist() == [False, True]
    assert dm.divergences(df, dm.LONG, "CVD").tolist() == [False, False]


def test_percent_zigzag_finds_the_turns():
    from signals.divergence.swings import zigzag
    # 100 -> 110 (top) -> 104 (bottom, -5.5 %) -> 112 (top) -> 108 (only -3.6 %: not a turn at 5 %)
    high = np.array([100, 105, 110, 107, 105, 108, 112, 110, 109.0])
    low = np.array([99, 104, 108, 105, 104, 106, 110, 108, 108.0])
    assert zigzag(high, low, 5) == [(0, -1), (2, 1), (4, -1)]
    assert zigzag(high, low, 3) == [(0, -1), (2, 1), (4, -1), (6, 1)]


def test_a_long_candle_is_not_top_and_bottom_at_once():
    from signals.divergence.swings import zigzag
    # 21 Aug 2026 shape: rise to a long candle (high 79,521.8, low 76,224.8), a lower bounce top 79,345.9, then the real bottom 76,197.1
    # a bottom at 74,000 and a rise first, so the long candle comes in the middle of an up trend (as on 21 Aug)
    high = np.array([75500, 74500, 76800, 77000, 78500, 79521.8, 79345.9, 78210.7, 77458.9, 76800, 78900.0])
    low = np.array([74500, 74000, 75500, 76500, 77800, 76224.8, 77222.4, 77567.5, 76503.0, 76197.1, 76900.0])
    pts = zigzag(high, low, 3)
    assert (1, -1) in pts and (5, 1) in pts and (9, -1) in pts    # the bottom, the real top, the real bottom
    assert (5, -1) not in pts and (6, 1) not in pts               # no bottom on the top's candle, no lower top after it
    assert all(a[0] < b[0] for a, b in zip(pts, pts[1:]))


def test_a_candle_never_confirms_its_own_top():
    from signals.divergence.swings import zigzag
    # 23 Nov 2026 1h shape: bottom 58,600, a rising long candle (low 60,967.1 came before its high 63,805.8), the real top 64,499.9
    # the hour after, then the fall to 57,171
    high = np.array([59500, 61441.5, 61338.9, 63805.8, 64499.9, 63569.4, 62842.8, 60000, 58500.0])
    low = np.array([58600, 61169.6, 60956.5, 60967.1, 62522.7, 62534.9, 61702.0, 58000, 57171.0])
    pts = zigzag(high, low, 3)
    assert (4, 1) in pts and (3, 1) not in pts and (5, 1) not in pts
    tops = [high[i] for i, k in pts if k == 1]
    bottoms = [low[i] for i, k in pts if k == -1]
    assert all(t / b - 1 >= 0.03 for t, b in zip(tops, bottoms[1:]))


def test_every_leg_of_the_btc_zigzag_is_at_least_the_threshold():
    from signals.divergence.swings import TURN, zigzag
    from signals.divergence.turns import load
    try:
        h1 = load("BTC", "1h")
    except FileNotFoundError:
        pytest.skip("BTC frames not built")
    hi, lo = h1["high"].to_numpy(), h1["low"].to_numpy()
    pts = zigzag(hi, lo, TURN["1h"])
    for (a, ka), (b, kb) in zip(pts, pts[1:]):
        start, end = (hi[a] if ka == 1 else lo[a]), (hi[b] if kb == 1 else lo[b])
        assert ka != kb and a < b and abs(end / start - 1) * 100 >= TURN["1h"] - 1e-9


def test_sfp_outcome_is_decided_by_what_comes_first():
    from signals.divergence.sfp_examples import outcome
    # short SFP top 100 on candle 1 (k = 0 closed outside, 1 back inside); need 5 %
    hi = np.array([101, 100, 99, 98, 96, 101.5, 102.0])
    lo = np.array([99, 97, 96, 95, 94.5, 95, 100.0])
    cl = np.array([100.5, 98, 97, 96, 95, 101.2, 101.8])
    hi[1], lo[1] = 101.0, 97                                        # the SFP's top = 101 (candle 0 or 1, the higher)
    r = outcome(hi, lo, cl, k=0, t=0, side=-1, need=0.05)          # 101 * 0.95 = 95.95: reached on candle 3 (low 95) before the close 101.2
    assert r["worked"] and not r["failed"]
    cl[3] = 101.3                                                   # now a close above 101 comes on candle 3, the same candle as the 5 %
    r = outcome(hi, lo, cl, k=0, t=0, side=-1, need=0.05)
    assert r["failed"] and not r["worked"] and r["broke"] == 3      # both on one candle: failed (the cautious order)


def test_backtest1_location_of_a_top():
    from signals.divergence.backtest1 import location
    # previous top 100 (index 0), bottom 80 (index 1); the new top on index 3
    F = pd.DataFrame({"high": [100, 85, 90, 95, 92, 88.0], "low": [95, 80, 84, 89, 86, 84.0], "close": [96, 82, 89, 93, 87, 85.0]})
    pts = [(0, 1), (1, -1), (3, 1)]
    assert location(F, pts, 2, "4h")[0] == "bölge"                   # (95 - 80) / (100 - 80) = 0.75
    F.loc[3, "high"] = 98.0                                          # 0.90
    assert location(F, pts, 2, "4h")[0] == "0,886–1"
    F.loc[3, "high"] = 94.0                                          # 0.70 -> zone
    assert location(F, pts, 2, "4h")[0] == "bölge"
    F.loc[3, "high"], F.loc[3, "close"] = 101.0, 98.0                # beyond 1, closes inside -> SFP (wick)
    assert location(F, pts, 2, "4h")[0] == "SFP"
    F.loc[3, "close"] = 100.5                                        # one close outside, the next (87) inside -> SFP
    assert location(F, pts, 2, "4h")[0] == "SFP"
    F.loc[4, "close"] = 100.8                                        # two closes outside -> break
    assert location(F, pts, 2, "4h")[0] == "kırılım"
    F.loc[3, "high"], F.loc[3, "close"], F.loc[4, "close"] = 86.0, 85.5, 85.0      # 0.30: below the HTF edge 0.34
    assert location(F, pts, 2, "4h")[0] == "sığ"


def test_backtest2_uses_a_leg_only_after_it_is_confirmed():
    from signals.divergence.backtest2 import closes, windows
    from signals.divergence.swings import TURN
    # 1h: top 100 at candle 2, the fall to 90 (candle 5), confirmed as a bottom only when a later high is >= 92.7 (candle 7)
    idx = pd.date_range("2026-01-01", periods=12, freq="1h", tz="UTC")
    high = [95, 98, 100, 97, 94, 91, 92, 93, 96, 99, 97, 95.0]
    low = [94, 96, 98, 95, 92, 90, 90.5, 91, 94, 96, 95, 93.0]
    S = pd.DataFrame({"high": high, "low": low}, index=idx)
    assert TURN["1h"] == 3
    w = [x for x in windows(S, "1h") if x["side"] == -1][0]          # re-short after the bottom 90
    assert w["one"] == 100 and w["zero"] == 90
    assert w["start"] == closes(S)[7]                                # not before the close of the confirming candle (93 >= 90 * 1.03)
    assert w["start"] > idx[5]


def test_indicator_trade_in_r(monkeypatch):
    import signals.divergence.backtest_indicator as bi
    monkeypatch.setattr(bi, "WINDOW", 4)
    # long at the close 100 of candle 0, stop 98 (risk 2 = 1 R); candle 2 reaches 104 (2 R) before any stop
    df = pd.DataFrame({"high": [101, 101.5, 104.2, 103, 102, 101.0], "low": [99, 99.5, 101, 100, 99, 98.5],
                       "close": [100, 101, 104, 102, 100, 99.0]})
    o = bi.trades(df, np.array([0]), np.array([98.0]), 1)
    assert o["n"] == 1 and not o["stopped"][0]
    assert o["r_2.0"][0] == 2.0 and o["r_1.5"][0] == 1.5
    # a candle that touches the target and the stop: the stop counts (cautious)
    df.loc[2, "low"] = 97.0
    o = bi.trades(df, np.array([0]), np.array([98.0]), 1)
    assert o["stopped"][0] and o["r_2.0"][0] == -1.0
    # invalid: the entry is already below the stop
    assert bi.trades(df, np.array([0]), np.array([100.5]), 1)["n"] == 0


def test_signal_verdict_close_beyond_the_top_fails_a_wick_does_not(monkeypatch):
    import signals.divergence.signal_success as ss
    monkeypatch.setattr(ss, "WINDOW", 4)
    # short at the close 100, the signal's top 101; X = 2 % -> target 98
    df = pd.DataFrame({"high": [101, 101.5, 100, 99, 98.5, 98.0], "low": [99, 99.5, 98.5, 97.9, 97.5, 97.0],
                       "close": [100, 100.8, 99, 98.2, 98, 97.5]})
    v = ss.verdict(df, np.array([0]), np.array([101.0]), -1, 2.0)
    assert v["worked"][0] and not v["failed"][0]          # the wick to 101.5 is allowed, 97.9 <= 98 on candle 3
    df.loc[1, "close"] = 101.2                              # now candle 1 CLOSES above the top first
    v = ss.verdict(df, np.array([0]), np.array([101.0]), -1, 2.0)
    assert v["failed"][0] and not v["worked"][0]
    assert ss.verdict(df, np.array([0]), np.array([99.5]), -1, 2.0)["invalid"] == 1          # entry close already above the extreme


def test_waiting_after_a_signal():
    from signals.divergence.signal_success import wait
    df = pd.DataFrame({"close": [100, 99, 101.5, 99, 98, 97, 96.0]})          # the top of the signal (candle 0) = 101
    e, x = wait(df, np.array([0]), np.array([101.0]), -1, 3, strict=True)
    assert len(e) == 0                                                       # candle 2 closed above 101 while waiting
    e, x = wait(df, np.array([0]), np.array([101.0]), -1, 3, strict=False)
    assert e.tolist() == [3]                                                 # barbar-like: only the entry close (99) counts
    e, x = wait(df, np.array([2]), np.array([102.0]), -1, 3, strict=True)
    assert e.tolist() == [5] and x.tolist() == [102.0]


def test_trade_management_in_r():
    from signals.divergence.score_r import simulate
    # long at 100, the signal's bottom 99, room 1 % -> stop 98.01, risk 1.99; +0.5 R = 100.995; SCALP target 1 R = 101.99
    df = pd.DataFrame({"high": [100, 100.5, 101.2, 102.5, 101], "low": [99.5, 99.8, 100.4, 101.0, 100.5], "close": [100, 100.3, 101, 102, 100.8]})
    r = simulate(df, 0, 99.0, 1, 1.0, "SCALP")
    assert [e[0] for e in r["events"]] == ["yarısı +0,5R", "hedef 1R"] and r["r"] == pytest.approx(0.25 + 0.5)
    df2 = df.copy()
    df2.loc[3, ["high", "low"]] = [101.0, 99.9]                  # after the half, price comes back to the entry
    r = simulate(df2, 0, 99.0, 1, 1.0, "SCALP")
    assert r["events"][-1][0] == "girişe dönüş" and r["r"] == pytest.approx(0.25)
    df3 = df.copy()
    df3.loc[1, "low"] = 97.0                                     # the stop first
    r = simulate(df3, 0, 99.0, 1, 1.0, "SCALP")
    assert r["r"] == -1.0 and r["net"] < -1.0
    df4 = df.copy()
    df4.loc[2, "low"] = 97.5                                     # the +0.5 R candle also takes the stop: the stop counts
    r = simulate(df4, 0, 99.0, 1, 1.0, "SCALP")
    assert r["r"] == -1.0


def test_fib_zone_of_a_top_and_a_bottom():
    from signals.divergence.turns import fib_ok
    high = np.array([100.0, 80, 90, 0, 0])
    low = np.array([95.0, 60, 85, 0, 0])
    pts = [(0, 1), (1, -1), (2, 1)]          # top 100, bottom 60, top 90: (90-60)/(100-60) = 0.75
    assert fib_ok(pts, 2, high, low, "4h") and fib_ok(pts, 2, high, low, "1h")
    high[2] = 75                              # 0.375: inside on HTF (0.34) only
    assert fib_ok(pts, 2, high, low, "4h") and not fib_ok(pts, 2, high, low, "1h")
    high[2] = 99                              # 0.975: above 0.886
    assert not fib_ok(pts, 2, high, low, "4h")
    assert not fib_ok(pts, 1, high, low, "4h")   # no previous leg


def test_moves_after_a_short(monkeypatch):
    monkeypatch.setattr(dm, "WINDOW", 4)
    monkeypatch.setattr(dm, "ROOMS", (0.0, 1.0))
    # signal candle: high 101, close 100. Then: 100.5/99, 101.5/98 (0.5 % above the top), 100/96, 99/97
    df = candles([101, 100.5, 101.505, 100, 99], [99, 99, 98, 96, 97], [100, 100, 99, 97, 98], [0] * 5, [0] * 5)
    m = dm.measure(df, np.array([0]), dm.SHORT)
    assert m["gap"][0] == pytest.approx(1.0)
    assert m["mfe100"][0] == pytest.approx(4.0)                    # low 96 from the entry 100
    assert m["sfp"][0] == pytest.approx(0.5)                       # 101.505 before the best point
    assert m["stopped_0.0"][0] and m["bar_0.0"][0] == 1            # room 0: the second candle after takes the top
    assert m["mfe_0.0"][0] == pytest.approx(1.0)                   # only the first candle (low 99) before the stop
    assert not m["stopped_1.0"][0] and m["mfe_1.0"][0] == pytest.approx(4.0)
