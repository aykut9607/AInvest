r"""8 examples of the signal-success test on 1h (X = 3 %): barbar and Aykut's rules, N.U / P.U, worked / failed (Aykut, 29 Nov 2026).

  barbar: the SERS41 RSI Divergence label (two RSI pivots, the label 5 candles after the second); entry = the label candle's close;
          the signal's top / bottom = the second pivot's price.
  ours:   divergence against the previous candle (rule 1) or two back confirmed on 30m (rule 2), the candle's high / low in the fib zone
          of the confirmed 1h leg (0.5 ... 0.886), the first such signal of the leg, then 5 candles in which no candle closed beyond its
          top; entry = the close of the 5th.
  worked = price went 3 % from the entry before any candle CLOSED beyond the signal's top (bottom); failed = that close came first.

  .\venv\Scripts\python.exe -m signals.divergence.success_examples     -> Downloads\basari-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import Candle
from signals.divergence.backtest2 import closes, rule2_flags, windows
from signals.divergence.examples import CSS, PAD_L, PAD_R, TR, W, candles_svg
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import WINDOW, first_per_leg, wait
from signals.divergence.turn_examples import EXTRA_CSS
from signals.divergence.turns import load
from signals.indicators.rsi_divergence import REGULAR_BEARISH, REGULAR_BULLISH, rsi, rsi_divergences

FRAME, LOWER, X = "1h", "30m", 3.0


def outcome(T: pd.DataFrame, e: int, ext: float, side: int) -> tuple[str, int | None]:
    h, l, c = T["high"].to_numpy(), T["low"].to_numpy(), T["close"].to_numpy()
    target = c[e] * (1 - X / 100) if side == SHORT else c[e] * (1 + X / 100)
    for k in range(e + 1, min(e + 1 + WINDOW, len(T))):
        broke = c[k] > ext if side == SHORT else c[k] < ext
        hit = l[k] <= target if side == SHORT else h[k] >= target
        if broke:
            return "failed", k
        if hit:
            return "worked", k
    return "undecided", None


def ours(T: pd.DataFrame, L: pd.DataFrame) -> list[dict]:
    ws = windows(T, FRAME)
    ct = closes(T)
    h, l = T["high"].to_numpy(), T["low"].to_numpy()
    out = []
    for side in (SHORT, LONG):
        ext_of = h if side == SHORT else l
        leg_id = np.full(len(T), -1)
        in_zone = np.zeros(len(T), dtype=bool)
        for n, w in enumerate(ws):
            if w["side"] != side:
                continue
            span = np.arange(ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right"))
            leg_id[span] = n
            r = (ext_of[span] - w["zero"]) / (w["one"] - w["zero"])
            in_zone[span] = (r >= 0.5) & (r <= 0.886)
        new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
        cand = np.flatnonzero(new & in_zone)
        cand = cand[cand >= 3]
        r1 = divergences(T, side, "RSI")[cand]
        r2 = rule2_flags(T, side, "rsi", L, cand)
        sig = cand[r1 | r2]
        first = first_per_leg(sig, leg_id[sig])
        entries, exts = wait(T, first, ext_of[first], side, 5, True)
        for e, x in zip(entries, exts):
            j = e - 5
            back = 1 if divergences(T, side, "RSI")[j] else 2
            w = ws[leg_id[j]]
            res, k = outcome(T, e, x, side)
            out.append({"method": "bizim", "side": side, "j": j, "ref": j - back, "e": e, "ext": x, "res": res, "k": k, "back": back,
                        "one": w["one"], "zero": w["zero"], "wait": (j + 1, e)})
    return out


def barbar(T: pd.DataFrame) -> list[dict]:
    candles = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume) for t, r in T.iterrows()]
    c = T["close"].to_numpy()
    out = []
    for d in rsi_divergences(candles):
        if d.kind not in (REGULAR_BULLISH, REGULAR_BEARISH):
            continue
        side = SHORT if d.kind == REGULAR_BEARISH else LONG
        e = d.confirmed_at
        if (c[e] > d.price if side == SHORT else c[e] < d.price):
            continue          # invalid: the entry close is already beyond the pivot's price
        res, k = outcome(T, e, d.price, side)
        out.append({"method": "barbar", "side": side, "j": d.pivot_index, "ref": d.previous_index, "e": e, "ext": d.price, "res": res, "k": k,
                    "wait": (d.pivot_index + 1, e)})
    return out


def chart(T: pd.DataFrame, osc: np.ndarray, ev: dict) -> str:
    side, j, ref, e, k = ev["side"], ev["j"], ev["ref"], ev["e"], ev["k"]
    up = side == SHORT
    first = max(0, min(ref, j) - 8)
    last = min(len(T) - 1, (k if k is not None else e + 30) + 8)
    d = T.iloc[first: last + 1]
    n = len(d)
    unit = (W - PAD_L - PAD_R) / n
    x = lambda i: PAD_L + (i - first + 0.5) * unit          # noqa: E731
    PH, IH, GAP = 320, 150, 28
    target = T["close"].iloc[e] * (1 - X / 100) if up else T["close"].iloc[e] * (1 + X / 100)
    lo = min(d["low"].min(), target); hi = max(d["high"].max(), ev["ext"])
    pad = (hi - lo) * 0.06
    lo, hi = lo - pad, hi + pad
    yp = lambda v: 20 + (hi - v) / (hi - lo) * PH          # noqa: E731
    v = osc[first: last + 1]
    a, b = np.nanmin(v), np.nanmax(v)
    pv = (b - a) * 0.1 or 1
    top = 20 + PH + GAP
    yi = lambda val: top + (b + pv - val) / (b - a + 2 * pv) * IH          # noqa: E731
    H = top + IH + 26
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">']
    w0, w1 = ev["wait"]
    o.append(f'<rect class="turnspan" x="{x(w0) - unit / 2:.1f}" y="20" width="{(w1 - w0 + 1) * unit:.1f}" height="{H - 46}"/>'
             f'<text class="ax" x="{x(w0) - unit / 2 + 2:.1f}" y="{H - 30}">{"etiket gecikmesi (5 mum)" if ev["method"] == "barbar" else "bekleme (5 mum)"}</text>')
    o.append(f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{PH}" class="frame" style="fill:none"/>'
             f'<text class="lbl" x="{PAD_L + 6}" y="34">{FRAME} · BYBIT:BTCUSD.P</text>'
             f'<rect x="{PAD_L}" y="{top}" width="{W - PAD_L - PAD_R}" height="{IH}" class="frame" style="fill:none"/>'
             f'<text class="lbl" x="{PAD_L + 6}" y="{top + 14}">RSI 14</text>')
    if "one" in ev:          # the fib zone of the leg
        z0, z1 = ev["zero"] + (ev["one"] - ev["zero"]) * 0.5, ev["zero"] + (ev["one"] - ev["zero"]) * 0.886
        if max(z0, z1) > lo and min(z0, z1) < hi:
            ya, yb = yp(min(max(z0, z1), hi)), yp(max(min(z0, z1), lo))
            o.append(f'<rect class="{"zone" if up else "zoneL"}" x="{PAD_L}" width="{W - PAD_L - PAD_R}" y="{ya:.1f}" height="{yb - ya:.1f}"/>')
    candles_svg(o, d, x, yp, max(2.0, 0.6 * unit), first)
    o.append(f'<polyline class="lrsi" points="{" ".join(f"{x(first + i):.1f},{yi(val):.1f}" for i, val in enumerate(v) if np.isfinite(val))}"/>')
    key = "high" if up else "low"
    for yf, v0, v1 in ((yp, T[key].iloc[ref], T[key].iloc[j]), (yi, osc[ref], osc[j])):
        o.append(f'<line class="mark" style="stroke:#d9534f;stroke-width:2.4" x1="{x(ref):.1f}" y1="{yf(v0):.1f}" x2="{x(j):.1f}" y2="{yf(v1):.1f}"/>'
                 f'<circle class="dot" cx="{x(ref):.1f}" cy="{yf(v0):.1f}" r="4"/><circle class="hit" cx="{x(j):.1f}" cy="{yf(v1):.1f}" r="5"/>')
    o.append(f'<text class="note" x="{x(j):.1f}" y="{yi(osc[j]) + (-10 if up else 18):.1f}" text-anchor="middle">RSI {osc[ref]:.1f} → {osc[j]:.1f}</text>')
    o.append(f'<line class="level" style="stroke:#d9534f;opacity:1" x1="{x(j):.1f}" x2="{W - PAD_R}" y1="{yp(ev["ext"]):.1f}" y2="{yp(ev["ext"]):.1f}"/>'
             f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(ev["ext"]) + 4:.1f}">{"tepe" if up else "dip"} {ev["ext"]:,.1f}</text>'
             f'<line class="level" style="stroke:#1b9e77;opacity:1" x1="{x(e):.1f}" x2="{W - PAD_R}" y1="{yp(target):.1f}" y2="{yp(target):.1f}"/>'
             f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(target) + 4:.1f}">hedef %{X:g} {target:,.1f}</text>'
             f'<line class="entry" x1="{x(e):.1f}" x2="{x(e):.1f}" y1="20" y2="{20 + PH}"/>'
             f'<circle cx="{x(e):.1f}" cy="{yp(T["close"].iloc[e]):.1f}" r="5" style="fill:#2a6fdb"/>'
             f'<text class="note" x="{x(e) + 6:.1f}" y="{yp(T["close"].iloc[e]) + (16 if up else -8):.1f}">giriş {T["close"].iloc[e]:,.1f}</text>')
    if k is not None:
        good = ev["res"] == "worked"
        py = yp(target) if good else yp(T["close"].iloc[k])
        o.append(f'<circle cx="{x(k):.1f}" cy="{py:.1f}" r="8" style="fill:none;stroke:{"#1b9e77" if good else "#d9534f"};stroke-width:3"/>'
                 f'<text class="note" x="{x(k):.1f}" y="{py + (-14 if (good != up) else 22):.1f}" text-anchor="middle">'
                 f'{"hedef geldi" if good else ("tepenin üstünde kapanış" if up else "dibin altında kapanış")}</text>')
    for i in range(0, n, max(1, n // 8)):
        o.append(f'<text class="ax" x="{x(first + i):.1f}" y="{H}" text-anchor="middle">{(d.index[i] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def section(T: pd.DataFrame, osc: np.ndarray, ev: dict, n: int) -> str:
    up = ev["side"] == SHORT
    Tm = lambda i: f"{(T.index[i] + TR):%d.%m.%Y %H:%M}"          # noqa: E731
    key = "high" if up else "low"
    res = {"worked": "BAŞARILI", "failed": "BAŞARISIZ", "undecided": "BELİRSİZ"}[ev["res"]]
    if ev["method"] == "barbar":
        how = (f"Barbar {'N.U' if up else 'P.U'}: RSI pivotları {Tm(ev['ref'])} ve {Tm(ev['j'])}; fiyat {T[key].iloc[ev['ref']]:,.1f} → {ev['ext']:,.1f} "
               f"({'HH' if up else 'LL'}), RSI {osc[ev['ref']]:.1f} → {osc[ev['j']]:.1f}. Etiket 5 mum sonra ({Tm(ev['e'])}), giriş o mumun kapanışı.")
    else:
        rule = "önceki mumla (1. kural)" if ev["back"] == 1 else "iki önceki mumla, 30m onaylı (2. kural)"
        ratio = (ev["ext"] - ev["zero"]) / (ev["one"] - ev["zero"])
        how = (f"Bizim {'N.U' if up else 'P.U'}: {Tm(ev['j'])} mumu {rule} uyumsuz; {'tepe' if up else 'dip'} {ev['ext']:,.1f} 1h bacağının {ratio:.3f}'ünde "
               f"(bölge 0,5 – 0,886), bacaktaki ilk sinyal. 5 mum boyunca {'tepenin üstünde' if up else 'dibin altında'} kapanış olmadı; giriş {Tm(ev['e'])} kapanışı.")
    after = (f"{Tm(ev['k'])}: " + ("girişten %3 hedef geldi." if ev["res"] == "worked" else
                                    f"{'tepenin üstünde' if up else 'dibin altında'} kapanış ({T['close'].iloc[ev['k']]:,.1f}) hedeften önce geldi.")) if ev["k"] is not None else "100 mumda ikisi de olmadı."
    title = f"{n} · {'Barbar' if ev['method'] == 'barbar' else 'Bizim kurallar'} · {'N.U (short)' if up else 'P.U (long)'} · {res}"
    return (f"<section><h2>{html.escape(title)}</h2><p>{html.escape(how)}</p><p class='{'yes' if ev['res'] == 'worked' else 'no'}'>{html.escape(after)}</p>"
            f"{chart(T, osc, ev)}</section>")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    T, L = load("BTC", FRAME), load("BTC", LOWER)
    osc_ours = T["rsi"].to_numpy()
    osc_bar = np.array([np.nan if v is None else v for v in rsi(list(T["close"].to_numpy()))])
    parts, n = [], 0
    for method, evs, osc in (("barbar", barbar(T), osc_bar), ("bizim", ours(T, L), osc_ours)):
        for side in (SHORT, LONG):
            for res in ("worked", "failed"):
                ev = next((x for x in sorted(evs, key=lambda x: -x["e"]) if x["side"] == side and x["res"] == res), None)
                n += 1
                if ev is None:
                    parts.append(f"<section><h2>{n} · {method} {side} {res}: bulunamadı</h2></section>")
                    continue
                parts.append(section(T, osc, ev, n))
                print(n, method, "N.U" if side == SHORT else "P.U", res, (T.index[ev["e"]] + TR).strftime("%d.%m.%Y %H:%M"))
    target = Path.home() / "Downloads" / "basari-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>Başarı örnekleri</title><style>{CSS}{EXTRA_CSS}</style>"
                      "<h1>Sinyal başarısı örnekleri · 1h · X = %3</h1>"
                      "<p>Başarılı = girişten %3, sinyalin tepesi (dibi) dışında kapanıştan önce (fitil serbest). Başarısız = önce o kapanış. "
                      "Kırmızı çizgi: uyumsuzluğun iki noktası (fiyat ve RSI). Taralı: barbarda etiket gecikmesi, bizimde bekleme. "
                      "Mavi: giriş. Kırmızı yatay: tepe/dip. Yeşil yatay: %3 hedef. Daire: sonuç mumu. Bizim örneklerde açık renk bant: fib bölgesi. "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
