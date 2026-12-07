r"""Converging trend lines: falling tops against rising bottoms (Aykut, 29 Nov 2026).

Swings = pivots (5 candles each side), each known at the close of the 5th candle after it.
Start = a leg between a bottom and a top that follow each other (either order), at least 2 ATR: the top's wick starts the upper line,
the bottom's wick the lower line. Then, with only the swings known at each moment:
  upper line  from the start top through the later top that keeps every later top under it (the least falling one);
  lower line  from the start bottom through the later bottom that keeps every later bottom above it (the least rising one);
  the upper line must fall and the lower line rise: a top above the start top or a bottom under the start bottom ends the structure.
  The structure is known once both lines have a later swing (confirmed). Before that, a close beyond the start top / bottom ends it.
Break = the first close outside a line once known, before the lines meet and within 300 candles of the start.
  worked = price reaches the START wick of the broken line (up: the start top; down: the start bottom) before a close back inside the
           lines (a fake); the break candle itself counts; a break whose close is already beyond that wick is not counted
  fake   = a close back inside first; then: did price reach the other start wick, or still the first one?
  open   = neither within max(100, 2 x the structure's length) candles
Touches = swings within 0.3 ATR of their line (the two start wicks included). Same break candle and direction from several starts: the
earliest start (the widest structure).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from signals.divergence.levels import atr

PIVOT = 5
TOUCH_ATR = 0.3
MIN_LEG_ATR = 2.0
LIFE = 300
KIND = "düşen tepe + yükselen dip"


def pivots(D: pd.DataFrame, k: int = PIVOT) -> list[tuple[int, int, float]]:
    """[(index, +1 top / -1 bottom, price)] sorted by index; each known at index + k."""
    h, l = D["high"].to_numpy(), D["low"].to_numpy()
    pts = []
    for i in range(k, len(D) - k):
        if h[i] > h[i - k:i].max() and h[i] >= h[i + 1:i + k + 1].max():
            pts.append((i, 1, float(h[i])))
        if l[i] < l[i - k:i].min() and l[i] <= l[i + 1:i + k + 1].min():
            pts.append((i, -1, float(l[i])))
    pts.sort()
    return pts


@dataclass
class Wedge:
    kind: str
    up: tuple[int, float, float]          # (start index, start price, slope per candle)
    lo: tuple[int, float, float]
    start: int
    known: int
    apex: float
    touches: int = 2
    brk: int | None = None
    side: int = 0                          # +1 up, -1 down
    target: float = np.nan
    result: str = ""
    end: int | None = None
    after_fake: str = ""
    width0: float = np.nan                 # the start leg's height
    width_brk: float = np.nan              # between the lines at the break
    points: list = field(default_factory=list)

    def at(self, line: tuple, i) -> np.ndarray:
        return line[1] + line[2] * (np.asarray(i) - line[0])


def grow(D: pd.DataFrame, pv: list, s: int, h, l, c, a) -> Wedge | None:
    """The structure started by the leg pv[s] -> pv[s+1] (a top and a bottom)."""
    p, q = pv[s], pv[s + 1]
    if p[1] == q[1]:
        return None
    top, bot = (p, q) if p[1] == 1 else (q, p)
    if top[2] - bot[2] < MIN_LEG_ATR * a[max(top[0], bot[0])]:
        return None
    start, n = min(top[0], bot[0]), len(D)
    ta, pa, ba, qa = top[0], top[2], bot[0], bot[2]
    su = sl = None
    tops, bots = [top], [bot]
    k = max(ta, bot[0]) + 1          # candles checked so far: up to k - 1
    last = min(n - 1, start + LIFE)
    known = None
    j = s + 2
    while k <= last:
        # the next moment the lines can change: the next pivot's confirmation
        nxt = pv[j][0] + PIVOT if j < len(pv) else n
        seg_end = min(last, nxt - 1)
        if seg_end >= k:
            idx = np.arange(k, seg_end + 1)
            if known is None:
                bad = (c[idx] > pa) | (c[idx] < qa)          # before both lines exist: the start wicks hold
                if bad.any():
                    return None
            else:
                u = pa + su * (idx - ta)
                lw = qa + sl * (idx - ba)
                meet = (u <= lw)
                outside = (c[idx] > u) | (c[idx] < lw)
                stop_at = np.flatnonzero(meet | outside)
                if len(stop_at):
                    b = int(idx[stop_at[0]])
                    if meet[stop_at[0]] and not outside[stop_at[0]]:
                        return None          # the lines met first
                    w = Wedge(KIND, (ta, pa, su), (ba, qa, sl), start, known, ta + (qa + sl * (ta - ba) - pa) / (su - sl))
                    w.brk, w.side = b, (1 if c[b] > u[stop_at[0]] else -1)
                    w.width0, w.width_brk = pa - qa, float(u[stop_at[0]] - lw[stop_at[0]])
                    w.points = [t for t in tops if abs(t[2] - w.at(w.up, t[0])) <= TOUCH_ATR * a[t[0]]] + \
                        [t for t in bots if abs(t[2] - w.at(w.lo, t[0])) <= TOUCH_ATR * a[t[0]]]
                    w.touches = len(w.points)
                    return w
            k = seg_end + 1
        if j >= len(pv) or k > last:
            return None
        # pivot j is now known: update the lines
        i, kd, pr = pv[j]
        j += 1
        if kd == 1 and i > ta:
            if pr >= pa:
                return None          # a top above the start top: not falling tops
            slope = (pr - pa) / (i - ta)
            su = slope if su is None else max(su, slope)
            tops.append((i, kd, pr))
        elif kd == -1 and i > ba:
            if pr <= qa:
                return None
            slope = (pr - qa) / (i - ba)
            sl = slope if sl is None else min(sl, slope)
            bots.append((i, kd, pr))
        if known is None and su is not None and sl is not None:
            known = k
            # every close since the lines' starts must be inside the lines
            iu, il = np.arange(ta, k), np.arange(ba, k)
            if (c[iu] > pa + su * (iu - ta)).any() or (c[il] < qa + sl * (il - ba)).any():
                return None
            if pa + su * (k - ta) <= qa + sl * (k - ba):
                return None
    return None


def find(D: pd.DataFrame) -> list[Wedge]:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    a = atr(D)
    pv = pivots(D)
    found: dict[tuple[int, int], Wedge] = {}
    for s in range(len(pv) - 1):
        w = grow(D, pv, s, h, l, c, a)
        if w is None:
            continue
        w.target = w.up[1] if w.side == 1 else w.lo[1]
        if (c[w.brk] >= w.target) if w.side == 1 else (c[w.brk] <= w.target):
            continue
        key = (w.brk, w.side)
        if key not in found or found[key].start > w.start:
            found[key] = w
    out = sorted(found.values(), key=lambda w: w.brk)
    for w in out:
        judge(w, h, l, c)
    return out


def judge(w: Wedge, h, l, c) -> None:
    n = len(c)
    b = w.brk
    horizon = min(n - 1, b + max(100, 2 * (b - w.start)))
    for k in range(b, horizon + 1):
        reached = (h[k] >= w.target) if w.side == 1 else (l[k] <= w.target)
        if reached:
            w.result, w.end = "başarılı", k
            return
        inside = k > b and ((c[k] <= w.at(w.up, k)) if w.side == 1 else (c[k] >= w.at(w.lo, k)))
        if inside:
            w.result, w.end = "fake", k
            other = w.lo[1] if w.side == 1 else w.up[1]
            for m in range(k, horizon + 1):
                if (h[m] >= w.target) if w.side == 1 else (l[m] <= w.target):
                    w.after_fake = "sonra yine kırılım yönünde başlangıca gitti"
                    return
                if (l[m] <= other) if w.side == 1 else (h[m] >= other):
                    w.after_fake = "ters yönde başlangıca gitti"
                    return
            w.after_fake = "ikisine de gitmedi"
            return
    w.result, w.end = "açık", horizon
