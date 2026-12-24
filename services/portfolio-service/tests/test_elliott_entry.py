"""EW (signals/live/elliott.py) as the live engine sees it: the data ends at the candle that has just closed."""
import numpy as np
import pandas as pd
import pytest

from signals.data.perp_frames import frame
from signals.live import elliott as ew

T0 = pd.Timestamp("2026-01-05", tz="UTC")
CANDLE = pd.Timedelta("15min")


def _bars(days: int, seed: int) -> pd.DataFrame:
    """A random walk of 5m bars with every column perp_frames.frame reads."""
    rng = np.random.default_rng(seed)
    n = days * 288
    close = 50_000 * np.exp(np.cumsum(rng.normal(0, 0.0025, n)))
    open_ = np.r_[close[0], close[:-1]]
    volume = rng.uniform(50, 150, n)
    buy = volume * rng.uniform(0.3, 0.7, n)
    return pd.DataFrame({"open": open_, "high": np.maximum(open_, close) * (1 + rng.uniform(0, 0.002, n)),
                         "low": np.minimum(open_, close) * (1 - rng.uniform(0, 0.002, n)), "close": close, "volume": volume, "buy_volume": buy,
                         "sell_volume": volume - buy, "quote_volume": volume * close, "buy_quote_volume": buy * close,
                         "trades": rng.integers(100, 1000, n)}, index=pd.date_range(T0, periods=n, freq="5min"))


@pytest.fixture(scope="module")
def walk() -> tuple[pd.DataFrame, list]:
    bars = _bars(120, seed=1)
    plans = ew.signals(frame(bars, "1h"), frame(bars, "15m"))
    assert len(plans) >= 3          # otherwise the tests below would check nothing
    return bars, plans


def _live(bars: pd.DataFrame, closed_at: pd.Timestamp) -> list:
    """What run_v1.look gets right after the candle that closes at `closed_at`."""
    seen = bars[bars.index < closed_at]
    return ew.signals(frame(seen, "1h"), frame(seen, "15m"), since=closed_at - CANDLE)


def test_the_entry_is_the_close_of_the_newest_candle(walk):
    """run_v1.look opens a plan only when p.time == closed_at. Until 1e7fdc5 the time was the candle's open: every signal was "missed"."""
    bars, plans = walk
    for p in plans:
        closed_at = pd.Timestamp(p.time, unit="s", tz="UTC")
        found = _live(bars, closed_at)
        assert [x.time for x in found] == [closed_at.timestamp()]
        assert (found[0].direction, found[0].entry, found[0].stop) == (p.direction, p.entry, p.stop)          # nothing read from later candles
        assert found[0].entry == round(float(frame(bars, "15m")["close"][closed_at - CANDLE]), 2)


def test_the_signal_is_new_only_once(walk):
    bars, plans = walk
    for p in plans:
        closed_at = pd.Timestamp(p.time, unit="s", tz="UTC")
        assert p.time not in [x.time for x in _live(bars, closed_at - CANDLE)]
        assert p.time not in [x.time for x in _live(bars, closed_at + CANDLE)]


def test_the_stop_follows_1_5r_behind_the_target(walk):
    """Entry after 1.5R, 1.5R after 3R, 3.5R after 5R (not 3R as in the far plan of v1 / H / HL: ADIMLAR.md, step 52)."""
    for p in walk[1]:
        side, risk = (1 if p.direction == "LONG" else -1), abs(p.entry - p.stop)
        moved = [side * (s["stop_to"] - p.entry) / risk for s in p.steps if s["units"] > 0][:3]
        assert moved == pytest.approx([0.0, 1.5, 3.5], abs=0.01)


def test_the_score_rows_do_not_name_the_setup(walk):
    """The web and mobile print categories[...]["rule"]; the setup codes are internal."""
    for p in walk[1]:
        assert all(c["rule"].count("|") == 2 and "EW" not in c["rule"] for c in p.categories.values())
