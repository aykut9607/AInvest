"""The level life (signals/divergence/levels.py): test, SFP, break, flip retest. Level 100 above the price, tol 1, away 5."""

import numpy as np
import pandas as pd

from signals.divergence.levels import Frame, Level, episodes, events, levels


def run(H, L, C, armed=False):
    H, L, C = (np.array(v, dtype=float) for v in (H, L, C))
    return episodes(H, L, C, np.ones(len(H)), 100.0, 0, len(H), 5.0, armed)


def test_needs_to_move_away_first():
    # near the level at once (99.5) without having moved away: not a test; after 94 (moved away) the wick SFP counts
    ev, brk = run([99.5, 96, 94, 101, 97], [97, 94, 93, 96, 95], [98, 95, 94, 98, 96])
    assert brk is None
    assert [(x["a"], x["e"], x["kind"], x["n"]) for x in ev] == [(3, 3, "SFP fitil", 1)]


def test_held_without_touch_two_candle_sfp_and_break():
    H = [96, 99.4, 94, 101, 101.5, 96, 100.5, 101, 102]
    L = [94, 97, 93, 99, 98, 94, 99, 100, 100.5]
    C = [95, 98, 94, 100.5, 99, 95, 100.2, 100.8, 101]
    ev, brk = run(H, L, C)
    kinds = [(x["a"], x["e"], x["kind"], x["n"]) for x in ev]
    assert kinds[0] == (1, 1, "test (değmeden)", 1)
    # candle 2 moved away (93 <= 95); candle 3 closes above, 4 back below: a 2-candle SFP, its extreme the higher high
    assert kinds[1] == (3, 4, "SFP 2 mum", 2) and ev[1]["ext"] == 101.5
    # candle 5 moves away, 6 and 7 close above: break at 7
    assert brk == 7 and len(ev) == 2


def test_close_beyond_before_moving_away_counts_again():
    # wick SFP at 1, then (no move away) a close above at 2 and back at 3: a second event, not ignored
    ev, brk = run([94, 101, 100.6, 99], [93, 97, 99, 97], [94, 98, 100.3, 98])
    assert [(x["a"], x["e"], x["kind"]) for x in ev] == [(1, 1, "SFP fitil"), (2, 3, "SFP 2 mum")]
    assert brk is None


def test_events_flip_retest_long_after_break():
    # a top level 100 known at t0; price moves away, breaks it (two closes above), comes back to 100 from above and holds: flip, long
    idx = pd.date_range("2026-01-01", periods=10, freq="1h", tz="UTC")
    D = pd.DataFrame({"open": 0.0, "high": [96, 95, 101, 102, 104, 103, 100.4, 104, 106, 107],
                      "low": [94, 93, 99, 100.5, 102, 101.5, 99.6, 101, 104, 105],
                      "close": [95, 94, 100.6, 101.5, 103, 102, 101, 103.5, 105, 106]}, index=idx)
    fr = Frame("1h", D)
    fr.tol = np.full(len(D), 1.0)
    fr.atr = np.full(len(D), 2.0)
    ev = events(fr, [Level("1h", "pivot", 100.0, True, idx[0])])
    assert list(ev["phase"]) == ["flip"]
    r = ev.iloc[0]
    assert (r.a, r.e, r.kind, r.side, r.since) == (6, 6, "SFP fitil", 1, 3)          # low 99.6 under 100, close 101 above: long
    assert r.ext == 99.6 and abs(r.brk - 0.75) < 1e-9                                  # break close 101.5 = 0.75 ATR beyond


def test_pivot_known_only_after_five_candles():
    idx = pd.date_range("2026-01-01", periods=13, freq="1h", tz="UTC")
    h = [1, 2, 3, 4, 5, 9, 5, 4, 3, 2, 1, 1, 1]
    D = pd.DataFrame({"open": 0.0, "high": h, "low": [x - 0.5 for x in h], "close": h}, index=idx)
    tops = [v for v in levels("1h", D) if v.top and v.source == "pivot"]
    assert [(v.price, v.known) for v in tops] == [(9.0, idx[11])]          # pivot at 5, confirmed by candle 10, known at its close
