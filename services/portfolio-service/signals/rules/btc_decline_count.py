r"""BTC decline from the 126,200 top (6 Oct 2025): where may it end? Elliott counts checked by our rules, targets by Fibonacci.

Swing points: daily ATR x 2 zigzag (spot), the last leg on 4h perp (data to 27 Nov 2026). Each count's targets in both scales.

  .\venv\Scripts\python.exe -m signals.rules.btc_decline_count
"""

from __future__ import annotations

import math
import sys

import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.rules import elliott_check as ec
from signals.sources.ev_elliott import candles
from signals.sources.m4_visuals import spot_frame
from signals.structure.zigzag import zigzag


def ext(log: bool, start: float, a: float, b: float, r: float) -> float:
    """start moved down by r x |a -> b| (a down leg: a > b)."""
    return start * math.exp(-r * math.log(a / b)) if log else start - r * (a - b)


def retr(log: bool, lo: float, hi: float, r: float) -> float:
    return hi * math.exp(-r * math.log(hi / lo)) if log else hi - r * (hi - lo)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    D = spot_frame("1d")
    D = D[D.index >= "2025-10-01"]
    print("daily swings after the top (ATR x 2):")
    for p in zigzag(candles(D), 2.0):
        print(f"  {p.kind:5s} {D.index[p.index].date()} {p.price:>9,.0f}")
    H4 = frame(load_5m("BTCBN"), "4h")
    H4 = H4[H4.index >= "2026-09-15"]
    print(f"\n4h perp swings since 15 Sep 2026 (ATR x 3), data to {H4.index[-1]}:")
    for p in zigzag(candles(H4), 3.0):
        print(f"  {p.kind:5s} {H4.index[p.index]} {p.price:>9,.0f}")
    print(f"  last close {H4.close.iloc[-1]:,.0f}, lowest low {H4.low.min():,.0f} at {H4.low.idxmin()}")

    print("\nrule checks (down moves are mirrored by the checker):")
    for name, ps in [("A = 126,200 -> 57,800 as a five", [126200, 102000, 116400, 60000, 82850, 57800]),
                     ("A as a five ending 60,000 (fails if 59,131/57,800 below)", [126200, 80600, 97924, 60000]),
                     ("W = 126,200 -> 80,600 abc", [126200, 102000, 116400, 80600]),
                     ("B = 57,800 -> 87,396 abc", [57800, 66956, 62535, 87396])]:
        v = ec.judge(ps)
        print(f"  {name}: " + "; ".join(f"{x.model} {'olabilir' if x.possible else 'DEĞİL: ' + ', '.join(f.rule for f in x.violations)}" for x in v))

    A0, A1, B1 = 126200, 57800, 87396
    W0, W1, X1, Y1 = 126200, 80600, 97924, 57800
    rows = []
    for log in (False, True):
        s = "log" if log else "aritmetik"
        rows += [(s, "zigzag: C = 0,618 × A", ext(log, B1, A0, A1, 0.618)),
                 (s, "zigzag: C = A", ext(log, B1, A0, A1, 1.0)),
                 (s, "W-X-Y-X-Z: Z = W", ext(log, B1, W0, W1, 1.0)),
                 (s, "W-X-Y-X-Z: Z = Y", ext(log, B1, X1, Y1, 1.0)),
                 (s, "W-X-Y-X-Z: Z = 0,618 × W", ext(log, B1, W0, W1, 0.618)),
                 (s, "itki 1-2-3: 3 = 0,618 × 1 (1 uzamış)", ext(log, B1, A0, A1, 0.618)),
                 (s, "bütün boğa (15.476 → 126.200) 0,382 geri", retr(log, 15476, 126200, 0.382)),
                 (s, "bütün boğa 0,5 geri", retr(log, 15476, 126200, 0.5)),
                 (s, "bütün boğa 0,618 geri", retr(log, 15476, 126200, 0.618))]
    rows.append(("—", "önceki küçük dereceli 4: 3'ün (iv)'ü", 49000))
    print("\ntargets:")
    for s, n, v in sorted(rows, key=lambda r: -r[2]):
        print(f"  {v:>9,.0f}  {s:9s} {n}")


if __name__ == "__main__":
    main()
