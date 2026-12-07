"""Weekly accumulation and distribution zones (Aykut, 7 Dec 2026).

A zone is not one candle. It is the stretch around a weekly turning point where price stayed near the extreme before the
big move away:
  distribution  = weeks around a weekly top whose close stayed within one median weekly range of the top's high,
                  after which price fell by at least the zigzag threshold
  accumulation  = the same around a weekly bottom, after which price rose by at least the threshold

Turning points: percent zigzag on weekly candles. Thresholds scale with volatility (about 2.2 median weekly ranges):
BTC 20 % (median weekly range 8.7 %), S&P 500 5 % (2.4 %).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from signals.divergence.swings import zigzag_confirmed

DATA = Path(__file__).resolve().parents[2] / "data" / "news"
THRESHOLD = {"BTC": 20.0, "SPX": 5.0}


@dataclass(frozen=True)
class Zone:
    asset: str
    kind: str          # "dip" (accumulation) or "tepe" (distribution)
    start: date        # first day of the first week in the zone
    end: date          # last day of the last week
    pivot: date        # week of the extreme
    extreme: float
    weeks: int
    band: float        # % band around the extreme
    next_move: float | None   # % move from the extreme to the next turning point


def weekly(asset: str, folder: Path = DATA) -> pd.DataFrame:
    df = pd.DataFrame(json.loads((folder / f"{asset}.json").read_text(encoding="utf-8")))
    df["date"] = pd.to_datetime(df["date"])
    w = df.set_index("date").resample("W-SUN").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    return w.dropna()


def zones(asset: str, folder: Path = DATA, threshold: float | None = None) -> list[Zone]:
    w = weekly(asset, folder)
    hi, lo, cl = w["high"].to_numpy(), w["low"].to_numpy(), w["close"].to_numpy()
    band = float(((w["high"] - w["low"]) / w["close"]).median())
    pts = zigzag_confirmed(hi, lo, threshold or THRESHOLD[asset])
    out = []
    for k, (i, kind, _conf) in enumerate(pts):
        ext = hi[i] if kind == 1 else lo[i]
        near = (lambda j: cl[j] >= ext * (1 - band)) if kind == 1 else (lambda j: cl[j] <= ext * (1 + band))
        # never run into the neighbouring turning points
        left_lim = pts[k - 1][0] + 1 if k > 0 else 0
        right_lim = pts[k + 1][0] - 1 if k + 1 < len(pts) else len(cl) - 1
        a = i
        while a - 1 >= left_lim and near(a - 1):
            a -= 1
        b = i
        while b + 1 <= right_lim and near(b + 1):
            b += 1
        # move to the next turning point; for the last one, to the furthest price since (not yet a confirmed point)
        rest = slice(i + 1, pts[k + 1][0] + 1 if k + 1 < len(pts) else len(cl))
        nxt = None
        if rest.start < rest.stop:
            nxt = ((lo[rest].min() / ext) if kind == 1 else (hi[rest].max() / ext)) * 100 - 100
        week_end = lambda x: w.index[x].date()  # noqa: E731 - W-SUN label = the Sunday that closes the week
        out.append(Zone(asset, "tepe" if kind == 1 else "dip", week_end(a) - timedelta(days=6), week_end(b), week_end(i),
                        float(ext), b - a + 1, band * 100, nxt))
    return out


if __name__ == "__main__":
    for asset in THRESHOLD:
        for z in zones(asset):
            print(f"{z.asset} {z.kind:4} {z.start} .. {z.end} ({z.weeks:2} wk)  pivot week {z.pivot}  {z.extreme:,.0f}"
                  f"  band {z.band:.1f}%  next {z.next_move if z.next_move is None else round(z.next_move, 1)}")
