"""trigger_v2.leg_arrays: the 4h leg in use at each 15m close (M2 golden's window, H / HL's "no 4h leg")."""

import numpy as np
import pandas as pd

from signals.divergence import trigger_v2
from signals.divergence.measure import LONG, SHORT

T0 = pd.Timestamp("2026-12-10 00:00", tz="UTC")


def frames(n15: int = 48):
    T = pd.DataFrame({"high": 1.0, "low": 1.0, "close": 1.0}, index=pd.date_range(T0, periods=n15, freq="15min"))
    S = pd.DataFrame({"high": 1.0, "low": 1.0, "close": 1.0}, index=pd.date_range(T0, periods=n15 // 16, freq="4h"))
    return T, S


def test_the_last_leg_stays_in_use_up_to_the_newest_15m_candle(monkeypatch):
    # live, 10 Dec 2026: the last 4h candle closed at 08:00 and confirmed a LONG leg; the 15m candles after it (data until 12:00)
    # must be in its window, not only the candle that closed at 08:00 (the M2 fill at 09:00 was never seen in time)
    T, S = frames()
    start = T0 + pd.Timedelta("8h")
    monkeypatch.setattr(trigger_v2, "windows", lambda S, s: [
        {"side": SHORT, "one": 10.0, "zero": 5.0, "start": T0 + pd.Timedelta("4h"), "stop": start},
        {"side": LONG, "one": 5.0, "zero": 9.0, "start": start, "stop": start}])
    one, zero = trigger_v2.leg_arrays(T, S, "4h", LONG)
    closes = T.index + pd.Timedelta("15min")
    assert np.isnan(one[closes < start]).all()
    assert (one[closes >= start] == 5.0).all() and (zero[closes >= start] == 9.0).all()


def test_a_leg_with_a_next_turning_point_ends_there(monkeypatch):
    # an earlier leg is closed by the next confirmed turning point (the replay on past data: unchanged)
    T, S = frames()
    a, b = T0 + pd.Timedelta("4h"), T0 + pd.Timedelta("8h")
    monkeypatch.setattr(trigger_v2, "windows", lambda S, s: [
        {"side": SHORT, "one": 10.0, "zero": 5.0, "start": a, "stop": b},
        {"side": LONG, "one": 5.0, "zero": 9.0, "start": b, "stop": b}])
    one, _ = trigger_v2.leg_arrays(T, S, "4h", SHORT)
    closes = T.index + pd.Timedelta("15min")
    assert (one[(closes >= a) & (closes <= b)] == 10.0).all()
    assert np.isnan(one[closes > b]).all()
