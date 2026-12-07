r"""Second study, step B (signals/rules/DIVERGENCE_PLAN.md section 5; Aykut, 28 Nov 2026): does BTC diverge at its tops and bottoms?

  .\venv\Scripts\python.exe -m signals.divergence.turns [BTC]     -> signals/reports/turns-divergence.md + .json

Turning points: the percent zigzag of each frame from 1h up (signals/divergence/swings.py TURN: 1h 3 %, 2h 4, 4h 5, 6h 6, 8h 7,
12h 8, 1d 10, 3d 15, 1w 20). For each top (bottom) the exact 5m candle of the extreme is found; on every frame from 5m up to the
turning frame, the candle that contains that moment is checked for a divergence against its previous candle
(signals/divergence/measure.py: RSI, CVD, both). Combined with the fib condition of the turning frame: the top retraces the
frame's previous leg (previous top -> previous bottom) by at least 0.5 (1h, 2h) or 0.34 (4h and up) and at most 0.886; for a
bottom the mirror. Fib alone is not a combination (Aykut).
Reference: how often the same divergence appears on any candle of that frame ("her mum"), so a rate can be read as more or less
than usual.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.download import RAW_DIR
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.swings import TURN, zigzag

ORDER = ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
LTF = {"1h", "2h"}
FIB_MIN = {"LTF": 0.5, "HTF": 0.34}
FIB_MAX = 0.886
COMBOS = ("RSI", "CVD", "RSI+CVD", "fib+RSI", "fib+CVD", "fib+RSI+CVD")
REPORT = Path(__file__).resolve().parents[1] / "reports" / "turns-divergence"


def load(pair: str, f: str) -> pd.DataFrame:
    return pd.read_csv(RAW_DIR / "frames" / pair / f"{f}.csv", parse_dates=["open_time"]).set_index("open_time")


def fib_ok(points: list[tuple[int, int]], n: int, high: np.ndarray, low: np.ndarray, frame: str) -> bool:
    """The n-th turning point retraces the previous leg into [min, 0.886]. Top: leg = previous top -> previous bottom."""
    if n < 2:
        return False
    (a, _), (b, _), (c, kind) = points[n - 2], points[n - 1], points[n]
    lo = FIB_MIN["LTF" if frame in LTF else "HTF"]
    if kind == 1:          # top c, after bottom b, after top a
        leg = high[a] - low[b]
        r = (high[c] - low[b]) / leg if leg > 0 else np.nan
    else:
        leg = high[b] - low[a]
        r = (high[b] - low[c]) / leg if leg > 0 else np.nan
    return bool(lo <= r <= FIB_MAX)


def study(pair: str = "BTC") -> dict:
    five = load(pair, "5m")
    frames = {f: load(pair, f) for f in ORDER}
    flags = {(f, side, k): divergences(frames[f], side, k) for f in ORDER for side in (SHORT, LONG) for k in ("RSI", "CVD", "RSI+CVD")}
    out = {}
    for tf in TURN:
        df = frames[tf]
        h, l = df["high"].to_numpy(), df["low"].to_numpy()
        pts = zigzag(h, l, TURN[tf])
        rows = []
        for n, (i, kind) in enumerate(pts):
            side = SHORT if kind == 1 else LONG
            start = df.index[i]
            end = df.index[i + 1] if i + 1 < len(df) else start + (df.index[i] - df.index[i - 1])
            window = five.loc[start: end - pd.Timedelta("1ns")]
            if window.empty:
                continue
            moment = window["high"].idxmax() if kind == 1 else window["low"].idxmin()
            fib = fib_ok(pts, n, h, l, tf)
            row = {"time": start, "side": side, "fib": fib}
            for f in ORDER[: ORDER.index(tf) + 1]:
                idx = frames[f].index.searchsorted(moment, side="right") - 1
                for k in ("RSI", "CVD", "RSI+CVD"):
                    hit = bool(idx >= 0 and flags[(f, side, k)][idx])
                    row[(f, k)] = hit
                    row[(f, "fib+" + k)] = hit and fib
            rows.append(row)
        t = pd.DataFrame(rows)
        res = {"n_top": int((t["side"] == SHORT).sum()), "n_bottom": int((t["side"] == LONG).sum()), "frames": {}}
        for side, name in ((SHORT, "top"), (LONG, "bottom")):
            s = t[t["side"] == side]
            res[f"fib_{name}"] = round(float(s["fib"].mean()), 3) if len(s) else None
            for f in ORDER[: ORDER.index(tf) + 1]:
                cell = res["frames"].setdefault(f, {})
                for k in COMBOS:
                    cell[f"{name}|{k}"] = round(float(s[(f, k)].mean()), 3) if len(s) else None
                for k in ("RSI", "CVD", "RSI+CVD"):
                    cell[f"{name}|her mum {k}"] = round(float(flags[(f, side, k)].mean()), 3)
        out[tf] = res
        print(f"  {tf} bitti ({len(pts)} nokta)", flush=True)
    return out


def markdown(out: dict) -> str:
    lines = ["# BTC tepe ve diplerinde uyumsuzluk (adım B: RSI, CVD, fib)", "",
             "Hücre: bu tepelerin (diplerin) yüzde kaçında o dilimin tepe (dip) mumunda uyumsuzluk var. "
             "Parantez: aynı uyumsuzluğun herhangi bir mumda görülme oranı (referans).", ""]
    for tf, res in out.items():
        lines += [f"## {tf} tepe/dipleri (eşik %{TURN[tf]}): {res['n_top']} tepe, {res['n_bottom']} dip; "
                  f"fib bölgesinde: tepe %{100 * (res['fib_top'] or 0):.0f}, dip %{100 * (res['fib_bottom'] or 0):.0f}", ""]
        for name, label in (("top", "Tepe (short)"), ("bottom", "Dip (long)")):
            lines += [f"**{label}**", "", "| Dilim | RSI | CVD | RSI+CVD | fib+RSI | fib+CVD | fib+RSI+CVD |", "|---|---|---|---|---|---|---|"]
            for f, cell in res["frames"].items():
                c = lambda k, ref=None: f"%{100 * cell[f'{name}|{k}']:.0f}" + (f" (%{100 * cell[f'{name}|her mum {ref}']:.0f})" if ref else "")  # noqa: E731
                lines.append(f"| {f} | {c('RSI', 'RSI')} | {c('CVD', 'CVD')} | {c('RSI+CVD', 'RSI+CVD')} | {c('fib+RSI')} | {c('fib+CVD')} | {c('fib+RSI+CVD')} |")
            lines.append("")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    pair = next((p for p in sys.argv[1:] if p in ("BTC", "XAU", "TSLA")), "BTC")
    out = study(pair)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    REPORT.with_suffix(".md").write_text(markdown(out), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
