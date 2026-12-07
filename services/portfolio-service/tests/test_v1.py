"""4.4 v1: the live position follows plan C exactly as the research simulation does, old plans keep their old rule, and the v1 signals
use only closed candles (the same signal whether the data ends there or goes on)."""

import numpy as np
import pandas as pd

from signals.divergence.manage import simulate
from signals.live import v1
from signals.live.manage import Position
from signals.live.plan import FEE_PERCENT

PLAN_C = [(1.5, 0.3), (2.0, 0.3), (3.0, 0.2), (5.0, 0.2)]


def walk_bars(n=6000, seed=4):
    rng = np.random.default_rng(seed)
    c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.002, n)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * (1 + rng.uniform(0, 0.002, n))
    l = np.minimum(o, c) * (1 - rng.uniform(0, 0.002, n))
    vol = rng.uniform(50, 150, n)
    buy = vol * rng.uniform(0.3, 0.7, n)
    idx = pd.date_range("2026-01-01", periods=n, freq="5min", tz="UTC", name="open_time")
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": vol, "buy_volume": buy, "sell_volume": vol - buy,
                         "quote_volume": vol * c, "buy_quote_volume": buy * c, "trades": 10}, index=idx)


def steps_of(entry: float, stop: float) -> list[dict]:
    risk = stop - entry
    prices = [entry - k * risk for k, _ in PLAN_C]
    return [{"zone": f"TP_{k:g}R", "price": p, "units": 100 * f, "moves_stop": False, "stop_to": None if n == 3 else (entry if n == 0 else prices[n - 1])}
            for n, ((k, f), p) in enumerate(zip(PLAN_C, prices))]


def test_position_plan_c_equals_simulation():
    """The same R as signals/divergence/manage.simulate, except when a candle opens beyond a moved stop: the live position fills at that
    open (a real stop order would), the research simulation at the stop; so the live R is never better, and equal without such a gap."""
    rng = np.random.default_rng(7)
    equal = 0
    for _ in range(300):
        w = 150
        cl = 100 + np.cumsum(rng.normal(0, 0.5, w))
        op = np.r_[100.0, cl[:-1]]
        hi = np.maximum(op, cl) + rng.uniform(0, 0.4, w)
        lo = np.minimum(op, cl) - rng.uniform(0, 0.4, w)
        entry, stop = 100.0, 101.0
        p = Position(-1, entry, stop, steps_of(entry, stop))
        for k in range(w):
            p.candle(op[k], hi[k], lo[k], cl[k])
            if p.closed:
                break
        fav, adv, c = (entry - lo)[None, :], (hi - entry)[None, :], (entry - cl)[None, :]
        gross = simulate(fav, adv, c, PLAN_C)[0]
        got = p.result_r + FEE_PERCENT / p.stop_percent + (p.open_percent(cl[-1]) / p.stop_percent if not p.closed else 0)
        gapped = any(f.kind in ("STOP", "ENTRY_STOP", "PROFIT_STOP") and not np.isclose(f.price, [101.0, 100.0, 98.5, 98.0]).any() for f in p.fills)
        assert got <= gross + 1e-9, (got, gross)
        if not gapped:
            assert np.isclose(got, gross, atol=1e-9), (got, gross)
            equal += 1
    assert equal >= 200


def test_old_plans_keep_the_same_candle_rule():
    steps = [{"zone": "HALF", "price": 98.0, "units": 50.0, "moves_stop": True}, {"zone": "TP1", "price": 95.0, "units": 50.0, "moves_stop": False}]
    p = Position(-1, 100.0, 102.0, steps)
    fills = p.candle(100.0, 100.5, 97.5, 100.2)          # half taken, the candle closes above the entry: the rest leaves at the entry
    assert [f.kind for f in fills] == ["HALF", "ENTRY_STOP"]


def test_profit_stop_name():
    p = Position(-1, 100.0, 101.0, steps_of(100.0, 101.0))
    p.candle(100.0, 100.2, 97.9, 98.0)          # 1.5 R and 2 R: the stop goes to 1.5 R (98.5)
    fills = p.candle(98.0, 98.6, 98.0, 98.4)
    assert fills[-1].kind == "PROFIT_STOP" and np.isclose(fills[-1].price, 98.5)


def test_signals_use_only_closed_candles():
    F = v1.frames_of(walk_bars())
    D, L = F["15m"], F["5m"]
    full = set(v1.signals(D, L, 0))
    for cut in range(400, len(D), 97):          # the data ends at `cut`: what fired at cut - 1 must be the same as with all the data
        F2 = v1.frames_of(walk_bars().iloc[: (cut) * 3])
        got = set(v1.signals(F2["15m"], F2["5m"], cut - 1))
        assert got == {j for j in full if j == cut - 1}, cut


def test_futures_kline_columns():
    """Binance futures kline: [open time, open, high, low, close, volume, close time, quote volume, trades, taker buy base, taker buy quote, ...]."""
    from datetime import datetime, timezone

    from signals.live.run_v1 import parse
    now = datetime(2026, 11, 30, 23, 57, tzinfo=timezone.utc)          # the second candle (23:55) is still open
    t0 = int(datetime(2026, 11, 30, 23, 50, tzinfo=timezone.utc).timestamp() * 1000)
    rows = [[t0, "100", "101", "99", "100.5", "10", t0 + 299999, "1005", 42, "6", "603", "0"],
            [t0 + 300000, "100.5", "102", "100", "101", "4", t0 + 599999, "404", 7, "1", "101", "0"]]          # the second closes after `now`
    df = parse(rows, now)
    assert len(df) == 1
    r = df.iloc[0]
    assert (r.open, r.high, r.low, r.close, r.volume, r.buy_volume, r.sell_volume, r.quote_volume, r.buy_quote_volume, r.trades) == (100, 101, 99, 100.5, 10, 6, 4, 1005, 603, 42)


def test_stop_reached_in_the_fill_candle_stops_the_whole_position_at_its_price():
    # M2 golden: a long limit filled at 100 and the stop (97) reached in the same 15m candle; the next candle goes to the target.
    steps = [{"zone": "FILL_CANDLE_STOP", "price": 97.0, "units": 0.0, "moves_stop": False, "stop_now": True},
             {"zone": "TARGET_0.382", "price": 104.0, "units": 100.0, "moves_stop": False, "stop_to": None}]
    p = Position(1, 100.0, 97.0, steps)
    fills = p.candle(99.0, 105.0, 98.5, 104.5)
    assert p.closed and p.exit_reason == "STOP"
    assert [(f.kind, f.price, f.units) for f in fills] == [("STOP", 97.0, 100.0)]
    assert p.candle(104.0, 106.0, 103.0, 105.0) == []


def test_without_the_mark_the_target_counts():
    steps = [{"zone": "TARGET_0.382", "price": 104.0, "units": 100.0, "moves_stop": False, "stop_to": None}]
    p = Position(1, 100.0, 97.0, steps)
    p.candle(99.0, 105.0, 98.5, 104.5)
    assert p.closed and p.exit_reason == "TARGET_0.382"
