import numpy as np
import pandas as pd

from signals.sources.step42_new_rules4 import round_near, setup_hot


def test_round_near_uses_the_price_scale():
    assert round_near(np.array([90_100.0, 90_500.0, 15_020.0, 15_250.0])).tolist() == [True, False, True, False]


def test_setup_hot_counts_only_trades_closed_before_the_decision():
    t = pd.date_range("2025-01-01", periods=7, freq="1D", tz="UTC")
    X = pd.DataFrame({"time": t, "exitTime": t + pd.Timedelta("12h"), "src": "H", "r": [1, 1, -1, 1, -1, 1, 1.0]})
    dt = pd.DatetimeIndex(X.time)
    hot = setup_hot(X, dt)
    # 6th trade: the 5 before it closed (1, 1, -1, 1, -1) -> 3 wins; 7th: (1, -1, 1, -1, 1) -> 3 wins
    assert hot.tolist() == [False] * 5 + [True, True]
    # if the 5th trade were still open at the 6th decision, the 6th would only see 4 closed trades
    X.loc[4, "exitTime"] = t[6]
    assert setup_hot(X, dt).tolist()[5] is False
