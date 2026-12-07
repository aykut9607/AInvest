"""Trap study core (signals/sources/traps.py, signals/rules/TRAPS.md)."""

import numpy as np
import pandas as pd

from signals.sources import traps


def _bars(closes, buys, sells, start="2026-01-01"):
    t = pd.date_range(start, periods=len(closes), freq="5min", tz="UTC")
    c = np.asarray(closes, dtype=float)
    v = np.asarray(buys, dtype=float) + np.asarray(sells, dtype=float)
    return pd.DataFrame({"open": c, "high": c * 1.0001, "low": c * 0.9999, "close": c, "volume": v, "buy_volume": buys,
                         "sell_volume": sells, "quote_volume": v * c}, index=t)


def test_flows_side_and_sign():
    b5 = _bars([100, 100, 100, 100], [1, 5, 5, 1], [5, 1, 1, 5])
    oi = pd.Series([10, 12, 15, 13, 11], index=pd.date_range("2026-01-01", periods=5, freq="5min", tz="UTC"))
    f = traps.build_flows(b5, [oi])
    # bar 0: OI +2, sellers -> new short 200 $; bar 1: OI +3, buyers -> new long 300 $; bar 2: OI -2, buyers -> short cover; bar 3: -2 sellers -> long close
    assert f.new_short.tolist() == [200, 0, 0, 0]
    assert f.new_long.tolist() == [0, 300, 0, 0]
    assert f.close_short.tolist() == [0, 0, 200, 0]
    assert f.close_long.tolist() == [0, 0, 0, 200]


def test_short_trap_fires_when_price_leaves_the_zone_upward():
    # shorts opened at 100 (sellers, OI up) for 6 bars, then price climbs above the zone's top at the 15m close
    n = 24
    closes = [100.0] * 12 + list(np.linspace(100.3, 104, 12))
    buys = [1] * 6 + [3] * (n - 6)
    sells = [5] * 6 + [3] * (n - 6)
    b5 = _bars(closes, buys, sells)
    oi = pd.Series(np.r_[np.arange(7) * 10 + 100, np.full(n - 6, 160)].astype(float),
                   index=pd.date_range("2026-01-01", periods=n + 1, freq="5min", tz="UTC"))
    f = traps.build_flows(b5, [oi])
    toi = oi * 100
    E = traps.trap_events(b5, f, toi, width=10)
    longs = E[E.side == 1]
    assert len(longs) >= 1
    e = longs.iloc[0]
    assert e.bottom <= 100 < e.top                     # the zone where the shorts were opened
    assert e.entry > e.top                             # decided at a close above the zone
    assert abs(e.stock - 6 * 10 * 100) / 6000 < 0.01               # 6 bars x 10 BTC x 100 $, barely decayed
    assert e.time == b5.index[e.bar] + pd.Timedelta("5min") and e.time.minute % 15 == 0


def test_no_event_uses_later_bars():
    # the same history cut right after the first event gives the same event
    n = 30
    closes = [100.0] * 12 + list(np.linspace(100.3, 105, n - 12))
    b5 = _bars(closes, [1] * 6 + [3] * (n - 6), [5] * 6 + [3] * (n - 6))
    oi = pd.Series(np.r_[np.arange(7) * 10 + 100, np.full(n - 6, 160)].astype(float),
                   index=pd.date_range("2026-01-01", periods=n + 1, freq="5min", tz="UTC"))
    full = traps.trap_events(b5, traps.build_flows(b5, [oi]), oi * 100)
    first = full.iloc[0]
    cut = b5.iloc[:first.bar + 1]
    part = traps.trap_events(cut, traps.build_flows(cut, [oi]), oi * 100)
    assert part.iloc[0][["time", "side", "bottom", "top", "stock"]].tolist() == first[["time", "side", "bottom", "top", "stock"]].tolist()


def test_cover_reduces_stock():
    n = 24
    closes = [100.0] * 12 + list(np.linspace(100.3, 104, 12))
    buys = [1] * 6 + [5] * 6 + [3] * 12
    sells = [5] * 6 + [1] * 6 + [3] * 12
    oi_open = np.r_[np.arange(7) * 10 + 100]
    oi_cover = np.r_[oi_open, 160 - np.arange(1, 7) * 5, np.full(12, 130)].astype(float)      # half of the shorts covered
    b5 = _bars(closes, buys, sells)
    idx = pd.date_range("2026-01-01", periods=n + 1, freq="5min", tz="UTC")
    held = traps.trap_events(b5, traps.build_flows(b5, [pd.Series(np.r_[oi_open, np.full(n - 6, 160)].astype(float), index=idx)]),
                             pd.Series(16000.0, index=idx))
    covered = traps.trap_events(b5, traps.build_flows(b5, [pd.Series(oi_cover, index=idx)]), pd.Series(16000.0, index=idx))
    assert covered[covered.side == 1].stock.iloc[0] < 0.6 * held[held.side == 1].stock.iloc[0]


def test_first_hits_stop_first_on_the_same_bar():
    high = np.array([100, 101, 103, 100.0])
    low = np.array([100, 99, 98, 100.0])
    out = traps.first_hits(high, low, np.array([0]), np.array([100.0]), np.array([1.0]), np.array([1]), targets=(1.0,), horizon=3)
    assert not out["t1.0"][0] and out["stopped"][0]          # bar 1 reaches +1R and -1R together: the stop counts first
    out = traps.first_hits(np.array([100, 101.5, 99.0]), np.array([100, 100.5, 98.5]), np.array([0]), np.array([100.0]), np.array([1.0]),
                           np.array([1]), targets=(1.0,), horizon=2)
    assert out["t1.0"][0] and abs(out["react"][0] - 1.5) < 1e-9


def _reclaim_case(dip: bool):
    # shorts opened at 100 (6 bars), price stays, then (optionally) a 15m close at 95 below the zone, then a climb to 104 within hours
    path = [100.0] * 12 + ([95.0] * 6 if dip else [100.0] * 6) + list(np.linspace(100.5, 104, 12))
    n = len(path)
    b5 = _bars(path, [1] * 6 + [3] * (n - 6), [5] * 6 + [3] * (n - 6))
    oi = pd.Series(np.r_[np.arange(7) * 10 + 100, np.full(n - 6, 160)].astype(float),
                   index=pd.date_range("2026-01-01", periods=n + 1, freq="5min", tz="UTC"))
    return traps.trap_events(b5, traps.build_flows(b5, [oi]), oi * 100, mode="reclaim")


def test_reclaim_needs_the_break_first():
    with_dip = _reclaim_case(True)
    longs = with_dip[with_dip.side == 1] if len(with_dip) else with_dip
    assert len(longs) >= 1 and (longs.bottom <= 100).any() and (longs.top > 100).any()
    without = _reclaim_case(False)
    assert not len(without) or not ((without.side == 1) & (without.bottom <= 100) & (without.top > 100)).any()
