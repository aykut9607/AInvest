r"""M6-04 in detail on BTC: the 21-period mean's fake reclaim.

Rule (M6, our wording): after a drop (>= D from the 30-candle high, close under the 21-candle mean), the first close above the mean; if a close
falls back under it within K candles, a new low under the drop's low follows. Frames 1d / 4h / 1h, BTC spot (Binance BTCUSDT, 2017-).
D is scaled to the frame by sqrt(time): 1d 10 %, 4h 4.1 %, 1h 2.0 % (and x1.5). Everything known at the fall-back close (no look-ahead).

Measured:
  rate   new low within 20 candles vs any candle of that frame reaching the same % distance in 20 candles (matched-distance expectation)
  trade  short at the fall-back close; stop = the highest high since the reclaim + 0.1 %; target = the drop's low; 40 candles at most,
         then out at the close; same candle: stop first; fee 0.11 % round trip taken off R
Periods: the whole history, its two halves, the last 3 years and the last year.

  .\venv\Scripts\python.exe -m signals.sources.m6_04          -> signals/reports/m6-04.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from signals.sources.m45_all import _z_exp
from signals.sources.m4_visuals import spot_frame

OUT = Path(__file__).resolve().parents[1] / "reports" / "m6-04.md"
DROP = {"1d": 0.10, "4h": 0.041, "1h": 0.020}
FEE = 0.11


def events(F: pd.DataFrame, fname: str, k_back: int, drop_mult: float) -> pd.DataFrame:
    c, h, l = F.close.to_numpy(), F.high.to_numpy(), F.low.to_numpy()
    n = len(F)
    ma = F.close.rolling(21).mean().to_numpy()
    hi30 = F.high.rolling(30).max().to_numpy()
    fut = np.full(n, np.nan)
    for i in range(n - 20):
        fut[i] = l[i + 1:i + 21].min() / c[i] - 1
    valid = np.sort(fut[~np.isnan(fut)])
    rows, armed, low_i = [], False, None
    for i in range(30, n - 41):
        if c[i] / hi30[i] - 1 <= -DROP[fname] * drop_mult and c[i] < ma[i]:
            armed, low_i = True, l[i - 30:i + 1].min()
        if armed and c[i] > ma[i] and c[i - 1] <= ma[i - 1]:
            armed = False
            bk = next((j for j in range(i + 1, i + 1 + k_back) if c[j] < ma[j]), None)
            if bk is None:
                continue
            x = low_i / c[bk] - 1
            stop = h[i:bk + 1].max() * 1.001
            risk = (stop - c[bk]) / c[bk] * 100
            reward = (c[bk] - low_i) / c[bk] * 100
            if risk <= 0 or reward <= 0:
                continue
            res, px = None, None
            for j in range(bk + 1, bk + 41):
                if h[j] >= stop:
                    res, px = 0, stop
                    break
                if l[j] <= low_i:
                    res, px = 1, low_i
                    break
            if res is None:
                px = c[bk + 40]
            r = ((c[bk] - px) / c[bk] * 100 - FEE) / risk
            rows.append({"time": F.index[bk], "hit": float(fut[bk] < x), "p": float(np.searchsorted(valid, x) / len(valid)),
                         "r": r, "win": float(r > 0), "rr": reward / risk, "p_trade": risk / (risk + reward)})
    return pd.DataFrame(rows)


def line(X: pd.DataFrame, label: str) -> str:
    if len(X) < 5:
        return f"| {label} | {len(X)} | — | — | — | — |"
    z = _z_exp(X.hit, X.p)
    return (f"| {label} | {len(X)} | %{100 * X.hit.mean():.0f} (beklenen %{100 * X.p.mean():.0f}) · z {z:+.1f} | "
            f"%{100 * X.win.mean():.0f} (rastgele %{100 * X.p_trade.mean():.0f}) | {X.r.mean():+.2f} | {X.r.sum():+.1f} |")


def main() -> None:
    lines = ["# M6-04 ayrıntılı: 21'lik ortalamanın sahte geri alınması (BTC spot 2017–)", "",
             "Tanım ve işlem kuralı dosyanın başında (`signals/sources/m6_04.py`). Oran sütunu: 20 mum içinde yeni dip (parantezde aynı uzaklığa "
             "herhangi bir mumdan inme oranı). İşlem: short, stop geri alma tepesinin üstü, hedef düşüşün dibi; kazanan = net R > 0, parantezde "
             "rastgele yürüyüşte hedefin stoptan önce gelme olasılığı. Komisyon %0,11.", ""]
    for fname in ("1d", "4h", "1h"):
        F = spot_frame(fname)
        end = F.index[-1]
        lines += [f"## {fname}", "", "| ayar / dönem | n | yeni dip (beklenen) · z | kazanan işlem (rastgele) | ort. R | toplam R |", "|---|---|---|---|---|---|"]
        for k in (3, 5, 8):
            for dm in (1.0, 1.5):
                X = events(F, fname, k, dm)
                if not len(X):
                    continue
                mid = X.time.median()
                tag = f"{k} mumda geri iniş, düşüş ≥ %{100 * DROP[fname] * dm:.1f}"
                lines.append(line(X, f"**{tag}**, hepsi"))
                lines.append(line(X[X.time < mid], "— ilk yarı"))
                lines.append(line(X[X.time >= mid], "— ikinci yarı"))
                lines.append(line(X[X.time >= end - pd.Timedelta(days=3 * 365)], "— son 3 yıl"))
                lines.append(line(X[X.time >= end - pd.Timedelta(days=365)], "— son 1 yıl"))
        lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
