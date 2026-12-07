r"""Example charts of the divergence against the previous candle, inside the re-short / re-long zone (Aykut, 28 Nov 2026).

  .\venv\Scripts\python.exe -m signals.divergence.examples [5m]     -> Downloads\uyumsuzluk-fib-5m.html

N.U only where price is back in the re-short zone: the 1h leg before it (previous 1h top = 1 -> the bottom after it = 0) retraced
0.5 ... 0.886 (LTF); a N.U down at the bottom is not a short. P.U the mirror (re-long zone of the previous 1h bottom -> top).
Picked from the real 1h turning points (1h zigzag 3 %), the most recent of each kind:
  RSI N.U, RSI P.U, CVD N.U, CVD P.U, RSI + CVD N.U, RSI + CVD P.U   (on the chosen frame, default 5m)
Divergence on the candle of the extreme: N.U = higher high than the previous candle, the indicator lower than the previous candle's;
P.U = lower low, the indicator higher. Times are Turkey time (UTC+3). TradingView: BYBIT:BTCUSD.P.
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import fib_ok, load

TR = pd.Timedelta("3h")
FIB_LEVELS = (0.0, 0.5, 0.618, 0.66, 0.786, 0.886, 1.0)
W, PAD_L, PAD_R = 1100, 10, 96
KINDS = (("RSI", "NU"), ("RSI", "PU"), ("CVD", "NU"), ("CVD", "PU"), ("RSI+CVD", "NU"), ("RSI+CVD", "PU"))
CSS = """body{font:14px/1.5 system-ui,sans-serif;margin:24px;background:#fbfbf9;color:#1d2433}h1{font-size:20px}h2{font-size:16px;margin:30px 0 4px}
section{max-width:1100px}.facts{color:#444;font-size:12.5px}.frame{fill:#fff;stroke:#e3e3df}.lbl{font-size:11px;fill:#777}.ax{font-size:10.5px;fill:#777}
.up line,.up rect{stroke:#1b9e77;fill:#1b9e77}.dn line,.dn rect{stroke:#d9534f;fill:#d9534f}.lrsi{fill:none;stroke:#6f42c1;stroke-width:1.4}
.lcvd{fill:none;stroke:#e08e0b;stroke-width:1.4}.guide{stroke:#ccc;stroke-dasharray:4 3}.mark{stroke:#1d2433;stroke-width:2}.dot{fill:#1d2433}
.note{font-size:12px;font-weight:600;fill:#1d2433}.entry{stroke:#2a6fdb;stroke-dasharray:3 4;opacity:.7}.fib{stroke:#999;stroke-dasharray:5 4}
.fibgp{stroke:#c58b00;stroke-width:1.3}.zone{fill:#d9534f;opacity:.08}.zoneL{fill:#1b9e77;opacity:.08}.leg{stroke:#2a6fdb;stroke-width:1.2;stroke-dasharray:6 4}
.zoombox{fill:none;stroke:#2a6fdb;stroke-width:1.5}.level{stroke:#1d2433;stroke-dasharray:4 3;opacity:.7}.hit{fill:#d9534f}
.drsi{fill:#6f42c1}.dcvd{fill:#e08e0b}"""


def pick(five: pd.DataFrame, h1: pd.DataFrame, tf: pd.DataFrame) -> dict[tuple[str, str], dict]:
    flags = {(k, s): divergences(tf, SHORT if s == "NU" else LONG, k) for k in ("RSI", "CVD") for s in ("NU", "PU")}
    hi, lo = h1["high"].to_numpy(), h1["low"].to_numpy()
    pts = zigzag(hi, lo, TURN["1h"])
    found: dict[tuple[str, str], dict] = {}
    for n in range(len(pts) - 1, 1, -1):
        i, kind = pts[n]
        if not fib_ok(pts, n, hi, lo, "1h"):
            continue
        s = "NU" if kind == 1 else "PU"
        start = h1.index[i]
        window = five.loc[start: start + pd.Timedelta("1h") - pd.Timedelta("1ns")]
        if window.empty:
            continue
        moment = window["high"].idxmax() if kind == 1 else window["low"].idxmin()
        j = tf.index.searchsorted(moment, side="right") - 1
        rsi, cvd = bool(flags[("RSI", s)][j]), bool(flags[("CVD", s)][j])
        (a, _), (b, _) = pts[n - 2], pts[n - 1]
        one, zero = (hi[a], lo[b]) if kind == 1 else (lo[a], hi[b])
        ex = {"j": j, "side": SHORT if kind == 1 else LONG, "one": one, "zero": zero, "t_one": h1.index[a], "t_zero": h1.index[b],
              "ratio": (hi[i] - zero) / (one - zero) if kind == 1 else (zero - lo[i]) / (zero - one)}
        for key, ok in ((("RSI", s), rsi and not cvd), (("CVD", s), cvd and not rsi), (("RSI+CVD", s), rsi and cvd)):
            if ok and key not in found:
                found[key] = ex
        if len(found) == len(KINDS):
            break
    return found


def candles_svg(o: list[str], d: pd.DataFrame, x, yp, body: float, first: int) -> None:
    for k, (_, c) in enumerate(d.iterrows()):
        i = first + k
        css = "up" if c["close"] >= c["open"] else "dn"
        t0, t1 = yp(max(c["open"], c["close"])), yp(min(c["open"], c["close"]))
        o.append(f'<g class="{css}"><line x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{yp(c["high"]):.1f}" y2="{yp(c["low"]):.1f}"/>'
                 f'<rect x="{x(i) - body / 2:.1f}" y="{t0:.1f}" width="{body:.1f}" height="{max(1.0, t1 - t0):.1f}"/></g>')


def overview(tf: pd.DataFrame, frame: str, ex: dict, zoom: tuple[int, int]) -> str:
    """The whole leg with its fib, small: 1 on the wick of the top, 0 on the wick of the bottom (the mirror for P.U)."""
    j, side = ex["j"], ex["side"]
    a_idx, b_idx = tf.index.searchsorted(ex["t_one"]), tf.index.searchsorted(ex["t_zero"])
    first, last = max(0, a_idx - 6), min(len(tf) - 1, j + ex.get("after", 30))
    if last - first > 500:
        first = last - 500
    d = tf.iloc[first: last + 1]
    n, H = len(d), 230
    levels = [(r, ex["zero"] + (ex["one"] - ex["zero"]) * r) for r in FIB_LEVELS]
    lo = min(d["low"].min(), min(p for _, p in levels))
    hi = max(d["high"].max(), max(p for _, p in levels))
    pad = (hi - lo) * 0.04
    lo, hi = lo - pad, hi + pad
    x = lambda i: PAD_L + (i - first + 0.5) / n * (W - PAD_L - PAD_R)          # noqa: E731
    yp = lambda v: 10 + (hi - v) / (hi - lo) * (H - 30)          # noqa: E731
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">', f'<rect x="{PAD_L}" y="10" width="{W - PAD_L - PAD_R}" height="{H - 30}" class="frame"/>']
    z0 = [p for r, p in levels if r == 0.5][0]
    z1 = [p for r, p in levels if r == 0.886][0]
    o.append(f'<rect class="{"zone" if side == SHORT else "zoneL"}" x="{PAD_L}" width="{W - PAD_L - PAD_R}" y="{min(yp(z0), yp(z1)):.1f}" height="{abs(yp(z0) - yp(z1)):.1f}"/>')
    for r, p in levels:
        o.append(f'<line class="{"fibgp" if r in (0.618, 0.66) else "fib"}" x1="{PAD_L}" x2="{W - PAD_R}" y1="{yp(p):.1f}" y2="{yp(p):.1f}"/>'
                 f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(p) + 4:.1f}">{r:g} · {p:,.1f}</text>')
    candles_svg(o, d, x, yp, max(0.6, 0.6 * (W - PAD_L - PAD_R) / n), first)
    if a_idx >= first:
        o.append(f'<line class="leg" x1="{x(a_idx):.1f}" y1="{yp(ex["one"]):.1f}" x2="{x(b_idx):.1f}" y2="{yp(ex["zero"]):.1f}"/>')
    o.append(f'<rect class="zoombox" x="{x(zoom[0]) - 3:.1f}" y="12" width="{x(zoom[1]) - x(zoom[0]) + 6:.1f}" height="{H - 34}"/>'
             f'<text class="ax" x="{x(zoom[0]):.1f}" y="{H - 6}">yakın plan ↓</text>')
    for k in range(0, n, max(1, n // 6)):
        o.append(f'<text class="ax" x="{x(first + k):.1f}" y="{H - 6}" text-anchor="middle">{(d.index[k] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def zoomed(tf: pd.DataFrame, frame: str, ex: dict, kind: str, first: int, last: int) -> str:
    """Around the divergence only, every scale fitted to these candles, the previous candle's level drawn across."""
    j, side = ex["j"], ex["side"]
    d = tf.iloc[first: last + 1]
    n = len(d)
    x = lambda i: PAD_L + (i - first + 0.5) / n * (W - PAD_L - PAD_R)          # noqa: E731
    PH, IH, GAP = 320, 150, 30
    panels = [p for p in ("rsi", "cvd") if p.upper() in kind]
    lo, hi = d["low"].min(), d["high"].max()
    pad = (hi - lo) * 0.08
    lo, hi = lo - pad, hi + pad
    yp = lambda v: 20 + (hi - v) / (hi - lo) * PH          # noqa: E731
    scales, top = {}, 20 + PH + GAP
    for p in panels:
        v = d[p].to_numpy()
        a, b = np.nanmin(v), np.nanmax(v)
        padv = (b - a) * 0.12 or 1
        scales[p] = (top, lambda val, t=top, a=a - padv, b=b + padv: t + (b - val) / (b - a) * IH)
        top += IH + GAP
    H = top + 6
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">',
         f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{PH}" class="frame"/><text class="lbl" x="{PAD_L + 6}" y="34">Yakın plan · fiyat (BYBIT:BTCUSD.P {frame})</text>']
    for p in panels:
        t = scales[p][0]
        o.append(f'<rect x="{PAD_L}" y="{t}" width="{W - PAD_L - PAD_R}" height="{IH}" class="frame"/>'
                 f'<text class="lbl" x="{PAD_L + 6}" y="{t + 14}">{"RSI 14" if p == "rsi" else "CVD (USD, perp agresör alış − satış)"}</text>')
    for r in FIB_LEVELS:          # fib levels that fall inside this close-up
        p = ex["zero"] + (ex["one"] - ex["zero"]) * r
        if lo < p < hi:
            o.append(f'<line class="{"fibgp" if r in (0.618, 0.66) else "fib"}" x1="{PAD_L}" x2="{W - PAD_R}" y1="{yp(p):.1f}" y2="{yp(p):.1f}"/>'
                     f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(p) + 4:.1f}">fib {r:g} · {p:,.1f}</text>')
    candles_svg(o, d, x, yp, max(2.0, 0.6 * (W - PAD_L - PAD_R) / n), first)
    for p in panels:
        yf = scales[p][1]
        line = " ".join(f"{x(first + k):.1f},{yf(v):.1f}" for k, v in enumerate(d[p].to_numpy()) if np.isfinite(v))
        o.append(f'<polyline class="{"lrsi" if p == "rsi" else "lcvd"}" points="{line}"/>')
        for k, v in enumerate(d[p].to_numpy()):
            if np.isfinite(v):
                o.append(f'<circle class="{"drsi" if p == "rsi" else "dcvd"}" cx="{x(first + k):.1f}" cy="{yf(v):.1f}" r="2"/>')
    prev, cur = tf.iloc[j - 1], tf.iloc[j]
    key = "high" if side == SHORT else "low"
    rows = [(yp, prev[key], cur[key], f"{'HH' if side == SHORT else 'LL'}: {prev[key]:,.1f} → {cur[key]:,.1f} "
             f"({'+' if side == SHORT else '−'}{abs(cur[key] - prev[key]):,.1f})", f"{prev[key]:,.1f}")]
    if "rsi" in panels:
        rows.append((scales["rsi"][1], prev["rsi"], cur["rsi"], f"RSI {'LH' if side == SHORT else 'HL'}: {prev['rsi']:.2f} → {cur['rsi']:.2f} "
                     f"({cur['rsi'] - prev['rsi']:+.2f})", f"{prev['rsi']:.2f}"))
    if "cvd" in panels:
        rows.append((scales["cvd"][1], prev["cvd"], cur["cvd"], f"CVD {'düştü' if cur['cvd'] < prev['cvd'] else 'yükseldi'}: mumun deltası "
                     f"{cur['delta'] / 1e6:+.2f} M$", f"{prev['cvd'] / 1e6:,.1f} M$"))
    for yf, v0, v1, text, level in rows:
        o.append(f'<line class="level" x1="{x(j - 1):.1f}" x2="{x(min(last, j + 6)):.1f}" y1="{yf(v0):.1f}" y2="{yf(v0):.1f}"/>'
                 f'<text class="ax" x="{x(min(last, j + 6)) + 4:.1f}" y="{yf(v0) + 4:.1f}">önceki mum {level}</text>'
                 f'<line class="mark" x1="{x(j - 1):.1f}" y1="{yf(v0):.1f}" x2="{x(j):.1f}" y2="{yf(v1):.1f}"/>'
                 f'<circle class="dot" cx="{x(j - 1):.1f}" cy="{yf(v0):.1f}" r="4.5"/><circle class="dot hit" cx="{x(j):.1f}" cy="{yf(v1):.1f}" r="5"/>'
                 f'<text class="note" x="{x(j) - 10:.1f}" y="{yf(v1) + (-12 if (v1 > v0) else 20):.1f}" text-anchor="end">{html.escape(text)}</text>')
    o.append(f'<line class="entry" x1="{x(j):.1f}" x2="{x(j):.1f}" y1="20" y2="{H - 10}"/>')
    for k in range(0, n, max(1, n // 9)):
        o.append(f'<text class="ax" x="{x(first + k):.1f}" y="{H}" text-anchor="middle">{(d.index[k] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def chart(tf: pd.DataFrame, frame: str, ex: dict, kind: str, title: str, explain: str) -> str:
    j, side = ex["j"], ex["side"]
    first, last = max(1, j - 24), min(len(tf) - 1, j + 12)
    prev, cur = tf.iloc[j - 1], tf.iloc[j]
    key = "high" if side == SHORT else "low"
    word = "tepe" if side == SHORT else "dip"
    t0, t1 = tf.index[j - 1] + TR, tf.index[j] + TR
    facts = (f"Önceki mum {t0:%d.%m.%Y %H:%M}: {word} {prev[key]:,.1f}, RSI {prev['rsi']:.2f}, delta {prev['delta'] / 1e6:+.2f} M$ · "
             f"Uyumsuz mum {t1:%d.%m.%Y %H:%M}: {word} {cur[key]:,.1f}, RSI {cur['rsi']:.2f}, delta {cur['delta'] / 1e6:+.2f} M$, kapanış (giriş) {cur['close']:,.1f} · "
             f"Fib: {'tepe' if side == SHORT else 'dip'} (1) {ex['one']:,.1f} {(ex['t_one'] + TR):%d.%m %H:%M} → {'dip' if side == SHORT else 'tepe'} (0) "
             f"{ex['zero']:,.1f} {(ex['t_zero'] + TR):%d.%m %H:%M}; uyumsuz {word} bacağın {ex['ratio']:.3f}'ünde")
    return (f"<section><h2>{html.escape(title)}</h2><p>{html.escape(explain)}</p><p class='facts'>{html.escape(facts)}</p>"
            f"{overview(tf, frame, ex, (first, last))}{zoomed(tf, frame, ex, kind, first, last)}</section>")


def explain(kind: str, s: str) -> str:
    if s == "NU":
        what = {"RSI": "RSI önceki mumun RSI'sinin altında kaldı (LH)", "CVD": "CVD önceki mumdan düşük kaldı (o mumda agresif satış ağır bastı, delta eksi)",
                "RSI+CVD": "hem RSI önceki mumun altında kaldı (LH) hem CVD düştü (delta eksi)"}[kind]
        return (f"Fiyat 1h'in önceki düşüş bacağının 0,5 – 0,886'sına geri çıktı (kırmızı taralı reshort bölgesi). Bu bölgede mum önceki mumdan "
                f"daha yüksek tepe yaptı (HH), ama {what} → N.U, short; giriş bu mumun kapanışı.")
    what = {"RSI": "RSI önceki mumun RSI'sinin üstünde kaldı (HL)", "CVD": "CVD önceki mumdan yüksek kaldı (o mumda agresif alış ağır bastı, delta artı)",
            "RSI+CVD": "hem RSI önceki mumun üstünde kaldı (HL) hem CVD yükseldi (delta artı)"}[kind]
    return (f"Fiyat 1h'in önceki yükseliş bacağının 0,5 – 0,886'sına geri indi (yeşil taralı relong bölgesi). Bu bölgede mum önceki mumdan "
            f"daha düşük dip yaptı (LL), ama {what} → P.U, long; giriş bu mumun kapanışı.")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frame = next((a for a in sys.argv[1:] if a in ("5m", "15m", "30m", "45m", "1h")), "5m")
    five, h1, tf = load("BTC", "5m"), load("BTC", "1h"), load("BTC", frame)
    found = pick(five, h1, tf)
    parts, missing = [], []
    for n, (kind, s) in enumerate(KINDS, 1):
        if (kind, s) not in found:
            missing.append(f"{kind} {s}")
            continue
        title = f"{n} · {kind} {'N.U (short)' if s == 'NU' else 'P.U (long)'} · fib bölgesinde · {frame}"
        parts.append(chart(tf, frame, found[(kind, s)], kind, title, explain(kind, s)))
    target = Path.home() / "Downloads" / f"uyumsuzluk-fib-{frame}.html"
    page = (f"<!doctype html><meta charset='utf-8'><title>Uyumsuzluk + fib {frame}</title><style>{CSS}</style>"
            f"<h1>BTC {frame}: fib bölgesinde uyumsuzluk (önceki mumla kıyas)</h1>"
            "<p>Fib: 1h'in önceki bacağı (mavi kesikli çizgi; N.U için önceki tepe = 1, sonraki dip = 0). Taralı alan 0,5 – 0,886 (LTF reshort/relong bölgesi). "
            "Siyah çizgi: önceki mum → uyumsuz mum. Mavi dikey çizgi: giriş (uyumsuz mumun kapanışı). Saatler Türkiye saati. "
            "CVD'nin seviyesi TradingView'le tutmaz (bizimki 2023'ten beri birikir), mumdan muma artış/azalış tutar.</p>"
            + "".join(parts) + (f"<p>Bulunamayan: {', '.join(missing)}</p>" if missing else ""))
    target.write_text(page, encoding="utf-8")
    print(target, "|", len(parts), "grafik")


if __name__ == "__main__":
    main()
