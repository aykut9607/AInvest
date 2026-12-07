r"""How often did Aykut's trigger fire at BTC's real tops and bottoms (Aykut, 29 Nov 2026)?

Trigger (the engine's start candidate): on an LTF frame (5m 15m 30m 45m 1h) a divergence (RSI or CVD; rule 1 previous candle or
rule 2 two back confirmed one frame down) on a candle whose high (low) is in the 0.5 ... 0.886 fib zone of the confirmed 1h leg,
the first such signal of the leg, then 5 candles without a close beyond its top (bottom).
Real tops / bottoms: the percent zigzag of 1h 4h 6h 8h 12h 1d 3d 1w (backtest 1). For each, the LTF candle holding the exact 5m
moment of the extreme is checked step by step: divergence -> + fib zone -> + first of the leg -> + the 5-candle wait (= fired).

  .\venv\Scripts\python.exe -m signals.divergence.trigger_at_turns     -> signals/reports/tetik-tepe-diplerde.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest1 import moment_of
from signals.divergence.backtest2 import closes, rule2_flags, windows
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import LOWER, first_per_leg, wait
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import load

LTF_FRAMES = ("5m", "15m", "30m", "45m", "1h")
TURN_FRAMES = ("1h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
STEPS = ("uyumsuzluk", "+ fib bölgesi", "+ bacakta ilk", "+ 5 mum bekleme (tetik çalıştı)")
REPORT = Path(__file__).resolve().parents[1] / "reports" / "tetik-tepe-diplerde.md"


def flags(f: str, frames: dict) -> dict[int, dict[str, np.ndarray]]:
    """Per side, a boolean per candle of frame f for each step."""
    T, S = frames[f], frames["1h"]
    ws = windows(S, "1h")
    ct = closes(T)
    h, l = T["high"].to_numpy(), T["low"].to_numpy()
    lower = frames[LOWER[f]] if f in LOWER else None
    out = {}
    for side in (SHORT, LONG):
        ext_of = h if side == SHORT else l
        leg_id = np.full(len(T), -1)
        zone = np.zeros(len(T), dtype=bool)
        for n, w in enumerate(ws):
            if w["side"] != side:
                continue
            span = np.arange(ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right"))
            leg_id[span] = n
            r = (ext_of[span] - w["zero"]) / (w["one"] - w["zero"])
            zone[span] = (r >= 0.5) & (r <= 0.886)
        new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
        cand = np.flatnonzero(new)
        cand = cand[cand >= 3]
        div = np.zeros(len(T), dtype=bool)
        for ind, col in (("RSI", "rsi"), ("CVD", "cvd")):
            r1 = divergences(T, side, ind)[cand]
            r2 = np.zeros(len(cand), dtype=bool)
            r2[~r1] = rule2_flags(T, side, col, lower, cand[~r1])
            div[cand[r1 | r2]] = True
        in_z = div & zone
        sig = np.flatnonzero(in_z)
        first = np.zeros(len(T), dtype=bool)
        fi = first_per_leg(sig, leg_id[sig])
        first[fi] = True
        fired = np.zeros(len(T), dtype=bool)
        e, _ = wait(T, fi, ext_of[fi], side, 5, True)
        fired[e - 5] = True
        out[side] = {STEPS[0]: div, STEPS[1]: in_z, STEPS[2]: first, STEPS[3]: fired}
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(LTF_FRAMES) | set(TURN_FRAMES) | {"5m"}}
    fl = {f: flags(f, frames) for f in LTF_FRAMES}
    five = frames["5m"]
    lines = ["# Senin tetiğin gerçek tepe ve diplerde kaç kez çalışmış?", "",
             "Tepe/dip: yüzde zigzag (1h %3, 4h %5, 6h %6, 8h %7, 12h %8, 1d %10, 3d %15, 1w %20), BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026. "
             "Her tepe/dipte, tam anını içeren LTF mumunda şartlar sırayla: uyumsuzluk (RSI veya CVD, 1. veya onaylı 2. kural) → tepe 1h bacağının "
             "0,5 – 0,886 fib bölgesinde → bacaktaki ilk sinyal → 5 mum boyunca tepenin dışında kapanış yok (= tetik çalıştı). "
             "'Herhangi bir LTF' = 5m, 15m, 30m, 45m, 1h'den en az birinde.", ""]
    for top in TURN_FRAMES:
        F = frames[top]
        pts = zigzag(F["high"].to_numpy(), F["low"].to_numpy(), TURN[top])
        for side, name in ((SHORT, "tepe (N.U)"), (LONG, "dip (P.U)")):
            moments = [moment_of(F, five, i, side == SHORT) for i, k in pts if (k == 1) == (side == SHORT)]
            moments = [m for m in moments if m is not None]
            n = len(moments)
            if not n:
                continue
            lines += [f"## {top} {name}: {n}", "", "| Şart | " + " | ".join(LTF_FRAMES) + " | herhangi bir LTF |", "|---|" + "---|" * (len(LTF_FRAMES) + 1)]
            for step in STEPS:
                hit_any = np.zeros(n, dtype=bool)
                cells = []
                for f in LTF_FRAMES:
                    T = frames[f]
                    idx = np.array([T.index.searchsorted(m, side="right") - 1 for m in moments])
                    hit = fl[f][side][step][idx]
                    hit_any |= hit
                    cells.append(f"%{100 * hit.mean():.0f}")
                lines.append(f"| {step} | " + " | ".join(cells) + f" | **%{100 * hit_any.mean():.0f}** ({int(hit_any.sum())}) |")
            lines.append("")
        print("  ", top, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
