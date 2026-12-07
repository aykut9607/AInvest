"""sfp_wait.r_trades (vectorised) gives the same R as score_r.simulate (candle by candle) on a random walk, long and short."""

import numpy as np
import pandas as pd

from signals.divergence.measure import LONG, SHORT
from signals.divergence.score_r import simulate
from signals.divergence.sfp_wait import r_trades


def walk(n=3000, seed=3):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * (1 + rng.uniform(0, 0.01, n))
    l = np.minimum(o, c) * (1 - rng.uniform(0, 0.01, n))
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=pd.date_range("2026-01-01", periods=n, freq="1h", tz="UTC"))


def test_same_as_simulate():
    D = walk()
    c = D["close"].to_numpy()
    entry = np.arange(50, 2800, 7)
    for side in (SHORT, LONG):
        stop = c[entry] * (1.02 if side == SHORT else 0.98)
        for cls, half, tgt in (("SCALP_SWING", 0.5, 2.0), ("SCALP", 0.5, 1.0)):
            r, risk = r_trades(D, entry, stop, side, half, tgt)
            want = [simulate(D, int(e), float(s), side, 0.0, cls)["r"] for e, s in zip(entry, stop)]
            assert np.allclose(r, want), (side, cls)
            assert np.allclose(risk, 100 * np.abs(c[entry] - stop) / c[entry])


def test_full_position_one_r():
    D = walk(seed=5)
    c, h, l = D["close"].to_numpy(), D["high"].to_numpy(), D["low"].to_numpy()
    entry = np.arange(50, 2800, 11)
    stop = c[entry] * 1.02
    r, _ = r_trades(D, entry, stop, SHORT, None, 1.0)
    for e, s, got in zip(entry, stop, r):
        px, risk = c[e], s - c[e]
        want = None
        for k in range(e + 1, e + 101):
            if h[k] >= s:
                want = -1.0
                break
            if l[k] <= px - risk:
                want = 1.0
                break
        if want is None:
            want = (px - c[e + 100]) / risk
        assert np.isclose(got, want)
