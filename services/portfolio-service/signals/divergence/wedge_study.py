r"""Falling tops against rising bottoms (and wedges): success, fakes, 8 examples (Aykut, 29 Nov 2026). Rules: wedges.py.

  .\venv\Scripts\python.exe -m signals.divergence.wedge_study     -> signals/reports/trend-ucgen.md + Downloads\ucgen-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.examples import CSS, PAD_L, PAD_R, TR, W, candles_svg
from signals.divergence.trigger_v2 import LAST_YEAR
from signals.divergence.turns import load
from signals.divergence.levels import atr
from signals.divergence.wedges import Wedge, find

LTF, HTF = ("15m", "30m", "1h", "2h"), ("4h", "6h", "8h", "12h", "1d", "3d", "1w")
MAIN = "düşen tepe + yükselen dip"
REPORT = Path(__file__).resolve().parents[1] / "reports" / "trend-ucgen.md"


def chart(D: pd.DataFrame, w: Wedge) -> str:
    first, last = max(0, w.start - 12), min(len(D) - 1, w.end + 12)
    d = D.iloc[first: last + 1]
    n = len(d)
    unit = (W - PAD_L - PAD_R) / n
    x = lambda i: PAD_L + (i - first + 0.5) * unit          # noqa: E731
    lo, hi = min(d["low"].min(), w.target), max(d["high"].max(), w.target)
    pad = (hi - lo) * 0.05
    lo, hi = lo - pad, hi + pad
    H = 400
    yp = lambda v: 20 + (hi - v) / (hi - lo) * (H - 50)          # noqa: E731
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">', f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{H - 50}" class="frame" style="fill:none"/>']
    candles_svg(o, d, x, yp, max(1.5, 0.6 * unit), first)
    for line in (w.up, w.lo):
        s = line[0]
        o.append(f'<line x1="{x(s):.1f}" y1="{yp(w.at(line, s)):.1f}" x2="{x(w.brk):.1f}" y2="{yp(w.at(line, w.brk)):.1f}" style="stroke:#d62728;stroke-width:2"/>')
        e = min(w.end, int(w.apex))
        o.append(f'<line x1="{x(w.brk):.1f}" y1="{yp(w.at(line, w.brk)):.1f}" x2="{x(e):.1f}" y2="{yp(w.at(line, e)):.1f}" '
                 'style="stroke:#d62728;stroke-width:1.2;stroke-dasharray:5 4"/>')
    for i, kd, p in w.points:
        o.append(f'<circle cx="{x(i):.1f}" cy="{yp(p):.1f}" r="6" style="fill:none;stroke:#2a6fdb;stroke-width:2"/>')
    o.append(f'<line x1="{x(w.brk):.1f}" x2="{W - PAD_R}" y1="{yp(w.target):.1f}" y2="{yp(w.target):.1f}" style="stroke:#1b9e77;stroke-width:1.4;stroke-dasharray:6 4"/>'
             f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(w.target) + 4:.1f}" style="fill:#1b9e77">hedef {w.target:,.0f}</text>')
    c = D["close"].to_numpy()
    o.append(f'<circle cx="{x(w.brk):.1f}" cy="{yp(c[w.brk]):.1f}" r="6" style="fill:#e08e0b"/>'
             f'<text class="note" x="{x(w.brk):.1f}" y="{yp(c[w.brk]) + (22 if w.side == -1 else -12):.1f}" text-anchor="middle">kırılım</text>')
    col = "#1b9e77" if w.result == "başarılı" else "#d62728"
    yv = (D["high"] if w.side == 1 else D["low"]).iloc[w.end] if w.result == "başarılı" else c[w.end]
    o.append(f'<circle cx="{x(w.end):.1f}" cy="{yp(yv):.1f}" r="9" style="fill:none;stroke:{col};stroke-width:3"/>'
             f'<text class="note" x="{x(w.end):.1f}" y="{yp(yv) - 14:.1f}" text-anchor="middle">{"hedef" if w.result == "başarılı" else "içeride kapanış (fake)"}</text>')
    for i in range(0, n, max(1, n // 8)):
        o.append(f'<text class="ax" x="{x(first + i):.1f}" y="{H - 8}" text-anchor="middle">{(d.index[i] + TR):%d.%m.%y %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def rows_of(F: str, D: pd.DataFrame) -> list[dict]:
    out = []
    a = atr(D)
    for w in find(D):
        pos = (w.brk - w.start) / (w.apex - w.start)
        sq = w.width_brk / w.width0
        far = abs(w.target - D["close"].iloc[w.brk]) / float(a[w.brk])
        out.append({"F": F, "w": w, "kind": w.kind, "side": "yukarı" if w.side == 1 else "aşağı", "result": w.result, "after": w.after_fake,
                    "touches": "4" if w.touches == 4 else "5" if w.touches == 5 else "6+",
                    "pos": "erken (<%60)" if pos < 0.6 else "orta (%60–80)" if pos < 0.8 else "geç (>%80)",
                    "squeeze": "az (genişliğin >%50'si)" if sq > 0.5 else "orta (%25–50)" if sq > 0.25 else "çok sıkışmış (<%25)",
                    "far": "yakın (<2 ATR)" if far < 2 else "orta (2–5 ATR)" if far < 5 else "uzak (≥5 ATR)",
                    "dist": abs(w.target / D["close"].iloc[w.brk] - 1) * 100, "last": D.index[w.brk] >= LAST_YEAR,
                    "bars": (w.end - w.brk) if w.end is not None else np.nan})
    return out


def table(S: pd.DataFrame, by: str | None) -> list[str]:
    lines = []
    groups = [("hepsi", S)] if by is None else [(k, g) for k, g in S.groupby(by, sort=False)]
    for k, g in groups:
        n = len(g)
        dec = g[g.result != "açık"]
        fk = g[g.result == "fake"]
        gl = g[g["last"]]
        lines.append(f"| {k} | {n} | %{100 * (g.result == 'başarılı').mean():.0f} | %{100 * (g.result == 'fake').mean():.0f} | %{100 * (g.result == 'açık').mean():.0f} | "
                     f"%{100 * (fk.after == 'ters yönde başlangıca gitti').mean() if len(fk) else 0:.0f} | "
                     f"%{100 * (fk.after == 'sonra yine kırılım yönünde başlangıca gitti').mean() if len(fk) else 0:.0f} | "
                     f"%{g.dist.median():.1f} | " + (f"%{100 * (gl.result == 'başarılı').mean():.0f} ({len(gl)})" if len(gl) else "–") + " |")
    return lines


HEAD = ["| | kırılım | başarılı | fake | açık | fake → ters başlangıç | fake → yine kırılım yönü | hedef uzaklığı (medyan) | son 1 yıl başarılı |",
        "|---|---|---|---|---|---|---|---|---|"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in LTF + HTF}
    rows = []
    for F in LTF + HTF:
        rows += rows_of(F, frames[F])
        print("  ", F, len(rows), flush=True)
    S = pd.DataFrame(rows)
    S["grup"] = np.where(S.F.isin(LTF), "LTF (15m–2h)", "HTF (4h–1w)")
    lines = ["# Daralan trend çizgileri: düşen tepeler + yükselen dipler (BYBIT:BTCUSD.P, 27.11.2023 – 27.11.2026)", "",
             " ".join(x.strip() for x in sys.modules["signals.divergence.wedges"].__doc__.strip().split("\n")), "",
             "Başarılı = kırılım yönünde, kırılan çizginin başlangıç fitiline gitti (içeride kapanıştan önce). Fake = önce yeniden içeride kapanış. "
             "Açık = süre içinde ikisi de olmadı. 'fake → …' sütunları fake olanların içinden.", ""]
    T = S
    lines += ["## LTF / HTF", ""] + HEAD + table(T, "grup") + [""]
    lines += ["## Dilim", ""] + HEAD + table(T, "F") + [""]
    for grp in ("LTF (15m–2h)", "HTF (4h–1w)"):
        G = T[T.grup == grp]
        for by, name in (("side", "kırılım yönü"), ("touches", "dokunuş sayısı (4 = yalnız çizgileri kuran noktalar)"),
                         ("squeeze", "sıkışma (kırılımda çizgiler arası / başlangıç bacağı)"), ("pos", "kırılımın yeri (başlangıçtan uca)"),
                         ("far", "hedefin kırılım kapanışına uzaklığı")):
            lines += [f"### {grp} · {name}", ""] + HEAD + table(G, by) + [""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)

    # 8 examples: LTF (1h, 2h) and HTF (4h ... 1d), the main structure, the most recent with 5+ touches
    parts, k = [], 0
    for grp, frs in (("LTF", ("1h", "2h")), ("HTF", ("4h", "6h", "8h", "12h", "1d"))):
        G = S[(S.kind == MAIN) & S.F.isin(frs)].copy()
        G["t"] = [frames[F].index[r.w.brk] for F, r in zip(G.F, G.itertuples())]
        G = G.sort_values("t", ascending=False)
        for res, label in (("başarılı", "BAŞARILI"), ("fake", "BAŞARISIZ (fake)")):
            pick = G[(G.result == res) & (G.touches != "4")].head(2)
            if len(pick) < 2:
                pick = G[G.result == res].head(2)
            for r in pick.itertuples():
                k += 1
                w, D = r.w, frames[r.F]
                c = D["close"].to_numpy()
                lead = (f"{r.F} · {r.kind} · {w.touches} dokunuş. Üst çizgi {(D.index[w.up[0]] + TR):%d.%m.%Y %H:%M} tepesi {w.up[1]:,.1f}'den, alt çizgi "
                        f"{(D.index[w.lo[0]] + TR):%d.%m.%Y %H:%M} dibi {w.lo[1]:,.1f}'den. Yapı {(D.index[w.known] + TR):%d.%m %H:%M}'de belli oldu "
                        f"(4. salınım onaylandı). Kırılım {(D.index[w.brk] + TR):%d.%m.%Y %H:%M}, {r.side}, kapanış {c[w.brk]:,.1f}; hedef = "
                        f"{'üst' if w.side == 1 else 'alt'} çizginin başlangıç fitili {w.target:,.1f} (%{r.dist:.1f}). Sonuç: "
                        + (f"{(D.index[w.end] + TR):%d.%m %H:%M}'de hedefe ulaştı ({w.end - w.brk} mum)." if res == "başarılı" else
                           f"{(D.index[w.end] + TR):%d.%m %H:%M}'de yeniden içeride kapandı ({w.end - w.brk} mum); sonra: {w.after_fake}."))
                parts.append(f"<section><h2>{k} · {grp} · {label}</h2><p>{html.escape(lead)}</p>{chart(D, w)}</section>")
                print(k, grp, label, r.F, flush=True)
    target = Path.home() / "Downloads" / "ucgen-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>Üçgen örnekleri</title><style>{CSS}</style>"
                      "<h1>Düşen tepeler + yükselen dipler: 8 örnek</h1>"
                      "<p>Kırmızı = trend çizgileri (fitilden başlar; kırılıma kadar düz, sonrası kesik). Mavi daire = çizgileri kuran ve sonra dokunan "
                      "salınımlar. Turuncu = kırılım kapanışı. Yeşil kesik = hedef (kırılan çizginin başlangıç fitili). Halka = sonuç. "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
