"""Scenario tracker additions (5 Dec 2026): the inner-structure judgement of a scenario's waves (E-05 / E-06)."""

from signals.rules.scenario_track import _judge, _specs
from signals.structure.pivots import HIGH, LOW
from signals.structure.zigzag import SwingPoint


def _pts(prices):
    kinds = [LOW, HIGH] if prices[1] > prices[0] else [HIGH, LOW]
    return [SwingPoint(kinds[i % 2], i * 10, float(p), i * 10 + 3) for i, p in enumerate(prices)]


def test_motive_fives_and_corrective_threes_are_ok():
    assert _judge(["5", "3", "5", "3"], [0, 2], 2) == "ok"


def test_wave_3_must_be_a_full_five_not_a_diagonal():
    assert _judge(["5d", "3", "5d", "3"], [0, 2], 2) == "bad"
    assert _judge(["5d", "3", "5", "3"], [0, 2], 2) == "ok"


def test_a_corrective_wave_that_is_a_five_breaks_it():
    assert _judge(["5", "5", "5", "3"], [0, 2], 2) == "bad"


def test_an_unknown_leg_leaves_it_unknown_unless_another_leg_breaks_it():
    assert _judge(["5", "?", "5", "3"], [0, 2], 2) == "?"
    assert _judge(["3", "?", "5", "3"], [0, 2], 2) == "bad"


def test_no_typing_is_unknown():
    assert _judge([], [0, 2], 2) == "?"


def test_running_impulse_scenario_carries_the_inner_judgement():
    pts = _pts([100, 120, 110, 150, 135])
    plain = [s for s in _specs(pts) if s["kind"] == "impulse"]
    assert plain and all(s["inner"] == "?" for s in plain)
    good = {0: "5", 1: "3", 2: "5", 3: "3"}
    judged = [s for s in _specs(pts, lambda a, b: good[a]) if s["kind"] == "impulse"]
    assert judged and all(s["inner"] == "ok" for s in judged)
    bad = {0: "5", 1: "3", 2: "3", 3: "3"}
    assert all(s["inner"] == "bad" for s in _specs(pts, lambda a, b: bad[a]) if s["kind"] == "impulse")


def test_log_scale_is_used_only_for_large_structures():
    small = _pts([100, 102, 101, 104, 103])
    assert [s["kind"] for s in _specs(small, log_over=0.25)] == [s["kind"] for s in _specs(small)]


def test_log_scale_wave5_plan_returns_prices_near_the_structure():
    # a large running impulse (100 -> 400): the plan's levels must come back as prices (the old code mixed prices into log space)
    from signals.patterns.elliott import impulse_counts
    pts = _pts([100, 200, 150, 400, 300])
    for c in impulse_counts(pts, log=True):
        if c.wave5_zone is not None:
            assert 300 < c.wave5_zone.low <= c.wave5_zone.high < 5000
            assert c.invalidation is not None and 300 < c.invalidation < 1e5
