r"""Elliott scenario tracking ("which path are we on?", Aykut 5 Dec 2026), causal: only swings known at the moment are used.

Each time a new swing point of a degree is confirmed, scenarios are built from the last swings:
  impulse   a running 0-4 (our detector)        -> wave-5 zone; dead if price enters wave 1's territory (E-04)
  abc       S-A-B (zigzag or flat)              -> C zone; dead if price goes beyond S (E-31)
  after5    a complete five                     -> the correction's 0.382-0.618 retracement zone; dead beyond the end of 5
  wxyxz     S-W-X1-Y-X2 (Y beyond W, X2 inside) -> Z = W (+-1.5 %); dead beyond X1
A scenario lives until it is dead, it reaches its zone ("touch") or 200 candles pass. The alive scenarios of a degree are ranked
by their fit: the first is the main path, the others are alternatives; when the main one dies the next becomes the main
one (the switch to the alternative). A touch records whether it was the main path or an alternative at that moment.
Every scenario has a control twin: the same zone moved 5-15 % (randomly up or down), tracked the same way.

Completed 5 Dec 2026 night (ELLIOTT-ANALIZ.md 8: the weak points), all optional so the old behaviour stays the default:
  inner      (E-05 / E-06) an `Inner` of the degree below types every wave of the scenario with the lower swings known at its birth:
             motive waves (1, 3, 5; A of a zigzag) must subdivide into five ("5", wave 1 / A may be "5d"; wave 3 must be "5"),
             corrective ones (2, 4, B, W, X, Y) must not. Scenario.inner = "ok" / "bad" (a known type breaks it) / "?" (a type unknown).
             Scenarios are tagged, not dropped, so a test can compare; the control twin carries its real scenario's tag.
  recency    the main path = the most recently born alive scenario (fit breaks ties): an old structure stops leading once a newer
             one exists. Both ranks are kept at a touch (rank = by fit, as before; rank_recent = by recency).
  log_over   lengths and ratios in the log scale when the scenario's swings span more than this share (0.25 = 25 %), E-G7.
The degree consistency (a 4h scenario against the 1d main path) is judged by the caller from both degrees' tables (born / end).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from signals.patterns.elliott import IMPULSE, UP, abc_counts, impulse_counts
from signals.sources.ev_elliott import candles
from signals.structure.pivots import HIGH
from signals.structure.zigzag import SwingPoint, zigzag

LIFE = 200


@dataclass
class Scenario:
    kind: str
    degree: str
    real: bool
    born: int                  # candle index at which it is known
    dir: int                   # +1: the zone is above (price expected to rise into it), -1: below
    lo: float
    hi: float
    invalid: float
    fit: float
    end: int | None = None
    how: str | None = None     # "touch", "dead", "expired"
    rank: int | None = None    # 0 = main path at the touch, 1+ = alternative
    inner: str = "?"           # "ok" / "bad" / "?" (inner structure of its waves, when an Inner is given)
    rank_recent: int | None = None   # the rank at the touch when the main path is the most recent scenario


FIVE = {"5", "5d"}


def _judge(types: list[str], motive: list[int], wave3: int | None = None) -> str:
    """types of the legs in order; motive = indexes of the legs that must be fives (the others must not be)."""
    if not types:
        return "?"
    unknown = False
    for i, t in enumerate(types):
        if t == "?":
            unknown = True
            continue
        if i in motive:
            if t not in FIVE or (i == wave3 and t != "5"):
                return "bad"
        elif t in FIVE:
            return "bad"
    return "?" if unknown else "ok"


def _specs(pts: list[SwingPoint], ty=None, log_over: float | None = None) -> list[dict]:
    """Scenarios ending at the last confirmed point. ty(a, b) = the inner type of the leg pts[a] -> pts[b] (None: not judged)."""
    out = []
    last = pts[-1]
    n = len(pts)

    def lg(k: int) -> bool:
        ps = [p.price for p in pts[-k:]]
        return log_over is not None and max(ps) / min(ps) - 1 > log_over

    def legs(k: int) -> list[str]:
        return [] if ty is None else [ty(n - k + i, n - k + i + 1) for i in range(k - 1)]

    for c in impulse_counts(pts[-5:], log=lg(5)) if len(pts) >= 5 else []:
        if not c.complete and c.points[-1] is last and c.wave5_zone is not None:
            d = 1 if c.direction == UP else -1
            out.append({"kind": "impulse", "dir": d, "lo": c.wave5_zone.low, "hi": c.wave5_zone.high,
                        "invalid": c.points[1].price, "fit": c.fit, "inner": _judge(legs(5), [0, 2], 2)})
    for c in abc_counts(pts[-3:], log=lg(3)) if len(pts) >= 3 else []:
        if len(c.points) == 3 and c.c_zone is not None:
            d = -1 if c.points[0].kind == HIGH else 1
            a, b = legs(3) or ["?", "?"]
            # A: a five (zigzag) or a three (flat); B never a five
            judged = "?" if ty is None else ("bad" if b in FIVE else ("?" if "?" in (a, b) else "ok"))
            out.append({"kind": "abc", "dir": d, "lo": c.c_zone.low, "hi": c.c_zone.high, "invalid": c.points[0].price, "fit": c.fit,
                        "inner": judged})
    for c in impulse_counts(pts[-6:], log=lg(6)) if len(pts) >= 6 else []:
        if c.complete and c.kind == IMPULSE and c.points[-1] is last:
            p0, p5 = c.points[0].price, c.points[5].price
            a, b = p5 - 0.382 * (p5 - p0), p5 - 0.618 * (p5 - p0)
            out.append({"kind": "after5", "dir": -1 if p5 > p0 else 1, "lo": min(a, b), "hi": max(a, b), "invalid": p5,
                        "fit": 0.9 * c.fit, "inner": _judge(legs(6), [0, 2, 4], 2)})
    if len(pts) >= 5:
        S, W, X1, Y, X2 = pts[-5:]
        down = S.kind == HIGH
        ok = (Y.price < W.price and X1.price < S.price and X2.price < X1.price) if down else \
             (Y.price > W.price and X1.price > S.price and X2.price > X1.price)
        if ok:
            z = X2.price - (S.price - W.price)
            if z > 0:
                out.append({"kind": "wxyxz", "dir": -1 if down else 1, "lo": z * 0.985, "hi": z * 1.015, "invalid": X1.price, "fit": 50.0,
                            "inner": _judge(legs(5), [])})
    return out


def track(df: pd.DataFrame, degree: str, mult: float = 3.0, seed: int = 5, inner=None, log_over: float | None = None) -> list[Scenario]:
    """inner: a patterns.inner.Inner of the degree below (None: not judged); log_over: see the module doc."""
    rng = np.random.default_rng(seed)
    pts = zigzag(candles(df), mult)
    step = df.index[1] - df.index[0]
    H, L, C = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy()
    alive: list[Scenario] = []
    out: list[Scenario] = []
    k = 0
    for i in range(len(df)):
        while k < len(pts) and pts[k].confirmed_at <= i:
            k += 1
            ty = None
            if inner is not None:
                P, by = pts[:k], df.index[i] + step

                def ty(a: int, b: int, P=P, by=by) -> str:
                    return inner.leg(df.index[P[a].index], P[a].kind, P[a].price, df.index[P[b].index], P[b].kind, P[b].price, step, by)
            for sp in _specs(pts[:k], ty, log_over):
                if (sp["dir"] == 1 and not sp["lo"] > C[i]) or (sp["dir"] == -1 and not sp["hi"] < C[i]):
                    continue                                    # zone already reached
                s = Scenario(sp["kind"], degree, True, i, sp["dir"], sp["lo"], sp["hi"], sp["invalid"], sp["fit"], inner=sp.get("inner", "?"))
                for _ in range(20):
                    f = 1 + rng.choice([-1, 1]) * rng.uniform(0.05, 0.15)
                    lo, hi = sp["lo"] * f, sp["hi"] * f
                    if (sp["dir"] == 1 and lo > C[i] and lo > sp["invalid"]) or (sp["dir"] == -1 and hi < C[i] and hi < sp["invalid"]):
                        break
                else:
                    continue
                twin = Scenario(sp["kind"], degree, False, i, sp["dir"], lo, hi, sp["invalid"], sp["fit"], inner=sp.get("inner", "?"))
                alive += [s, twin]
                out += [s, twin]
        still = []
        for s in alive:
            if i <= s.born:
                still.append(s)
                continue
            dead = L[i] <= s.invalid if s.dir == 1 else H[i] >= s.invalid
            touch = H[i] >= s.lo if s.dir == 1 else L[i] <= s.hi
            if dead:
                s.end, s.how = i, "dead"
            elif touch:
                peers = sorted((p for p in alive if p.real == s.real and p.end is None and p.born < i), key=lambda p: -p.fit)
                s.end, s.how, s.rank = i, "touch", next((r for r, p in enumerate(peers) if p is s), None)
                recent = sorted(peers, key=lambda p: (-p.born, -p.fit))
                s.rank_recent = next((r for r, p in enumerate(recent) if p is s), None)
            elif i - s.born > LIFE:
                s.end, s.how = i, "expired"
            if s.end is None:
                still.append(s)
        alive = still
    return out


def frame_table(df: pd.DataFrame, scen: list[Scenario]) -> pd.DataFrame:
    """born = the CLOSE of the candle at which the scenario became known (no earlier use is allowed);
    end = the OPEN of the candle in which it touched / died (the exact touch time comes from lower-timeframe data)."""
    step = df.index[1] - df.index[0]
    rows = []
    for s in scen:
        rows.append({"kind": s.kind, "degree": s.degree, "real": s.real, "born": df.index[s.born] + step, "dir": s.dir, "lo": s.lo,
                     "hi": s.hi, "invalid": s.invalid, "fit": s.fit, "how": s.how, "rank": s.rank, "inner": s.inner,
                     "rank_recent": s.rank_recent, "born_i": s.born,
                     "end": df.index[s.end] if s.end is not None else df.index[-1] + step})
    return pd.DataFrame(rows)


def edge(row) -> float:
    """The price where the zone is first reached."""
    return row.lo if row.dir == 1 else row.hi


