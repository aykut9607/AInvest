"""Inner structure of a wave (ELLIOTT.md E-05, E-06, E-08, E-32, E-40): does a leg subdivide into five or into three?

A leg between two swing points of one degree is split by the swing points of the degree below (a lower timeframe, ATR x 3),
using only the lower swings confirmed by the moment asked about. The sequence start - inner points - end is cleaned so that it
alternates (two highs in a row keep the higher one), then:
  1 sub-leg            "?"   (no subdivision visible at this degree)
  3 sub-legs           "3"   corrective
  5, 7, 9 ... sub-legs  "5"  if some grouping into 0-1-2-3-4-5 passes the impulse hard rules (each label the extreme of its
                             stretch, E-01 to E-04), "5d" if only a contracting diagonal passes, otherwise "3" (a combination)
  even count           "?"
Prices only: a "5" means the rules allow a five here, not that it is one.
"""

from __future__ import annotations

import itertools
from collections.abc import Sequence

import numpy as np
import pandas as pd

from signals.rules.elliott_check import check_diagonal, check_impulse
from signals.structure.pivots import HIGH
from signals.structure.zigzag import zigzag


def _alternate(seq: list[tuple[str, float]]) -> list[tuple[str, float]]:
    out: list[tuple[str, float]] = []
    for kind, price in seq:
        if out and out[-1][0] == kind:
            better = price > out[-1][1] if kind == HIGH else price < out[-1][1]
            if better:
                out[-1] = (kind, price)
        else:
            out.append((kind, price))
    return out


def classify(prices: Sequence[float]) -> str:
    """prices: start, inner turning points, end (alternating)."""
    n = len(prices) - 1
    if n < 3 or n % 2 == 0:
        return "?"
    if n == 3:
        return "3"
    up = prices[-1] > prices[0]
    v = [p if up else -p for p in prices]
    inner = range(1, n)
    found_diag = False
    for a, b, c, d in itertools.combinations(inner, 4):
        if a % 2 == 0 or b % 2 == 1 or c % 2 == 0 or d % 2 == 1:
            continue                                        # 1 and 3 are tops (odd), 2 and 4 bottoms (even) in v-space
        idx = [0, a, b, c, d, n]
        # each label the extreme of its stretch
        if v[a] < max(v[0:b + 1]) or v[b] > min(v[a:c + 1]) or v[c] < max(v[b:d + 1]) or v[d] > min(v[c:n + 1]):
            continue
        if v[n] < max(v[d:n + 1]):
            continue
        pts = [prices[i] for i in idx]
        if check_impulse(pts).possible:
            return "5"
        if not found_diag and check_diagonal(pts).possible:
            found_diag = True
    return "5d" if found_diag else "3"


class Inner:
    """Lower-degree swings of one timeframe, to type legs of the degree above."""

    def __init__(self, sub: pd.DataFrame, candles_fn, mult: float = 3.0) -> None:
        pts = zigzag(candles_fn(sub), mult)
        step = sub.index[1] - sub.index[0]
        self.time = np.array([sub.index[p.index] for p in pts])
        self.known = np.array([sub.index[p.confirmed_at] + step for p in pts])
        self.kind = [p.kind for p in pts]
        self.price = np.array([p.price for p in pts])

    def leg(self, t0: pd.Timestamp, k0: str, p0: float, t1: pd.Timestamp, k1: str, p1: float,
            main_step: pd.Timedelta, by: pd.Timestamp) -> str:
        """Type of the leg from (t0, p0) to (t1, p1); t0 / t1 = open times of the main-degree candles of its ends."""
        m = (self.time >= t0 + main_step) & (self.time < t1) & (self.known <= by)
        seq = [(k0, p0)] + [(self.kind[i], float(self.price[i])) for i in np.flatnonzero(m)] + [(k1, p1)]
        # inner points beyond the ends are not inside this leg
        lo, hi = min(p0, p1), max(p0, p1)
        seq = [seq[0]] + [s for s in seq[1:-1] if lo <= s[1] <= hi] + [seq[-1]]
        seq = _alternate(seq)
        if seq[-1][0] != k1:
            return "?"
        return classify([p for _, p in seq])
