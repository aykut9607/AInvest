r"""Which lower frame had the divergence at the real tops / bottoms (Aykut, 29 Nov 2026).

Tops / bottoms: zigzag of 1h 2h 4h 6h 8h 12h 1d 3d 1w (swings.TURN %). Moment = the 5m candle of the extreme inside the top's candle.
At that moment, on each of 1h 45m 30m 15m 5m: the candle containing it; divergence = rule 1 (against the previous candle) or rule 2
(the indicator turned two candles back, confirmed on the lower frame; 5m alone), the same rules as backtest 1.
Reference = the ordinary candles of the same frame that made a higher high (lower low) than the previous candle and are not a top (bottom).

  .\venv\Scripts\python.exe -m signals.divergence.div_frames     -> signals/reports/uyumsuzluk-dilimler.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import rule2_flags
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import LOWER
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import load

TOPS = ("1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
LOOK = ("1h", "45m", "30m", "15m", "5m")
REPORT = Path(__file__).resolve().parents[1] / "reports" / "uyumsuzluk-dilimler.md"


def flags(frames: dict) -> dict:
    """{(frame, side, 'rsi'|'cvd'): bool per candle} = rule 1 or rule 2."""
    out = {}
    for f in LOOK:
        D = frames[f]
        lower = frames[LOWER[f]] if f in LOWER and f != "5m" else None
        idx = np.arange(len(D))
        for side in (SHORT, LONG):
            for ind in ("rsi", "cvd"):
                r1 = divergences(D, side, ind.upper())
                r2 = np.zeros(len(D), dtype=bool)
                rest = idx[~r1]
                r2[rest] = rule2_flags(D, side, ind, lower, rest)
                out[(f, side, ind)] = r1 | r2
        print("  ", f, flush=True)
    return out


def moments(F: pd.DataFrame, five: pd.DataFrame, up: bool) -> np.ndarray:
    """Position in `five` of each F candle's high (low); -1 where the candle has no 5m data."""
    k = F.index.searchsorted(five.index, side="right") - 1
    s = five["high"].to_numpy() if up else -five["low"].to_numpy()
    best = pd.Series(s).groupby(k).idxmax()
    out = np.full(len(F), -1, dtype=int)
    keep = best.index >= 0
    out[best.index[keep]] = best.to_numpy()[keep]
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(TOPS) | set(LOOK)}
    fl = flags(frames)
    five = frames["5m"]
    lines = ["# Gerçek tepe ve diplerde hangi alt dilimde uyumsuzluk vardı (BYBIT:BTCUSD.P, 27.11.2023 – 27.11.2026)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")),
             "Hücre: tepelerde % (parantez: referans %). 'ikisi' = RSI ve CVD aynı dilimde.", ""]
    pooled = {s: {"t": [], "r": []} for s in (SHORT, LONG)}

    for side, name, word in ((SHORT, "N.U", "tepeler"), (LONG, "P.U", "dipler")):
        lines += [f"## {name} ({word})", ""]
        for T in TOPS:
            F = frames[T]
            h, l = F["high"].to_numpy(), F["low"].to_numpy()
            turns = np.array([i for i, k in zigzag(h, l, TURN[T]) if (k == 1) == (side == SHORT)], dtype=int)
            new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
            ref = np.setdiff1d(new, turns)
            mom = moments(F, five, side == SHORT)
            res = {}
            for label, cand in (("t", turns), ("r", ref)):
                pos = mom[cand]
                tm = five.index[pos[pos >= 0]]
                got = {}
                for f in LOOK:
                    D = frames[f]
                    c = D.index.searchsorted(tm, side="right") - 1
                    ok = c >= 3
                    for ind in ("rsi", "cvd"):
                        v = np.zeros(len(tm), dtype=bool)
                        v[ok] = fl[(f, side, ind)][c[ok]]
                        got[(f, ind)] = v
                res[label] = got
                pooled[side][label].append(got)
            n = len(res["t"][("1h", "rsi")])
            lines += [f"### {T} {word} ({n})", "", "| Dilim | RSI | CVD | ikisi (aynı dilimde) |", "|---|---|---|---|"]
            lines += table(res["t"], res["r"])
            lines.append("")
        lines += [f"### Bütün {word} birlikte (1h … 1w)", "", "| Dilim | RSI | CVD | ikisi (aynı dilimde) |", "|---|---|---|---|"]
        cat = lambda lst: {k: np.concatenate([d[k] for d in lst]) for k in lst[0]}          # noqa: E731
        lines += table(cat(pooled[side]["t"]), cat(pooled[side]["r"]))
        lines.append("")
        print("  ", name, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


def table(t: dict, r: dict) -> list[str]:
    cell = lambda a, b: f"%{100 * a.mean():.0f} (%{100 * b.mean():.0f})"          # noqa: E731
    out = []
    for f in LOOK:
        out.append(f"| {f} | {cell(t[(f, 'rsi')], r[(f, 'rsi')])} | {cell(t[(f, 'cvd')], r[(f, 'cvd')])} | "
                   f"{cell(t[(f, 'rsi')] & t[(f, 'cvd')], r[(f, 'rsi')] & r[(f, 'cvd')])} |")
    anyf = lambda d, ind: np.any([d[(f, ind)] for f in LOOK], axis=0)          # noqa: E731
    both_same = lambda d: np.any([d[(f, "rsi")] & d[(f, "cvd")] for f in LOOK], axis=0)          # noqa: E731
    out.append(f"| **herhangi biri** | **{cell(anyf(t, 'rsi'), anyf(r, 'rsi'))}** | **{cell(anyf(t, 'cvd'), anyf(r, 'cvd'))}** | "
               f"**{cell(both_same(t), both_same(r))}** |")
    out.append(f"| RSI bir dilimde + CVD bir dilimde (farklı olabilir) | | | {cell(anyf(t, 'rsi') & anyf(t, 'cvd'), anyf(r, 'rsi') & anyf(r, 'cvd'))} |")
    out.append(f"| RSI veya CVD, herhangi bir dilimde | | | {cell(anyf(t, 'rsi') | anyf(t, 'cvd'), anyf(r, 'rsi') | anyf(r, 'cvd'))} |")
    return out


if __name__ == "__main__":
    main()
