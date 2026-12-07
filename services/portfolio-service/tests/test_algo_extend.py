import re

import pandas as pd

from signals.live import algo

STEP = 5 * 60 * 1000


def _binance(rows_ms: list[int]):
    """Like futures/data/*: a lone startTime is ignored (the newest `limit` rows); with startTime AND endTime the window is served."""
    calls = []

    def get(url: str):
        calls.append(url)
        q = dict(re.findall(r"(\w+)=([\d.]+)", url.split("?", 1)[1]))
        limit = int(q["limit"])
        if "endTime" in q:
            sel = [t for t in rows_ms if int(q["startTime"]) <= t <= int(q["endTime"])][:limit]
        else:
            sel = rows_ms[-limit:]
        return [{"timestamp": t, "sumOpenInterest": str(t / STEP)} for t in sel]
    return get, calls


def test_extend_fills_the_whole_gap_window_by_window_and_stops():
    t0 = int(pd.Timestamp("2026-11-29 23:55", tz="UTC").timestamp() * 1000)
    stored = pd.Series([1.0], index=pd.to_datetime([t0], unit="ms", utc=True))
    now = t0 + 2000 * STEP                       # 2,000 new rows: four windows of 500
    rows = [t0 + k * STEP for k in range(1, 2001)]
    get, calls = _binance(rows)
    s = algo._extend(stored, get, "openInterestHist", "sumOpenInterest", now_ms=now)
    assert len(s) == 2001 and s.index.is_monotonic_increasing
    assert (s.index.to_series().diff().dropna() == pd.Timedelta("5min")).all()          # no gap
    assert all("endTime=" in u for u in calls) and len(calls) <= 5
