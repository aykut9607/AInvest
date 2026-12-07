"""N-25 wick filter (signals/sources/filters.py, step 31-32)."""

import numpy as np
import pandas as pd

from signals.sources import filters


def _candles() -> pd.DataFrame:
    t = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    # 0: upper wick 60 %, 1: lower wick 40 %, 2: no wicks, 3: flat
    return pd.DataFrame({"open": [100, 104, 100, 100], "high": [110, 110, 110, 100],
                         "low": [100, 100, 100, 100], "close": [104, 110, 110, 100]}, index=t)


def test_wick_share_uses_the_trade_side():
    G = _candles()
    w_short = filters.wick_share(G, G.index, np.ones(4, dtype=bool))
    w_long = filters.wick_share(G, G.index, np.zeros(4, dtype=bool))
    assert np.isclose(w_short[0], 0.6) and np.isclose(w_long[0], 0.0)
    assert np.isclose(w_long[1], 0.4) and np.isclose(w_short[1], 0.0)
    assert np.isnan(w_short[3])


def test_wick_drop_threshold_and_missing_candles():
    G = _candles()
    assert filters.wick_drop(G, G.index, [True, True, True, True]).tolist() == [True, False, False, False]
    missing = pd.DatetimeIndex([pd.Timestamp("2030-01-01", tz="UTC")])
    assert filters.wick_drop(G, missing, [True]).tolist() == [False]


def test_opposite_recent_uses_only_earlier_opposite_decisions():
    import pandas as pd
    from signals.sources import filters
    t = pd.to_datetime(["2026-01-01 00:00", "2026-01-01 10:00", "2026-01-02 12:00", "2026-01-01 09:45"], utc=True)
    X = pd.DataFrame({"time": t, "src": ["v1", "M2 golden", "v1", "H"], "long": [False, True, False, False]})
    # decisions: v1 00:15 short; M2 10:15 long; v1 next day 12:15 short; H 10:45 short
    out = filters.opposite_recent(X)
    assert out.tolist() == [False, True, False, True]


def test_small_body_uses_the_setups_own_candle():
    import pandas as pd
    from signals.sources import filters
    t15 = pd.to_datetime(["2026-01-01 00:00", "2026-01-01 00:15"], utc=True)
    D15 = pd.DataFrame({"open": [100, 100], "high": [110, 110], "low": [100, 100], "close": [102, 108]}, index=t15)   # body 20 % / 80 %
    t1h = pd.to_datetime(["2026-01-01 00:00"], utc=True)
    H1 = pd.DataFrame({"open": [100], "high": [110], "low": [100], "close": [109]}, index=t1h)                        # body 90 %
    X = pd.DataFrame({"time": [t15[0], t15[1], t1h[0], pd.Timestamp("2030-01-01", tz="UTC")], "src": ["v1", "M2 golden", "H", "v1"]})
    # the H trade at 00:00 reads the 1h candle (90 %), not the 15m one (20 %); a missing candle is never boosted
    assert filters.small_body(X, D15, H1).tolist() == [True, False, False, False]


def test_engine_sizing_drops_wicks_and_boosts_small_bodies():
    import numpy as np
    import pandas as pd
    from signals.live.algo import _sized
    t = pd.to_datetime(["2026-01-01 00:00", "2026-01-01 00:15", "2026-01-01 00:30"], utc=True)
    # short trades: 1) upper wick 60 % -> dropped; 2) body 20 %, upper wick 40 % -> kept, x 1.5; 3) body 80 % -> kept, x 1
    G = pd.DataFrame({"open": [100, 100, 100], "high": [110, 104, 110], "low": [100, 94, 100], "close": [104, 98, 108]}, index=t)
    drop, k = _sized(G, t, "v1", np.ones(3, dtype=bool))
    assert drop.tolist() == [True, False, False]
    assert k[1:].tolist() == [1.5, 1.0]
