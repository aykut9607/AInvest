r"""Second study, step A (signals/rules/DIVERGENCE_PLAN.md section 5; Aykut, 28 Nov 2026): BTC's own tops and bottoms on 1h and up.
How big are the swings of each frame? A swing ends when price turns back by at least `threshold` % from its extreme (a percent
zigzag on highs and lows). Aykut's starting thresholds: 1h 3 %, 4h 5 %, 1d 10 %, 1w 20 %; a few around them are measured too.

  .\venv\Scripts\python.exe -m signals.divergence.swings [BTC|XAU|TSLA]
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from signals.data.download import RAW_DIR

FRAMES = ("1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
THRESHOLDS = {"1h": (2, 3, 4), "2h": (3, 4, 5), "4h": (4, 5, 7), "6h": (5, 6, 8), "8h": (5, 7, 9), "12h": (6, 8, 10),
              "1d": (8, 10, 15), "3d": (12, 15, 20), "1w": (15, 20, 30)}
# the one per frame used by the studies (Aykut 1h 3, 4h 5, 1d 10, 1w 20; the frames between them in steps, 28 Nov 2026)
TURN = {"1h": 3, "2h": 4, "4h": 5, "6h": 6, "8h": 7, "12h": 8, "1d": 10, "3d": 15, "1w": 20}


def zigzag(high: np.ndarray, low: np.ndarray, threshold: float) -> list[tuple[int, int]]:
    """Turning points as (index, +1 top / -1 bottom), on the wicks. A top is confirmed once a later low is `threshold` % below it, a
    bottom once a later high is `threshold` % above it; the extreme itself is the highest high (lowest low) between two confirmations.
    A top (bottom) is only ever confirmed by a LATER candle: inside one candle we do not know whether the high or the low came
    first. Two cases this fixes (BTC 1h, Turkey time):
      21 Aug 2026 11:00, high 79,521.8 low 76,224.8: was top and bottom at once, the real top was replaced by a lower one;
      23 Nov 2026 16:00, a rising candle (open 61,223, close 63,766) whose low came before its high: its own low "confirmed" its
      high as a top, the real top 64,499.9 one hour later was missed and a 2 % leg appeared on a 3 % zigzag.
    So every leg is at least `threshold` % and no candle is both a top and a bottom."""
    return [(i, kind) for i, kind, _ in zigzag_confirmed(high, low, threshold)]


def zigzag_confirmed(high: np.ndarray, low: np.ndarray, threshold: float) -> list[tuple[int, int, int]]:
    """The same turning points with the candle that confirmed each: (index, +1 / -1, confirming index). A point is known only at the
    close of its confirming candle; anything that uses it (a fib leg) may start only after that (no look-ahead)."""
    k = threshold / 100
    points: list[tuple[int, int, int]] = []
    hi_i, lo_i, trend = 0, 0, 0
    for i in range(1, len(high)):
        if high[i] > high[hi_i]:
            hi_i = i
        if low[i] < low[lo_i]:
            lo_i = i
        if trend >= 0 and hi_i < i and low[i] <= high[hi_i] * (1 - k):
            if trend == 0 and lo_i < hi_i:
                points.append((lo_i, -1, i))
            points.append((hi_i, 1, i))
            trend, lo_i = -1, i
        elif trend <= 0 and lo_i < i and high[i] >= low[lo_i] * (1 + k):
            if trend == 0 and hi_i < lo_i:
                points.append((hi_i, 1, i))
            points.append((lo_i, -1, i))
            trend, hi_i = 1, i
    return points


def swings(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """One row per move between two turning points: size in %, length in candles."""
    h, l = df["high"].to_numpy(), df["low"].to_numpy()
    pts = zigzag(h, l, threshold)
    rows = []
    for (a, ka), (b, kb) in zip(pts, pts[1:]):
        start = h[a] if ka == 1 else l[a]
        end = h[b] if kb == 1 else l[b]
        rows.append({"from": df.index[a], "to": df.index[b], "kind": "down" if ka == 1 else "up",
                     "move": abs(end / start - 1) * 100, "bars": b - a})
    return pd.DataFrame(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    pair = next((p for p in sys.argv[1:] if p in ("BTC", "XAU", "TSLA")), "BTC")
    print(f"== {pair}: salınımlar (eşik = tepeden/dipten en az bu kadar dönüş)")
    print("dilim  eşik  | tepe+dip | ortalama hareket % (yukarı / aşağı) | medyan % | medyan mum | en büyük %")
    for f in FRAMES:
        df = pd.read_csv(RAW_DIR / "frames" / pair / f"{f}.csv", parse_dates=["open_time"]).set_index("open_time")
        for t in THRESHOLDS[f]:
            s = swings(df, t)
            if s.empty:
                continue
            up, down = s.loc[s["kind"] == "up", "move"], s.loc[s["kind"] == "down", "move"]
            print(f"{f:4s} %{t:<4} | {len(s) + 1:8d} | {s['move'].mean():6.2f} ({up.mean():.2f} / {down.mean():.2f})"
                  f"{'':10s}| {s['move'].median():7.2f} | {s['bars'].median():9.0f} | {s['move'].max():7.2f}")


if __name__ == "__main__":
    main()
