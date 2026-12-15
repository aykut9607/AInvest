import numpy as np
import pandas as pd
import pytest

from signals.data.perp_frames import frame
from signals.divergence.measure import LONG, SHORT
from signals.live import v1
from signals.live.div_gate import FRAMES, LOWER, WINDOW, Gate

T0 = pd.Timestamp("2026-01-05", tz="UTC")


def _bars(n: int = 20 * 288, seed: int = 4) -> pd.DataFrame:
    """A random walk of 5m bars with every column perp_frames.frame reads."""
    rng = np.random.default_rng(seed)
    close = 50_000 * np.exp(np.cumsum(rng.normal(0, 0.0025, n)))
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.002, n))
    low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.002, n))
    volume = rng.uniform(50, 150, n)
    buy = volume * rng.uniform(0.3, 0.7, n)
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume, "buy_volume": buy,
                         "sell_volume": volume - buy, "quote_volume": volume * close, "buy_quote_volume": buy * close,
                         "trades": rng.integers(100, 1000, n)}, index=pd.date_range(T0, periods=n, freq="5min"))


def _frames(bars: pd.DataFrame) -> dict:
    return {f: frame(bars, f) for f in ("5m", *FRAMES)}


def _gate(highs, lows, events: dict[int, list[tuple[int, float, float]]]) -> Gate:
    """A gate on hand-made 5m highs / lows (one bar per 5 minutes from 0 s) and hand-made events (pos, extreme, armed)."""
    g = Gate.__new__(Gate)
    g.t5 = np.arange(len(highs)) * 300.0
    g.h5, g.l5 = np.asarray(highs, float), np.asarray(lows, float)
    g.events = {s: pd.DataFrame(events.get(s, []), columns=["pos", "extreme", "armed"]) for s in (SHORT, LONG)}
    return g


@pytest.fixture(scope="module")
def market():
    bars = _bars()
    return bars, _frames(bars), Gate(_frames(bars))


def test_h_and_hl_are_never_gated_and_an_own_divergence_passes():
    g = _gate([100.0] * 10, [99.0] * 10, {})
    assert g.passes("H", 1500.0, SHORT) and g.passes("HL", 1500.0, LONG)
    assert not g.passes("v1", 1500.0, SHORT)
    assert g.passes("M2 golden", 1500.0, LONG, own=True) and g.passes("M1 Pazartesi", 1500.0, SHORT, own=True)
    assert not g.passes("M2 golden", 1500.0, LONG, own=False)


def test_a_short_event_counts_while_the_price_stays_below_its_extreme():
    highs = [100, 101, 105, 103, 104, 104.9, 102]
    g = _gate(highs, [h - 1 for h in highs], {SHORT: [(2, 105.0, 900.0)]})
    assert g.passes("v1", 7 * 300.0, SHORT)                 # up to bar 6 nothing went above 105
    assert not g.passes("v1", 7 * 300.0, LONG)              # an event only opens its own direction


def test_a_short_event_is_spent_once_the_price_goes_above_its_extreme():
    highs = [100, 101, 105, 103, 105.5, 102, 101]
    g = _gate(highs, [h - 1 for h in highs], {SHORT: [(2, 105.0, 900.0)]})
    assert not g.passes("v1", 7 * 300.0, SHORT)


def test_a_long_event_mirrors_the_short_one():
    lows = [100, 99, 95, 97, 96, 95.1, 98]
    g = _gate([v + 1 for v in lows], lows, {LONG: [(2, 95.0, 900.0)]})
    assert g.passes("M1 Pazartesi", 7 * 300.0, LONG)
    lows[4] = 94.0
    g = _gate([v + 1 for v in lows], lows, {LONG: [(2, 95.0, 900.0)]})
    assert not g.passes("M1 Pazartesi", 7 * 300.0, LONG)


def test_an_event_is_usable_only_inside_the_window_and_after_it_is_armed():
    n = WINDOW // 300 + 20
    highs = np.full(n, 100.0)
    highs[2] = 110.0
    g = _gate(highs, highs - 1, {SHORT: [(2, 110.0, 900.0)]})
    assert not g.event_before(600.0, SHORT)                 # not armed yet
    assert g.event_before(900.0 + WINDOW, SHORT)            # the last second of the window
    assert not g.event_before(900.0 + WINDOW + 300, SHORT)  # too old


def test_every_event_is_a_both_indicator_divergence_at_an_hour_extreme(market):
    _, F, gate = market
    five = F["5m"]
    hour = five.index.floor("1h")
    assert sum(len(e) for e in gate.events.values()) > 0
    for side, e in gate.events.items():
        for pos, extreme, armed in e.itertuples(index=False):
            t = five.index[int(pos)]
            col = "high" if side == SHORT else "low"
            assert extreme == five[col].iloc[int(pos)]
            # the extreme beats the previous hour and nothing in its hour before the arming went beyond it
            prev = five[hour == t.floor("1h") - pd.Timedelta("1h")][col]
            known = five[(hour == t.floor("1h")) & (five.index < pd.Timestamp(armed, unit="s", tz="UTC"))][col]
            assert (extreme > prev.max()) if side == SHORT else (extreme < prev.min())
            assert (extreme >= known.max()) if side == SHORT else (extreme <= known.min())
            # some frame's candle closing at `armed` and holding the extreme has an RSI and a CVD divergence
            ok = False
            for g in FRAMES:
                G = F[g]
                j = np.flatnonzero((G.index <= t) & (G.index + pd.Timedelta(g.replace("m", "min").replace("1h", "60min")) == pd.Timestamp(armed, unit="s", tz="UTC")))
                if len(j) and all(v1.divergence(G, F[LOWER[g]], j, ind, side)[0] for ind in ("rsi", "cvd")):
                    ok = True
            assert ok


def test_the_events_known_at_a_cut_are_the_same_with_more_data(market):
    """The live pass sees only closed bars: cutting the data must not change any event armed before the cut."""
    bars, _, full = market
    cut = T0 + pd.Timedelta(days=12, hours=7, minutes=25)
    part = Gate(_frames(bars[bars.index < cut]))
    for side in (SHORT, LONG):
        f = full.events[side]
        f = f[f.armed <= cut.timestamp()].reset_index(drop=True)
        p = part.events[side].reset_index(drop=True)
        assert len(f) > 0
        pd.testing.assert_frame_equal(f, p, check_dtype=False)
