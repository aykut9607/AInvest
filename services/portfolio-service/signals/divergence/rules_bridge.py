r"""Our rule tree (signals/scoring/confirm.py: Elliott, harmonic, SFP, S/R flip, key levels, volume profile, EXT bands, order block, FVG,
supply / demand, breaker, range, candles, trend lines, wedges, trend fib targets, re-short bands) on the new perp data (Aykut, 29 Nov 2026).

The rule tree reads a cache {(asset, frame): [Candle]}; it is built here from data/raw/frames/BTC (Bybit BTCUSD perp, the same candles
as the exchange), the CVD's buy side from the aggressor split. The tags of a candle are those confirm.Frame.structure gives at its
close (it reads nothing after the candle; of the candle itself only the price that is asked).
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from signals.data.candles import TIMEFRAMES, Candle
from signals.divergence.turns import load
from signals.scoring.confirm import Frame, shared_levels

ASSET = "BTCUSDT"          # the rule tree's name for BTC (it switches CVD on); the candles are the perp ones
PAIR = "BTC"               # data/raw/frames/<PAIR>: "BTC" (Bybit BTCUSD) or "BTCBN" (Binance BTCUSDT); set before the first call


def perp_cache() -> dict:
    cache = {}
    for f in TIMEFRAMES:
        try:
            df = load(PAIR, f)
        except FileNotFoundError:
            continue
        cache[(ASSET, f)] = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume, r.buy_volume) for t, r in df.iterrows()]
    return cache


@lru_cache(maxsize=1)
def _shared():
    cache = perp_cache()
    return cache, shared_levels(ASSET, cache)


@lru_cache(maxsize=8)
def frame(f: str) -> Frame:
    cache, shared = _shared()
    return Frame(ASSET, f, cache, shared)


def htf_tags(h: str, when: float, price: float, side: int) -> set[str]:
    """The higher frame's context at a moment `when` (seconds, the close of the signal candle) for a top (bottom) at `price`.
    Only closed candles of h are read: j = the candle forming at `when`, conf = j - 1; the forming extreme is the signal's price.
    Candle patterns of the forming candle cannot be known and are not counted; the Elliott 'iç yapı' tag is dropped (its child-frame
    swings are dated by their start, not by when they were confirmed)."""
    fr = frame(h)
    j = int(np.searchsorted(fr.t, when, side="right")) - 1
    if j < 30:
        return set()
    out = fr.structure(j, j - 1, price, side, when)
    return {t for t in out if "iç yapı" not in t}


def tags(f: str, j: int, price: float, side: int) -> set[str]:
    """The rule tags at candle j of frame f (known at its close), for a top (side -1) or a bottom (side +1) at `price`."""
    fr = frame(f)
    return fr.structure(j, j, price, side, float(fr.t[j]) + fr.span)
