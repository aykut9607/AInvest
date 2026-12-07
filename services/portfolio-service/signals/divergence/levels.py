r"""The life of a level: test, SFP, break, S/R flip retest (Aykut, 29 Nov 2026). One code for the SFP and the S/R flip backtests.

Level = a swing end of a level frame L, known only once it is confirmed:
  pivot  the highest high (lowest low) of 5 candles each side, known at the close of the 5th candle after it;
  swing  a zigzag turning point (swings.TURN %), known at the close of its confirming candle.
Everything else is read on the trade frame F, candle by candle, at the closes (nothing after a close is used). For a top level
(resistance above the price), mirrored for a bottom level:
  tol      = 0.3 ATR(14) of F (the previous candle's)
  approach = a candle whose high comes within tol of the level
  test     the approach candle closes back below the level:  high < level  -> "test (değmeden)"   (it held without a touch)
                                                             high >= level -> "SFP fitil"          (swept with the wick, closed back)
  SFP 2 mum   it closes above, the NEXT candle closes back below -> entry at that next close
  break       two closes in a row above the level -> the level flips: it is now support, the same rules from above ("flip ...")
  a flip that is broken back (two closes below) is dead.
After an event the level counts again only once price moved away (X(F) / 2 % from the level) or closed beyond it; a close beyond before
that is handled like an approach (SFP 2 mum or break). A level lives 300 candles of L (its own frame), a flip as long as the level.
Trade side: a test or SFP of a top level = short (N.U), its flip retest = long (P.U); mirrored for a bottom level.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.divergence.backtest2 import closes
from signals.divergence.measure import LONG, SHORT
from signals.divergence.signal_success import X
from signals.divergence.swings import TURN, zigzag_confirmed

SPAN = {"5m": 5, "15m": 15, "30m": 30, "45m": 45, "1h": 60, "2h": 120, "4h": 240, "6h": 360, "8h": 480, "12h": 720, "1d": 1440,
        "3d": 4320, "1w": 10080}          # minutes
LEVEL_FRAMES = ("1h", "4h", "1d", "1w")
PIVOT = 5
LIFE = 300          # candles of the level frame
TOL_ATR = 0.3


def level_frames(F: str) -> list[str]:
    """F's own frame and the level frames at least 1/8 of F (a 1w turn: 1d and 1w levels; a 15m trade: 15m, 1h, 4h, 1d, 1w)."""
    return sorted({F} | {L for L in LEVEL_FRAMES if SPAN[L] * 8 >= SPAN[F]}, key=SPAN.get)


def atr(D: pd.DataFrame, n: int = 14) -> np.ndarray:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


@dataclass
class Level:
    frame: str
    source: str          # "pivot" / "salınım"
    price: float
    top: bool
    known: pd.Timestamp  # the close of the candle that confirmed it


def levels(L: str, D: pd.DataFrame) -> list[Level]:
    h, l = D["high"].to_numpy(), D["low"].to_numpy()
    ct = closes(D)
    out = []
    k = PIVOT
    if len(D) > 2 * k + 1:
        m = len(h) - 2 * k                                    # candidates i = k ... len - k - 1
        wh, wl = sliding_window_view(h, k), sliding_window_view(l, k)
        left_h, right_h = wh[:m].max(axis=1), wh[k + 1:k + 1 + m].max(axis=1)          # h[i-k:i], h[i+1:i+k+1]
        left_l, right_l = wl[:m].min(axis=1), wl[k + 1:k + 1 + m].min(axis=1)
        mid = np.arange(k, k + m)
        for i in mid[(h[mid] > left_h) & (h[mid] >= right_h)]:
            out.append(Level(L, "pivot", float(h[i]), True, ct[i + k]))
        for i in mid[(l[mid] < left_l) & (l[mid] <= right_l)]:
            out.append(Level(L, "pivot", float(l[i]), False, ct[i + k]))
    if L in TURN:
        for i, kind, conf in zigzag_confirmed(h, l, TURN[L]):
            out.append(Level(L, "salınım", float(h[i] if kind == 1 else l[i]), kind == 1, ct[conf]))
    return out


def _first(fn, a: int, z: int) -> int | None:
    step = 64
    while a < z:
        b = min(z, a + step)
        m = fn(a, b)
        if m.any():
            return a + int(m.argmax())
        a, step = b, step * 2
    return None


def episodes(H, Lo, C, tol, p, start, end, away, armed):
    """A level ABOVE the price (mirror the arrays for one below). -> (events, break candle or None)."""
    ev, n, k = [], 0, start
    while k < end:
        if armed:
            a = _first(lambda i, j: H[i:j] >= p - tol[i:j], k, end)
        else:
            a = _first(lambda i, j: (Lo[i:j] <= p - away) | (C[i:j] > p), k, end)
            if a is not None and not C[a] > p:
                armed, k = True, a + 1
                continue
        if a is None:
            break
        n += 1
        if C[a] <= p:
            kind, e, ext = ("test (değmeden)" if H[a] < p else "SFP fitil"), a, H[a]
        else:
            if a + 1 >= end:
                break
            if C[a + 1] > p:
                return ev, a + 1
            kind, e, ext = "SFP 2 mum", a + 1, max(H[a], H[a + 1])
        ev.append({"a": a, "e": e, "ext": ext, "kind": kind, "n": n})
        armed, k = False, e + 1
    return ev, None


class Frame:
    """F's arrays once."""

    def __init__(self, F: str, D: pd.DataFrame):
        self.F, self.D = F, D
        self.h, self.l, self.c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
        a = atr(D)
        self.atr = np.r_[a[0], a[:-1]]          # the previous candle's: known when the candle opens
        self.tol = TOL_ATR * self.atr
        self.x = X[F]


def events(fr: Frame, lv: list[Level]) -> pd.DataFrame:
    """Every event of every level on F. Columns: a (approach candle), e (entry candle), ext (the extreme to hold), side, kind,
    phase (ilk / flip), n (the how-many-th test of this phase), level, L, source, depth (ATR of F beyond the level; < 0 = short of it),
    brk (flip: how far the breaking close was beyond, ATR), since (flip: candles from the break to the approach)."""
    F, D = fr.F, fr.D
    rows = []
    for v in lv:
        start = int(D.index.searchsorted(v.known, side="left"))
        end = min(len(D), start + max(10, int(LIFE * SPAN[v.frame] / SPAN[F])))
        if start >= end:
            continue
        away = abs(v.price) * fr.x / 200
        for phase in ("ilk", "flip"):
            above = v.top == (phase == "ilk")          # is the level above the price in this phase
            s = 1.0 if above else -1.0
            H, Lo, C = (fr.h, fr.l, fr.c) if above else (-fr.l, -fr.h, -fr.c)
            p = s * v.price
            ev, brk = episodes(H, Lo, C, fr.tol, p, start, end, away, armed=(phase == "flip"))
            side = SHORT if above else LONG
            for x in ev:
                rows.append((x["a"], x["e"], s * x["ext"], side, x["kind"], phase, x["n"], v.price, v.frame, v.source,
                             (x["ext"] - p) / fr.atr[x["a"]], b_atr if phase == "flip" else np.nan, (x["a"] - b_at) if phase == "flip" else -1))
            if brk is None or phase == "flip":
                break
            b_at, b_atr = brk, (C[brk] - p) / fr.atr[brk]
            start = brk + 1
    cols = ["a", "e", "ext", "side", "kind", "phase", "n", "level", "L", "source", "depth", "brk", "since"]
    return pd.DataFrame(rows, columns=cols)
