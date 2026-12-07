r"""Aykut's RSI rule applied to the CVD, Binance BTCUSDT perp (29 Nov 2026).

Data: data/raw/frames/BTCBN (Binance BTCUSDT USD-M perp: price, RSI and CVD from the same venue). Tops / bottoms: zigzag of 1h 2h 4h 6h
8h 12h 1d 3d 1w (swings.TURN %); the moment = the 5m candle of the extreme. On each of 1h 45m 30m 15m 5m, the candle containing it:
  rule 1  a higher high (lower low) than the previous candle and the indicator below (above) the previous candle's
  rule 2  price beyond both previous candles, the indicator turned two candles back, the candle under the one two back but not under the
          previous one; confirmed inside the candle on the lower frame (5m: alone)
Indicators:
  RSI                RSI 14 (Wilder) at the close
  CVD (kapanış)      the CVD at the close, exactly as the RSI (rule 1 = the candle's own delta is negative / positive)
  CVD (mum tepesi)   the CVD candle's high for tops (low for bottoms): the highest of the previous close and every 5m close in the candle
Reference = the ordinary candles of that frame making a higher high (lower low) than the previous one and not a top (bottom).
"Bütün tepeler" counts each moment once (a 1d top is also a 4h and a 1h top).

  .\venv\Scripts\python.exe -m signals.divergence.cvd_rule     -> signals/reports/cvd-kural.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import rule2_flags
from signals.divergence.cvd_check import cvd_paths
from signals.divergence.div_frames import moments
from signals.divergence.measure import LONG, SHORT
from signals.divergence.signal_success import LOWER
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import load

PAIR = "BTCBN"
TOPS = ("1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
LOOK = ("1h", "45m", "30m", "15m", "5m")
INDS = {"RSI": "rsi", "CVD (kapanış)": "cvd", "CVD (mum tepesi)": "cvdx"}
BOTH = (("RSI + CVD (kapanış)", "RSI", "CVD (kapanış)"), ("RSI + CVD (mum tepesi)", "RSI", "CVD (mum tepesi)"))
REPORT = Path(__file__).resolve().parents[1] / "reports" / "cvd-kural"


def prepare() -> dict[str, pd.DataFrame]:
    frames = {f: load(PAIR, f) for f in set(TOPS) | set(LOOK) | {LOWER[f] for f in LOOK if f in LOWER}}
    five = frames["5m"]
    for f, F in frames.items():
        _, hi, lo = cvd_paths(five["delta"], F)
        F["cvdx_s"], F["cvdx_l"] = hi, lo          # tops read the CVD candle's high, bottoms its low
    return frames


def flags(frames: dict, look: tuple = LOOK) -> dict:
    out = {}
    for f in look:
        D = frames[f]
        lower = frames[LOWER[f]] if f in LOWER and f != "5m" else None
        h, l = D["high"].to_numpy(), D["low"].to_numpy()
        idx = np.arange(len(D))
        for side in (SHORT, LONG):
            new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
            for name, col in INDS.items():
                c = col if col != "cvdx" else ("cvdx_s" if side == SHORT else "cvdx_l")
                v = D[c].to_numpy()
                d = np.r_[np.nan, np.diff(v)]
                r1 = new & ((d < 0) if side == SHORT else (d > 0))
                r2 = np.zeros(len(D), dtype=bool)
                rest = idx[~r1]
                r2[rest] = rule2_flags(D, side, c, lower, rest)
                out[(f, side, name)] = r1 | r2
        print("  kurallar", f, flush=True)
    return out


def cell(a: np.ndarray, b: np.ndarray) -> str:
    return f"%{100 * a.mean():.0f} (%{100 * b.mean():.0f}) · {a.mean() / b.mean():.2f}" if len(a) and b.mean() > 0 else "–"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = prepare()
    fl = flags(frames)
    five = frames["5m"]
    cols = list(INDS) + [b[0] for b in BOTH]
    lines = ["# Aykut'un RSI kuralı CVD'de: Binance BTCUSDT perp, 27.11.2023 – 27.11.2026", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: tepelerde % (referansta %) · kat. Kat 1 = ayırt etmiyor; 1,5 = tepelerde sıradan mumlardan 1,5 kat sık.", ""]
    res = {}
    for side, name, word in ((SHORT, "N.U", "tepeler"), (LONG, "P.U", "dipler")):
        lines += [f"## {name} ({word})", ""]
        pool_t, pool_r = {}, {}
        for T in TOPS + ("bütün",):
            if T != "bütün":
                F = frames[T]
                h, l = F["high"].to_numpy(), F["low"].to_numpy()
                turns = np.array([i for i, k in zigzag(h, l, TURN[T]) if (k == 1) == (side == SHORT)], dtype=int)
                new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
                ref = np.setdiff1d(new, turns)
                mom = moments(F, five, side == SHORT)
                pt, pr = mom[turns], mom[ref]
                pt, pr = pt[pt >= 0], pr[pr >= 0]
                pool_t[T], pool_r[T] = pt, pr
            else:
                pt = np.unique(np.concatenate(list(pool_t.values())))
                pr = np.setdiff1d(np.unique(np.concatenate(list(pool_r.values()))), pt)
            got = {}
            for label, pos in (("t", pt), ("r", pr)):
                tm = five.index[pos]
                g = {}
                for f in LOOK:
                    D = frames[f]
                    c = D.index.searchsorted(tm, side="right") - 1
                    ok = c >= 3
                    for ind in INDS:
                        v = np.zeros(len(tm), dtype=bool)
                        v[ok] = fl[(f, side, ind)][c[ok]]
                        g[(f, ind)] = v
                    for bname, a, b in BOTH:
                        g[(f, bname)] = g[(f, a)] & g[(f, b)]
                for k in cols:
                    g[("herhangi biri", k)] = np.any([g[(f, k)] for f in LOOK], axis=0)
                got[label] = g
            title = f"{T} {word}" if T != "bütün" else f"Bütün {word} (her an bir kez)"
            lines += [f"### {title} ({len(pt)})", "", "| Dilim | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
            for f in LOOK + ("herhangi biri",):
                lines.append(f"| {f} | " + " | ".join(cell(got['t'][(f, k)], got['r'][(f, k)]) for k in cols) + " |")
                for k in cols:
                    res[f"{name}|{T}|{f}|{k}"] = {"n": int(len(pt)), "top": float(got["t"][(f, k)].mean()), "ref": float(got["r"][(f, k)].mean())}
            lines.append("")
        print("  ", name, flush=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
