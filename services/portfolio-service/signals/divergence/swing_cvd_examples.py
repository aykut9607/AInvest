r"""Two examples of a swing-level CVD divergence (Aykut, 29 Nov 2026), Binance BTCUSDT perp, 1h, its own CVD.

Swing top (bottom) = a candle whose high (low) is beyond the 5 candles before AND the 5 after it; known once those 5 have closed.
Divergence at a real top (zigzag 1h 3 %): price goes above the last swing top known by then (within 60 candles), but the CVD candle's
high stays under the CVD candle's high at that swing top. Mirrored for a bottom. CVD candles: open = the previous close, high / low /
close from the 5m path (as ExoCharts draws them).

  .\venv\Scripts\python.exe -m signals.divergence.swing_cvd_examples     -> Downloads\cvd-salinim-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.cvd_check import binance_5m, cvd_paths
from signals.divergence.examples import CSS, PAD_L, PAD_R, TR, W, candles_svg
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag
from signals.divergence.wedges import pivots

K = 5
BACK = 60


def frame_1h(b: pd.DataFrame) -> pd.DataFrame:
    g = b.resample("1h")
    return pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last()}).dropna()


def find(F: pd.DataFrame, cv: tuple, side: int) -> list[tuple[int, int]]:
    """[(previous swing index, top index)] at the real tops (bottoms) with the CVD divergence."""
    h, l = F["high"].to_numpy(), F["low"].to_numpy()
    c_close, c_hi, c_lo = cv
    piv = [i for i, kd, _ in pivots(F, K) if kd == (1 if side == SHORT else -1)]
    tops = [i for i, kd in zigzag(h, l, TURN["1h"]) if (kd == 1) == (side == SHORT)]
    out = []
    for i in tops:
        known = [p for p in piv if p + K <= i - 1 and i - p <= BACK]
        if not known:
            continue
        p = known[-1]
        if side == SHORT and h[i] > h[p] and c_hi[i] < c_hi[p]:
            out.append((p, i))
        if side == LONG and l[i] < l[p] and c_lo[i] > c_lo[p]:
            out.append((p, i))
    return out


def chart(F: pd.DataFrame, cv: tuple, p: int, i: int, side: int) -> str:
    first, last = max(1, p - 12), min(len(F) - 1, i + 12)
    d = F.iloc[first:last + 1]
    n = len(d)
    unit = (W - PAD_L - PAD_R) / n
    x = lambda k: PAD_L + (k - first + 0.5) * unit          # noqa: E731
    c_close, c_hi, c_lo = cv
    cd = pd.DataFrame({"open": c_close[first - 1:last], "high": c_hi[first:last + 1], "low": c_lo[first:last + 1], "close": c_close[first:last + 1]},
                      index=d.index)
    cd = (cd - c_close[first - 1]) / 1e6          # from 0 at the chart's start
    o = [f'<svg viewBox="0 0 {W} 560" width="100%">']
    for top, hgt, D, label in ((20, 300, d, "Fiyat (BTCUSDT.P, 1h)"), (350, 180, cd, "CVD (milyon USDT)")):
        lo_, hi_ = D["low"].min(), D["high"].max()
        pad = (hi_ - lo_) * 0.06
        lo_, hi_ = lo_ - pad, hi_ + pad
        yp = lambda v, top=top, hgt=hgt, lo_=lo_, hi_=hi_: top + (hi_ - v) / (hi_ - lo_) * hgt          # noqa: E731
        o.append(f'<rect x="{PAD_L}" y="{top}" width="{W - PAD_L - PAD_R}" height="{hgt}" class="frame"/>'
                 f'<text class="lbl" x="{PAD_L + 6}" y="{top + 14}">{label}</text>')
        # the pivot's window: 5 candles each side
        o.append(f'<rect x="{x(p - K) - unit / 2:.1f}" y="{top}" width="{(2 * K + 1) * unit:.1f}" height="{hgt}" style="fill:#2a6fdb;opacity:.06"/>')
        candles_svg(o, D, x, yp, max(2.0, 0.6 * unit), first)
        col = "high" if side == SHORT else "low"
        a, b = D[col].iloc[p - first], D[col].iloc[i - first]
        price = D is d
        color = "#1b9e77" if price else "#d9534f"
        o.append(f'<line x1="{x(p):.1f}" y1="{yp(a):.1f}" x2="{x(i):.1f}" y2="{yp(b):.1f}" style="stroke:{color};stroke-width:2.5"/>')
        for k, v, t in ((p, a, "önceki salınım " + ("tepesi" if side == SHORT else "dibi")), (i, b, "yeni " + ("tepe" if side == SHORT else "dip"))):
            dy = -10 if side == SHORT else 20
            o.append(f'<circle cx="{x(k):.1f}" cy="{yp(v):.1f}" r="5" style="fill:{color}"/>'
                     f'<text class="note" x="{x(k):.1f}" y="{yp(v) + dy:.1f}" text-anchor="middle">{t}' +
                     (f" {v:,.0f}" if price else f" {v:+,.1f}M") + "</text>")
    for k in range(0, n, max(1, n // 8)):
        o.append(f'<text class="ax" x="{x(first + k):.1f}" y="552" text-anchor="middle">{(d.index[k] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    b = binance_5m()
    F = frame_1h(b)
    cv = cvd_paths(b["delta"], F)
    parts = []
    for side, name in ((SHORT, "N.U (tepe)"), (LONG, "P.U (dip)")):
        ex = find(F, cv, side)
        ex = [e for e in ex if e[1] - e[0] >= 8]          # a visible gap between the two swings
        print(name, len(ex), flush=True)
        p, i = ex[-1]
        c_close, c_hi, c_lo = cv
        hp, hi_ = (F["high"].iloc[p], F["high"].iloc[i]) if side == SHORT else (F["low"].iloc[p], F["low"].iloc[i])
        cp, ci = (c_hi[p], c_hi[i]) if side == SHORT else (c_lo[p], c_lo[i])
        lead = (f"Önceki salınım {'tepesi' if side == SHORT else 'dibi'}: {(F.index[p] + TR):%d.%m.%Y %H:%M} mumu, fiyat {hp:,.1f} "
                f"(mavi alan: solundaki ve sağındaki 5'er mum; sağdaki 5 mum kapanınca kesinleşti, {(F.index[p + K] + TR):%d.%m %H:%M}). "
                f"Yeni {'tepe' if side == SHORT else 'dip'}: {(F.index[i] + TR):%d.%m.%Y %H:%M}, fiyat {hi_:,.1f} "
                f"({'daha yüksek' if side == SHORT else 'daha alçak'}, {hi_ - hp:+,.1f}); CVD {'tepesi' if side == SHORT else 'dibi'} önceki salınımdakinden "
                f"{(ci - cp) / 1e6:+,.1f}M ({'daha düşük' if side == SHORT else 'daha yüksek'}): uyumsuzluk. Aradaki mum: {i - p}. "
                f"Karşılaştırma için o saatlerde bir 1h mumun deltası tipik olarak ±{np.median(np.abs(np.diff(c_close[p - 50:i + 1]))) / 1e6:,.0f}M.")
        parts.append(f"<section><h2>{name}</h2><p>{html.escape(lead)}</p>{chart(F, cv, p, i, side)}</section>")
    target = Path.home() / "Downloads" / "cvd-salinim-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>CVD salınım uyumsuzluğu</title><style>{CSS}</style>"
                      "<h1>CVD uyumsuzluğu, salınım seviyesinde (a): 2 örnek</h1>"
                      "<p>Salınım tepesi = tepesi hem önceki 5 hem sonraki 5 mumun tepesinden yüksek olan mum. Yeni tepe önceki salınım tepesini geçiyor, "
                      "CVD mumunun tepesi ise o salınımdaki CVD tepesinin altında kalıyor. Üst: fiyat, alt: CVD mumları (açılış = önceki kapanış). "
                      "Veri: Binance BTCUSDT perp, CVD = agresör alım − satım (USDT). Saatler Türkiye saati.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
