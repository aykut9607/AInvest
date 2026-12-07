r"""Trade management with partial take-profits (Aykut, 30 Nov 2026), in R.

A plan is a list of steps (R level, fraction of the starting position); the last step may have the level inf (a runner with no target).
Stop: -1 R at first; after the first take-profit at the entry (0 R); after each later one at the previous take-profit's level.
Candle order: the stop (as it stood when the candle opened) first, then the take-profits upwards; several may fill on one candle; a moved
stop counts from the next candle. What is still open after `window` candles is closed at the last close.
Paths are in R from the entry: fav = how far price went in the trade's direction (low for a short), adv = against it (high for a short),
cl = the close.
"""

from __future__ import annotations

import numpy as np

INF = float("inf")


def first_from(mask: np.ndarray, start: np.ndarray, strict: bool) -> np.ndarray:
    """Per row, the first column index > start (strict) or >= start where mask is True; mask.shape[1] where none."""
    w = mask.shape[1]
    k = np.arange(w)[None, :]
    ok = mask & ((k > start[:, None]) if strict else (k >= start[:, None]))
    return np.where(ok.any(axis=1), ok.argmax(axis=1), w)


def simulate(fav: np.ndarray, adv: np.ndarray, cl: np.ndarray, plan: list[tuple[float, float]]) -> np.ndarray:
    """Gross R per trade (rows of the path arrays)."""
    n, w = fav.shape
    realized = np.zeros(n)
    rem = np.ones(n)
    stop = np.ones(n)                      # adverse threshold: exit when adv >= stop, at -stop R
    t_prev = np.full(n, -1)
    open_ = np.ones(n, dtype=bool)
    for i, (level, frac) in enumerate(plan):
        ts = first_from(adv >= stop[:, None], t_prev, strict=True)
        tt = first_from(fav >= level, np.maximum(t_prev, 0), strict=False) if level != INF else np.full(n, w)
        stopped = open_ & (ts <= tt) & (ts < w)
        realized[stopped] += rem[stopped] * -stop[stopped]
        filled = open_ & ~stopped & (tt < w)
        timed = open_ & ~stopped & ~filled
        realized[timed] += rem[timed] * cl[timed, -1]
        realized[filled] += frac * level
        rem[filled] -= frac
        new_stop = 0.0 if i == 0 else -plan[i - 1][0]
        stop[filled] = np.minimum(stop[filled], new_stop)
        t_prev = np.where(filled, tt, t_prev)
        open_ = filled & (rem > 1e-9)
    # still open after the last step (the fractions did not add up to 1): stop or the last close
    if open_.any():
        ts = first_from(adv >= stop[:, None], t_prev, strict=True)
        hit = open_ & (ts < w)
        realized[hit] += rem[hit] * -stop[hit]
        rest = open_ & ~hit
        realized[rest] += rem[rest] * cl[rest, -1]
    return realized


def simulate_slow(fav, adv, cl, plan) -> float:
    """One trade, candle by candle (the reference the tests compare with)."""
    realized, rem, stop, step = 0.0, 1.0, 1.0, 0
    for k in range(len(fav)):
        if adv[k] >= stop:
            return realized + rem * -stop
        new_stop = stop
        while step < len(plan) and plan[step][0] != INF and fav[k] >= plan[step][0]:
            realized += plan[step][1] * plan[step][0]
            rem -= plan[step][1]
            new_stop = min(new_stop, 0.0 if step == 0 else -plan[step - 1][0])
            step += 1
            if rem <= 1e-9:
                return realized
        stop = new_stop
    return realized + rem * cl[-1]


def reach(fav: np.ndarray, adv: np.ndarray, level: float) -> np.ndarray:
    """Reached `level` R before the -1 R stop (the stop first on a shared candle)."""
    w = fav.shape[1]
    ts = first_from(adv >= 1.0, np.full(len(fav), -1), strict=True)
    tt = first_from(fav >= level, np.zeros(len(fav), dtype=int), strict=False)
    return (tt < ts) & (tt < w)


def simulate_exit(fav, adv, cl, plan) -> tuple[float, int]:
    """simulate_slow with the candle (0-based in the path) where the last part closed; len(fav) - 1 when it ran to the end."""
    realized, rem, stop, step = 0.0, 1.0, 1.0, 0
    for k in range(len(fav)):
        if adv[k] >= stop:
            return realized + rem * -stop, k
        new_stop = stop
        while step < len(plan) and plan[step][0] != INF and fav[k] >= plan[step][0]:
            realized += plan[step][1] * plan[step][0]
            rem -= plan[step][1]
            new_stop = min(new_stop, 0.0 if step == 0 else -plan[step - 1][0])
            step += 1
            if rem <= 1e-9:
                return realized, k
        stop = new_stop
    return realized + rem * cl[-1], len(fav) - 1
