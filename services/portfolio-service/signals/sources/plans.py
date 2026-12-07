"""Exit plans for the research trades of v1 / H / HL (improvement step 3, 5 Dec 2026).

FAR = the far plan (30 % at 1.5R, 30 % at 3R, 20 % at 5R, 20 % at 8R; stop to entry at 1.5R, then to the previous target).
plan_with_front(1.0) = step 3's choice S2: 20 % at 1.0R in front (stop to entry there), the far ladder scaled to the other 80 %.
"""

from __future__ import annotations

import pandas as pd

from signals.divergence.plan_per_setup import FEE, W

FAR = [(1.5, 0.30), (3.0, 0.30), (5.0, 0.20), (8.0, 0.20)]
FAR_STOPS = [0.0, -1.5, -3.0, -5.0]                       # stop (R against the trade) after each target: entry, then the previous one
CHOSEN_FRONT = None   # step 3 chose 1.0 (S2, 20 % at 1R); replaced on 5 Dec 2026 by the entry filters (signals/sources/filters.py),
                      # which reach the same win rate without S2's cost. Set 1.0 to bring S2 back.


def plan_with_front(level: float | None, share: float = 0.20, after: float = 0.0):
    """after = where the stop goes once the front part is taken, in R against the trade (0 = entry, 0.2 = a 0.2R loss on what is left);
    from 1.5R on the far plan's stops (entry, then the previous target)."""
    if level is None:
        return FAR, FAR_STOPS
    plan = [(level, share)] + [(k, u * (1 - share)) for k, u in FAR]
    return plan, [after, 0.0, -1.5, -3.0, -5.0]


def sim(fav, adv, cl, plan, stops) -> tuple[float, int]:
    """R of one trade from its favourable / adverse / close paths (in R units), and the candle where it ended."""
    realized, rem, stop, step = 0.0, 1.0, 1.0, 0
    for k in range(len(fav)):
        if adv[k] >= stop:
            return realized + rem * -stop, k
        new_stop = stop
        while step < len(plan) and fav[k] >= plan[step][0]:
            realized += plan[step][1] * plan[step][0]
            rem -= plan[step][1]
            new_stop = min(new_stop, stops[step])
            step += 1
            if rem <= 1e-9:
                return realized, k
        stop = new_stop
    return realized + rem * cl[-1], len(fav) - 1


def trades(D: pd.DataFrame, js: list[int], room: float, plan, stops, side: int = -1, max_stop: float = 5.0) -> pd.DataFrame:
    """One trade at a time; side -1 = short above the signal's high (v1, H), +1 = long under its low (HL). Entry at the signal close."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        risk = (h[j] * (1 + room / 100) - px) if side == -1 else (px - l[j] * (1 - room / 100))
        if risk <= 0 or 100 * risk / px > max_stop:
            continue
        k = slice(j + 1, j + 1 + W)
        fav, adv = ((px - l[k]) / risk, (h[k] - px) / risk) if side == -1 else ((h[k] - px) / risk, (px - l[k]) / risk)
        r, e = sim(fav, adv, (px - c[k]) / risk * (1 if side == -1 else -1), plan, stops)
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px), "exitTime": D.index[j + 1 + e] + (D.index[1] - D.index[0]),
                    "entry": float(px), "riskPct": float(100 * risk / px), "dir": side})
    return pd.DataFrame(out)
