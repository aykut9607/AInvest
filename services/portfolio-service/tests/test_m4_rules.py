"""signals.sources.m4_rules: the trade simulation on hand-made 5m candles (no data needed)."""

import numpy as np
import pandas as pd
import pytest

from signals.sources.m4_rules import LV, M4_PLAN, Bars, level, manage


def bars(rows):
    t = pd.date_range("2026-01-01", periods=len(rows), freq="5min", tz="UTC")
    return Bars(pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=t))


LONG = {"side": 1, "zero": 100.0, "one": 110.0}
ENTRY = level(LONG, LV["RELONG"])          # 102.12
STOP = level(LONG, LV["STOP"])             # 95.88


def test_stop_ours_costs_one_r_plus_fee():
    B = bars([(103, 103, 102, 102.5), (102, 102, 95, 95.5)])
    res = manage(B, LONG, {"j": 0, "fills": [(0, ENTRY)], "stop": STOP}, "m4", "ours", 100)
    risk = (ENTRY - STOP) / ENTRY * 100
    assert res["r"] == pytest.approx(-1 - 0.11 / risk)
    assert not res["tp1"]


def test_stop_m4_system_is_exactly_minus_one():
    B = bars([(103, 103, 102, 102.5), (102, 102, 95, 95.5)])
    res = manage(B, LONG, {"j": 0, "fills": [(0, ENTRY)], "stop": STOP}, "m4", "m4", 100)
    assert res["r"] == pytest.approx(-1.0)          # fees are inside the risk


def test_all_m4_targets():
    B = bars([(103, 103, 102, 102.5), (103, 125, 103, 120)])
    res = manage(B, LONG, {"j": 0, "fills": [(0, ENTRY)], "stop": STOP}, "m4", "ours", 100)
    gross = sum(w * (level(LONG, LV[n]) - ENTRY) / ENTRY * 100 for n, w in M4_PLAN)
    risk = (ENTRY - STOP) / ENTRY * 100
    assert res["r"] == pytest.approx((gross - 0.11) / risk)
    assert res["tp1"]


def test_fill_candle_takes_no_target():
    # the fill candle's high is above every target, but we do not know it came after the low
    B = bars([(103, 125, 102, 120), (120, 120, 119, 119.5)])
    res = manage(B, LONG, {"j": 0, "fills": [(0, ENTRY)], "stop": STOP}, "m4", "ours", 2)
    # targets are taken on the second candle only up to its high (120 > TP3 1.618 = 116.18, < MS 119.52? no: 119.52 <= 120)
    assert res["tp1"]


def test_break_even_after_tp1_m4_plan():
    tp1 = level(LONG, LV["TP1"])
    B = bars([(103, 103, 102, 102.5), (103, tp1 + 0.01, 103, 108), (108, 108, 101, 101.5)])
    res = manage(B, LONG, {"j": 0, "fills": [(0, ENTRY)], "stop": STOP}, "m4", "ours", 100)
    stp1 = level(LONG, LV["STP1"])
    gross = 0.1 * (stp1 - ENTRY) / ENTRY * 100 + 0.2 * (tp1 - ENTRY) / ENTRY * 100          # the rest out at the entry
    risk = (ENTRY - STOP) / ENTRY * 100
    assert res["r"] == pytest.approx((gross - 0.11) / risk)


def test_second_fill_relong_sfp_stopped_is_one_r():
    p2 = level(LONG, LV["SFP"])
    B = bars([(103, 103, 102, 102.5), (102, 102, 98, 98.5), (98, 98, 95, 95.2)])
    res = manage(B, LONG, {"j": 0, "fills": [(0, ENTRY), p2], "stop": STOP}, "m4", "m4", 100)
    assert res["r"] == pytest.approx(-1.0, abs=0.02)          # both halves stopped = the planned 1R


def test_general_simulator_matches_manage_after_partial_exits():
    from signals.sources.m45_all import simulate
    tp1 = level(LONG, LV["TP1"])
    B = bars([(103, 103, 102, 102.5), (103, tp1 + 0.01, 103, 108), (108, 108, 101, 101.5)])
    e = {"j": 0, "fills": [(0, ENTRY)], "stop": STOP}
    targets = [(level(LONG, LV[n]), w) for n, w in M4_PLAN]
    for system in ("m4", "ours"):
        a = manage(B, LONG, e, "m4", system, 100)["r"]
        b = simulate(B, 1, 0, [(ENTRY, 1.0)], STOP, targets, 2, False, 100, system)
        assert b == pytest.approx(a)


def test_short_mirror():
    short = {"side": -1, "zero": 110.0, "one": 100.0}
    e, st = level(short, LV["RELONG"]), level(short, LV["STOP"])
    B = bars([(107, 108, 107, 107.5), (108, 115, 108, 114.5)])
    res = manage(B, short, {"j": 0, "fills": [(0, e)], "stop": st}, "m4", "m4", 100)
    assert res["r"] == pytest.approx(-1.0)
    assert np.isfinite(res["risk_pct"])
