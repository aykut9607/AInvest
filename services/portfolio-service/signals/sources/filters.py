"""Entry filters found in the deep look of 5 Dec 2026 (`deep_trades.py`, `step_filters.py`, `step_npoc_path.py`).

  npoc   (variant A) no v1 trade when a naked daily POC is within NPOC_CUT of the entry. Measured: a naked daily POC below a v1 short
         acts as support before 1.5R (29 trades, 31 % won, -4.7R in 3 years). Threshold = the lower tercile of the discovery years.
  lstop  (variant B, adds to A) no v1 / H trade when the big accounts' long / short ratio (Binance top traders, positions) is at or under
         LSTOP_CUT (lower tercile of the discovery years).
  wick   (variant C, adds to B; step 30-31, 6 Dec 2026, research rule N-25) no trade of any setup when the signal candle's wick on the
         trade's side (upper for a short, lower for a long) is at least WICK_CUT of its range. Measured: such trades won 45 % vs 62 % in
         the discovery years and 50 % vs 65 % in the last year; in the live code's replay at the same drawdown, skipping them raised the
         account AND the win rate in the last 3 years and the last year (luck 1 / 12 in both).
All use only data known at the entry (a POC is naked from its day's close until it is traded through; the ratio is the last 5m print; the
signal candle has closed).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.sources.npoc_test import first_touch, profile_poc

NPOC_CUT = 0.0186
LSTOP_CUT = 1.351
WICK_CUT = 0.5


LS_WINDOW, LS_Q = "30D", 1 / 3
_ls_cache: dict = {}


def ls_top_low(times) -> np.ndarray:
    """True where the big accounts' long / short ratio (last 5m print) is at or under the lower tercile of its own last 30 days (step 35,
    6 Dec 2026). The same idea as LSTOP_CUT (the lower tercile of the discovery years), but relative: the ratio's level drifts over the
    years (median ~1.4 in 2020-2023, ~1.8 in 2024-2026), so a fixed level removed most signals of the old years."""
    from signals.sources.m45_all import metrics
    s = metrics().sum_toptrader_long_short_ratio.dropna()
    key = (len(s), s.index[0], s.index[-1])
    if key not in _ls_cache:
        _ls_cache.clear()
        _ls_cache[key] = s.rolling(LS_WINDOW).quantile(LS_Q)
    q = _ls_cache[key]
    pos = s.index.searchsorted(pd.DatetimeIndex(times), side="right") - 1
    ok = pos >= 0
    p = np.maximum(pos, 0)
    return ok & (s.to_numpy()[p] <= q.to_numpy()[p])


def wick_share(G: pd.DataFrame, times, short) -> np.ndarray:
    """The wick on the trade's side of the candles of G opening at `times`, as a share of their range (NaN for a flat or missing candle).
    short: one bool per time (True: the upper wick, False: the lower one)."""
    C = G.reindex(pd.DatetimeIndex(times))
    rng = (C.high - C.low).where(lambda r: r > 0).to_numpy()
    body_hi = np.maximum(C.open.to_numpy(), C.close.to_numpy())
    body_lo = np.minimum(C.open.to_numpy(), C.close.to_numpy())
    upper, lower = (C.high.to_numpy() - body_hi) / rng, (body_lo - C.low.to_numpy()) / rng
    return np.where(np.asarray(short, dtype=bool), upper, lower)


def wick_drop(G: pd.DataFrame, times, short) -> np.ndarray:
    """True where the trade is skipped by the wick filter (N-25)."""
    return np.nan_to_num(wick_share(G, times, short), nan=0.0) >= WICK_CUT


def naked_pocs(bars5: pd.DataFrame) -> pd.DataFrame:
    """Every UTC day's volume POC (perp 15m): when it became known (the day's close) and when it was first traded through."""
    P15 = frame(bars5, "15m")
    lo, hi, vol = P15.low.to_numpy(), P15.high.to_numpy(), P15.volume.to_numpy()
    rows = []
    for _, idx in pd.Series(np.arange(len(P15)), index=P15.index.floor("1D")).groupby(level=0):
        ii = idx.to_numpy()
        if len(ii) < 90:
            continue
        s_, e_ = ii[0], ii[-1] + 1
        x = profile_poc(lo[s_:e_], hi[s_:e_], vol[s_:e_])
        k = first_touch(lo, hi, x, e_) if e_ < len(lo) else -1
        rows.append((P15.index[e_ - 1] + pd.Timedelta("15min"), P15.index[k] if k >= 0 else pd.Timestamp.max.tz_localize("UTC"), x))
    return pd.DataFrame(rows, columns=["known", "touched", "poc"])


def npoc_distance(times: pd.Series, prices: np.ndarray, pk: pd.DataFrame) -> np.ndarray:
    out = []
    for t, p in zip(times, prices):
        live = pk[(pk.known <= t) & (pk.touched > t)].poc.to_numpy()
        out.append(float(np.abs(live / p - 1).min()) if len(live) else np.nan)
    return np.array(out)


def ls_top_at(times: pd.Series) -> np.ndarray:
    from signals.sources.m45_all import metrics
    M = metrics()
    pos = M.index.searchsorted(times, side="right") - 1
    return np.where(pos >= 0, M.sum_toptrader_long_short_ratio.to_numpy()[np.maximum(pos, 0)], np.nan)


OPP_WINDOW = pd.Timedelta("24h")       # N-36 (steps 39-40, accepted 6 Dec 2026)
OPP_BOOST = 1.5
HOUR_SETUPS = ("H", "HL")              # decided at the close of a 1h candle; every other setup at the close of a 15m candle


def opposite_recent(X: pd.DataFrame) -> np.ndarray:
    """N-36: for each trade of the algorithm (time = signal candle open, src, long), did ANOTHER trade of the algorithm open in the
    opposite direction within OPP_WINDOW before (or at) this one? Only earlier trades are used. With an `opened` column (combine4, 7 Dec
    2026) that is the moment the trade opened: for M2 golden its first fill, not the leg's confirmation (an M2 limit order that fills hours
    later was not known as a trade before it filled; the live engine only sees opened trades)."""
    if "opened" in X:
        dt = pd.DatetimeIndex(X.opened)
    else:
        dt = pd.DatetimeIndex(X.time + X.src.map(lambda s: pd.Timedelta("1h") if s in HOUR_SETUPS else pd.Timedelta("15min")))
    t = dt.as_unit("ns").asi8
    dirs = X.long.to_numpy().astype(bool)
    order = np.argsort(t, kind="stable")
    ts = t[order]
    out = np.zeros(len(X), dtype=bool)
    for i in range(len(X)):
        lo, hi = np.searchsorted(ts, t[i] - OPP_WINDOW.value, side="left"), np.searchsorted(ts, t[i], side="right")
        js = order[lo:hi]
        js = js[js != i]
        out[i] = bool((dirs[js] != dirs[i]).any())
    return out


BODY_MAX = 0.25                        # N-54 (steps 43-45, accepted 7 Dec 2026)
BODY_BOOST = 1.5


def small_body(X: pd.DataFrame, D15: pd.DataFrame, H1: pd.DataFrame) -> np.ndarray:
    """N-54: the signal candle's body (|close - open|) is at most BODY_MAX of its range. The signal candle is the 1h candle opening at
    X.time for H / HL and the 15m one for every other setup (all known at the decision, its close). Flat or missing candle -> False."""
    hour = X.src.isin(HOUR_SETUPS).to_numpy()
    out = np.zeros(len(X), dtype=bool)
    for m, G in ((hour, H1), (~hour, D15)):
        if not m.any():
            continue
        C = G.reindex(pd.DatetimeIndex(X.time[m]))
        rng = (C.high - C.low).where(lambda r: r > 0)
        share = ((C.close - C.open).abs() / rng).to_numpy()
        out[m] = np.nan_to_num(share, nan=1.0) <= BODY_MAX
    return out
