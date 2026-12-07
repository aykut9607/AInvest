r"""Examples of the score + R trade on 1h (Aykut, 29 Nov 2026): N.U and P.U, a high score that won, a high score that lost, a low score.

  .\venv\Scripts\python.exe -m signals.divergence.score_examples     -> Downloads\puan-r-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np

from signals.divergence.examples import CSS, PAD_L, PAD_R, TR, W, candles_svg
from signals.divergence.measure import LONG, SHORT
from signals.divergence.score_r import FEE_PCT, classify, context, rooms, score_of, simulate, weights
from signals.divergence.trigger_v2 import signals
from signals.divergence.turn_examples import EXTRA_CSS
from signals.divergence.turns import load

TF = "1h"


def chart(T, j: int, e: int, side: int, ext: float, sim: dict) -> str:
    up = side == SHORT
    first, last = max(0, j - 15), min(len(T) - 1, sim["end"] + 6)
    d = T.iloc[first: last + 1]
    n = len(d)
    unit = (W - PAD_L - PAD_R) / n
    x = lambda i: PAD_L + (i - first + 0.5) * unit          # noqa: E731
    lv = [sim["stop"], sim["half"], sim["target"], ext, T["close"].iloc[e]]
    lo, hi = min(d["low"].min(), *lv), max(d["high"].max(), *lv)
    pad = (hi - lo) * 0.05
    lo, hi = lo - pad, hi + pad
    H = 380
    yp = lambda v: 20 + (hi - v) / (hi - lo) * (H - 50)          # noqa: E731
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">', f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{H - 50}" class="frame" style="fill:none"/>',
         f'<rect class="turnspan" x="{x(j + 1) - unit / 2:.1f}" y="20" width="{(e - j) * unit:.1f}" height="{H - 50}"/>']
    candles_svg(o, d, x, yp, max(2.0, 0.6 * unit), first)
    for val, color, label in ((sim["stop"], "#8b1a1a", "stop"), (ext, "#d9534f", "tepe" if up else "dip"), (sim["half"], "#e08e0b", "+0,5R (yarısı)"),
                              (sim["target"], "#1b9e77", "hedef"), (T["close"].iloc[e], "#2a6fdb", "giriş")):
        o.append(f'<line x1="{x(e):.1f}" x2="{W - PAD_R}" y1="{yp(val):.1f}" y2="{yp(val):.1f}" style="stroke:{color};stroke-width:1.4;stroke-dasharray:5 4"/>'
                 f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(val) + 4:.1f}" style="fill:{color}">{label} {val:,.0f}</text>')
    o.append(f'<circle cx="{x(e):.1f}" cy="{yp(T["close"].iloc[e]):.1f}" r="5" style="fill:#2a6fdb"/>')
    for name, k, price in sim["events"]:
        color = "#1b9e77" if ("hedef" in name or "yarısı" in name) else "#d9534f" if name == "stop" else "#555"
        o.append(f'<circle cx="{x(k):.1f}" cy="{yp(price):.1f}" r="7" style="fill:none;stroke:{color};stroke-width:2.5"/>'
                 f'<text class="note" x="{x(k):.1f}" y="{yp(price) - 12:.1f}" text-anchor="middle">{html.escape(name)}</text>')
    for i in range(0, n, max(1, n // 8)):
        o.append(f'<text class="ax" x="{x(first + i):.1f}" y="{H - 8}" text-anchor="middle">{(d.index[i] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in {"5m", "15m", "30m", "1h", "4h", "1d"}}
    T = frames[TF]
    w, room = weights(), rooms()
    parts, n = [], 0
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        r = signals(TF, frames, side)
        ext_of = T["high"].to_numpy() if side == SHORT else T["low"].to_numpy()
        rows = []
        for j, e in sorted(zip(r["signal"], r["entry"]), key=lambda x: -x[1])[:400]:          # the most recent 400 are enough to pick from
            ext = float(ext_of[j])
            g = context(TF, T, int(j), ext, side)
            score, why = score_of(g, name, w)
            cls = classify(score)
            sim = simulate(T, int(e), ext, side, room[TF][name], cls)
            rows.append({"j": int(j), "e": int(e), "ext": ext, "score": score, "why": why, "cls": cls, "sim": sim})
        picks = [("yüksek puan, KAZANDI", next((x for x in rows if x["cls"] != "SCALP" and x["sim"]["r"] > 0.5), None)),
                 ("yüksek puan, KAYBETTİ", next((x for x in rows if x["cls"] != "SCALP" and x["sim"]["r"] == -1.0), None)),
                 ("düşük puan (SCALP)", next((x for x in rows if x["cls"] == "SCALP" and x["score"] < 0), None))]
        for label, x in picks:
            n += 1
            if x is None:
                parts.append(f"<section><h2>{n} · {name} · {label}: bulunamadı</h2></section>")
                continue
            sim = x["sim"]
            why = ", ".join(f"{g} {p:+g}" for g, p in x["why"]) or "puan alan bağlam yok"
            path = " → ".join(f"{(T.index[k] + TR):%d.%m %H:%M} {nm}" for nm, k, _ in sim["events"])
            lead = (f"Sinyal {(T.index[x['j']] + TR):%d.%m.%Y %H:%M}, {'tepe' if side == SHORT else 'dip'} {x['ext']:,.1f}; giriş {(T.index[x['e']] + TR):%d.%m %H:%M} "
                    f"{T['close'].iloc[x['e']]:,.1f}. Puan {x['score']:+g} ({why}) → {x['cls']}. Stop {sim['stop']:,.1f} ({'tepe' if side == SHORT else 'dip'} + SFP payı %{room[TF][name]:.2f}), "
                    f"risk %{sim['risk_pct']:.2f} = 1R; yarısı {sim['half']:,.1f}'de, hedef {sim['target']:,.1f}.")
            res = (f"Seyir: {path}. Sonuç {sim['r']:+.2f}R, komisyon (gidiş-dönüş %{FEE_PCT}) sonrası {sim['net']:+.2f}R.")
            parts.append(f"<section><h2>{n} · 1h {name} · {label}</h2><p>{html.escape(lead)}</p><p class='{'yes' if sim['r'] > 0 else 'no'}'>{html.escape(res)}</p>"
                         f"{chart(T, x['j'], x['e'], side, x['ext'], sim)}</section>")
            print(n, name, label, x["cls"], f"{sim['r']:+.2f}R", flush=True)
    target = Path.home() / "Downloads" / "puan-r-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>Puan + R örnekleri</title><style>{CSS}{EXTRA_CSS}</style>"
                      "<h1>Tetik v2 + puan + işlem yönetimi (1h)</h1>"
                      "<p>Puan = 4h / 1d bağlam gruplarının ölçülmüş katkıları (htf-baglam). Sınıf: puan &lt; 5 SCALP (hedef 1R), 5–12 SCALP_SWING (2R), ≥ 12 SWING (3R). "
                      "Stop = sinyalin tepesi + o dilimin SFP payı; +0,5R'de yarısı kapanır ve stop girişe çekilir; kalan yarı hedefe; en çok 100 mum. "
                      "Taralı alan = 5 mum bekleme. Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
