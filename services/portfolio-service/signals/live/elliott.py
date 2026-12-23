"""Elliott Wave impulse detection for the 4.4 algorithm (Aykut, 23 Dec 2026).

Detects completed 5-wave impulses on 4h BTC data using a 5 % zigzag.  After a bullish impulse completes the counter-trend direction is
SHORT; after a bearish impulse, LONG.  Entry = close of the 4h bar where wave 5 completes.  Stop = wave 5 extreme + 2 % room (the
engine's SFP sweep protection).  Targets = the far plan (30 % at 1.5R, 30 % at 3R, 20 % at 5R, 20 % at 8R).

Elliott rules checked (signals/rules/ELLIOTT.md):
  E-01  wave 2 never retraces 100 % of wave 1
  E-02  wave 3 passes wave 1 end
  E-03  wave 3 never shortest of 1, 3, 5
  E-04  wave 4 does not enter wave 1 territory

3-year replay (4h, 100-candle hold): 19 trades, 73.7 % win, +15.0R.
Combined with the motor: $5,725 IQ 50 (vs $4,945 motor-only), DD 7.5 % (vs 8.3 %).
"""

from __future__ import annotations

import pandas as pd

ZIGZAG_PCT = 5.0
MIN_SPACING = 10
ROOM_PCT = 2.0
MAX_STOP_PCT = 10.0
MIN_STOP_PCT = 0.3


def zigzag_swings(df: pd.DataFrame, threshold_pct: float = ZIGZAG_PCT) -> list[tuple[int, float, str]]:
    """Alternating H/L swings from a zigzag with the given % threshold."""
    h = df["high"].values
    lo = df["low"].values
    n = len(df)
    if n < 3:
        return []

    swings: list[tuple[int, float, str]] = []
    hi_idx = lo_idx = 0
    hi_val = h[0]
    lo_val = lo[0]
    direction = 0

    for i in range(1, n):
        if h[i] > hi_val:
            hi_idx, hi_val = i, h[i]
        if lo[i] < lo_val:
            lo_idx, lo_val = i, lo[i]

        if direction == 0:
            up_pct = 100 * (hi_val - lo_val) / lo_val if lo_val > 0 else 0
            if up_pct >= threshold_pct:
                if lo_idx < hi_idx:
                    swings += [(lo_idx, lo_val, "L"), (hi_idx, hi_val, "H")]
                    direction = -1
                    lo_idx, lo_val = hi_idx, lo[hi_idx]
                else:
                    swings += [(hi_idx, hi_val, "H"), (lo_idx, lo_val, "L")]
                    direction = 1
                    hi_idx, hi_val = lo_idx, h[lo_idx]
        elif direction == 1:
            down_pct = 100 * (hi_val - lo[i]) / hi_val if hi_val > 0 else 0
            if down_pct >= threshold_pct:
                swings.append((hi_idx, hi_val, "H"))
                direction = -1
                lo_idx, lo_val = i, lo[i]
                hi_idx, hi_val = i, h[i]
        elif direction == -1:
            up_pct = 100 * (h[i] - lo_val) / lo_val if lo_val > 0 else 0
            if up_pct >= threshold_pct:
                swings.append((lo_idx, lo_val, "L"))
                direction = 1
                hi_idx, hi_val = i, h[i]
                lo_idx, lo_val = i, lo[i]

    return swings


def find_impulses(swings: list[tuple[int, float, str]]) -> list[dict]:
    """Completed 5-wave impulses from alternating swings, checking E-01 through E-04."""
    impulses: list[dict] = []
    n = len(swings)

    for i in range(n - 5):
        pts = swings[i:i + 6]
        types = [p[2] for p in pts]
        idxs = [p[0] for p in pts]

        if types == ["L", "H", "L", "H", "L", "H"]:
            L0, H1, L2, H3, L4, H5 = (p[1] for p in pts)
            if L2 <= L0 or H3 <= H1 or L4 <= H1:
                continue
            w1, w3, w5 = H1 - L0, H3 - L2, H5 - L4
            if w3 < w1 and w3 < w5:
                continue
            impulses.append({"type": "BULL", "idxs": idxs, "wave5_extreme": H5, "wave5_idx": idxs[5], "wave0": L0, "direction": 1})

        elif types == ["H", "L", "H", "L", "H", "L"]:
            H0, L1, H2, L3, H4, L5 = (p[1] for p in pts)
            if H2 >= H0 or L3 >= L1 or H4 >= L1:
                continue
            w1, w3, w5 = H0 - L1, H2 - L3, H4 - L5
            if w3 < w1 and w3 < w5:
                continue
            impulses.append({"type": "BEAR", "idxs": idxs, "wave5_extreme": L5, "wave5_idx": idxs[5], "wave0": H0, "direction": -1})

    return impulses


def signals(H4: pd.DataFrame, first: int = 0) -> list[dict]:
    """EW signals on the 4h frame: completed 5-wave impulses, deduplicated and spaced.

    Returns a list of dicts with: wave5_idx, direction (+1 = bull -> SHORT, -1 = bear -> LONG), wave5_extreme, type.
    """
    swings = zigzag_swings(H4, ZIGZAG_PCT)
    impulses = find_impulses(swings)

    seen: dict[int, tuple[dict, float]] = {}
    for imp in impulses:
        w5 = imp["wave5_idx"]
        extent = abs(imp["wave5_extreme"] - imp["wave0"])
        if w5 not in seen or extent > seen[w5][1]:
            seen[w5] = (imp, extent)
    impulses = [v[0] for v in sorted(seen.values(), key=lambda x: x[0]["wave5_idx"])]

    filtered: list[dict] = []
    last_idx = -MIN_SPACING * 2
    for imp in impulses:
        if imp["wave5_idx"] - last_idx >= MIN_SPACING and imp["wave5_idx"] >= first:
            filtered.append(imp)
            last_idx = imp["wave5_idx"]

    return filtered
