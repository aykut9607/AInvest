r"""Examples for backtest 1 (Aykut, 28 Nov 2026): a real top / bottom of a frame, looked at down to a small frame.

  .\venv\Scripts\python.exe -m signals.divergence.turn_examples     -> Downloads\tepe-dip-uyumsuzluk-ornekleri.html

8 charts: 1h tops and bottoms looked at on 5m, 4h tops and bottoms looked at on 15m; for each, one WITH a divergence on the small
candle of the extreme (RSI and CVD both) and one WITHOUT (neither). Tops / bottoms: the percent zigzag of the frame
(signals/divergence/swings.py: 1h 3 %, 4h 5 %; confirmed only by a later candle). The small candle that holds the exact extreme
is compared with the small candle before it: N.U = higher high, RSI lower / CVD lower; P.U = lower low, RSI higher / CVD higher.
The fib of the frame's previous leg is reported too (in the zone = 0.5 ... 0.886 on 1h, 0.34 ... 0.886 on 4h).
Most recent example of each; Turkey time; BYBIT:BTCUSD.P.
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.examples import CSS, PAD_L, PAD_R, TR, W, candles_svg
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import FIB_MAX, FIB_MIN, LTF, load

PAIRS = (("1h", "5m"), ("4h", "15m"))
EXTRA_CSS = ".turnspan{fill:#2a6fdb;opacity:.07}.zoombox{fill:none;stroke:#2a6fdb;stroke-width:1.5}.level{stroke:#1d2433;stroke-dasharray:4 3;opacity:.7}" \
            ".hit{fill:#d9534f}.miss{fill:#999}.drsi{fill:#6f42c1}.dcvd{fill:#e08e0b}.yes{color:#b02a37;font-weight:600}.no{color:#555;font-weight:600}"


def fib_of(pts, n, hi, lo, frame):
    if n < 2:
        return None
    (a, _), (b, _), (c, kind) = pts[n - 2], pts[n - 1], pts[n]
    one, zero = (hi[a], lo[b]) if kind == 1 else (lo[a], hi[b])
    ext = hi[c] if kind == 1 else lo[c]
    ratio = (ext - zero) / (one - zero)
    low_edge = FIB_MIN["LTF" if frame in LTF else "HTF"]
    return {"one": one, "zero": zero, "ratio": ratio, "in": bool(low_edge <= ratio <= FIB_MAX), "a": a, "b": b, "low_edge": low_edge}


def find(big: str, small: str) -> dict[str, dict]:
    five, B, S = load("BTC", "5m"), load("BTC", big), load("BTC", small)
    hi, lo = B["high"].to_numpy(), B["low"].to_numpy()
    pts = zigzag(hi, lo, TURN[big])
    flags = {(side, k): divergences(S, side, k) for side in (SHORT, LONG) for k in ("RSI", "CVD")}
    step = B.index[1] - B.index[0]
    found: dict[str, dict] = {}
    for n in range(len(pts) - 1, 1, -1):
        i, kind = pts[n]
        side = SHORT if kind == 1 else LONG
        start = B.index[i]
        window = five.loc[start: start + step - pd.Timedelta("1ns")]
        if window.empty:
            continue
        moment = window["high"].idxmax() if kind == 1 else window["low"].idxmin()
        j = S.index.searchsorted(moment, side="right") - 1
        rsi, cvd = bool(flags[(side, "RSI")][j]), bool(flags[(side, "CVD")][j])
        name = ("tepe" if kind == 1 else "dip") + ("|var" if rsi and cvd else "|yok" if not rsi and not cvd else "|")
        if name.endswith("|") or name in found:
            continue
        found[name] = {"big": big, "small": small, "i": i, "j": j, "side": side, "moment": moment, "start": start, "step": step,
                       "fib": fib_of(pts, n, hi, lo, big), "prev_pt": pts[n - 1][0], "next_pt": pts[n + 1][0] if n + 1 < len(pts) else None}
        if len(found) == 4:
            break
    return found, B, S


def overview(B: pd.DataFrame, ex: dict) -> str:
    i, side, fib = ex["i"], ex["side"], ex["fib"]
    first = max(0, min(i - 40, (fib["a"] - 3) if fib else i - 40))
    last = min(len(B) - 1, i + 25)
    d = B.iloc[first: last + 1]
    n, H = len(d), 250
    prices = [d["low"].min(), d["high"].max()] + ([fib["one"], fib["zero"]] if fib else [])
    lo, hi = min(prices), max(prices)
    pad = (hi - lo) * 0.05
    lo, hi = lo - pad, hi + pad
    x = lambda k: PAD_L + (k - first + 0.5) / n * (W - PAD_L - PAD_R)          # noqa: E731
    yp = lambda v: 10 + (hi - v) / (hi - lo) * (H - 32)          # noqa: E731
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">', f'<rect x="{PAD_L}" y="10" width="{W - PAD_L - PAD_R}" height="{H - 32}" class="frame"/>',
         f'<text class="lbl" x="{PAD_L + 6}" y="24">{ex["big"]} · BYBIT:BTCUSD.P · {"tepe" if side == SHORT else "dip"} ve önceki bacağın fib\'i</text>']
    if fib:
        lvl = lambda r: fib["zero"] + (fib["one"] - fib["zero"]) * r          # noqa: E731
        z0, z1 = lvl(fib["low_edge"]), lvl(FIB_MAX)
        o.append(f'<rect class="{"zone" if side == SHORT else "zoneL"}" x="{PAD_L}" width="{W - PAD_L - PAD_R}" y="{min(yp(z0), yp(z1)):.1f}" height="{abs(yp(z0) - yp(z1)):.1f}"/>')
        for r in (0.0, fib["low_edge"], 0.618, 0.66, 0.786, 0.886, 1.0):
            o.append(f'<line class="{"fibgp" if r in (0.618, 0.66) else "fib"}" x1="{PAD_L}" x2="{W - PAD_R}" y1="{yp(lvl(r)):.1f}" y2="{yp(lvl(r)):.1f}"/>'
                     f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(lvl(r)) + 4:.1f}">{r:g} · {lvl(r):,.1f}</text>')
        if fib["a"] >= first:
            o.append(f'<line class="leg" x1="{x(fib["a"]):.1f}" y1="{yp(fib["one"]):.1f}" x2="{x(fib["b"]):.1f}" y2="{yp(fib["zero"]):.1f}"/>')
    candles_svg(o, d, x, yp, max(1.0, 0.6 * (W - PAD_L - PAD_R) / n), first)
    ext = B["high"].iloc[i] if side == SHORT else B["low"].iloc[i]
    o.append(f'<rect class="zoombox" x="{x(i) - 5:.1f}" y="12" width="10" height="{H - 36}"/>'
             f'<text class="note" x="{x(i) + 8:.1f}" y="{yp(ext) + (-6 if side == SHORT else 16):.1f}">{"tepe" if side == SHORT else "dip"} {ext:,.1f}</text>')
    for k in range(0, n, max(1, n // 7)):
        o.append(f'<text class="ax" x="{x(first + k):.1f}" y="{H - 6}" text-anchor="middle">{(d.index[k] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def zoom(S: pd.DataFrame, ex: dict) -> str:
    """The small frame around the big candle of the extreme; the big candle's span shaded, the small candle of the extreme and the one
    before it joined in price, RSI and CVD, the previous candle's level drawn across."""
    j, side = ex["j"], ex["side"]
    s0 = S.index.searchsorted(ex["start"])
    s1 = S.index.searchsorted(ex["start"] + ex["step"]) - 1
    first, last = max(1, min(s0, j - 1) - 10), min(len(S) - 1, max(s1, j) + 10)
    d = S.iloc[first: last + 1]
    n = len(d)
    x = lambda k: PAD_L + (k - first + 0.5) / n * (W - PAD_L - PAD_R)          # noqa: E731
    PH, IH, GAP = 300, 140, 30
    lo, hi = d["low"].min(), d["high"].max()
    pad = (hi - lo) * 0.08
    lo, hi = lo - pad, hi + pad
    yp = lambda v: 20 + (hi - v) / (hi - lo) * PH          # noqa: E731
    scales, top = {}, 20 + PH + GAP
    for p in ("rsi", "cvd"):
        v = d[p].to_numpy()
        a, b = np.nanmin(v), np.nanmax(v)
        padv = (b - a) * 0.12 or 1
        scales[p] = (top, lambda val, t=top, a=a - padv, b=b + padv: t + (b - val) / (b - a) * IH)
        top += IH + GAP
    H = top + 6
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">',
         f'<rect class="turnspan" x="{x(s0) - 0.5 * (W - PAD_L - PAD_R) / n:.1f}" y="20" width="{(s1 - s0 + 1) * (W - PAD_L - PAD_R) / n:.1f}" height="{H - 46}"/>',
         f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{PH}" class="frame" style="fill:none"/>'
         f'<text class="lbl" x="{PAD_L + 6}" y="34">{ex["small"]} · mavi alan = {ex["big"]} {"tepe" if side == SHORT else "dip"} mumu</text>']
    for p in ("rsi", "cvd"):
        t = scales[p][0]
        o.append(f'<rect x="{PAD_L}" y="{t}" width="{W - PAD_L - PAD_R}" height="{IH}" class="frame" style="fill:none"/>'
                 f'<text class="lbl" x="{PAD_L + 6}" y="{t + 14}">{"RSI 14" if p == "rsi" else "CVD (USD, perp agresör alış − satış)"} · {ex["small"]}</text>')
    candles_svg(o, d, x, yp, max(2.0, 0.6 * (W - PAD_L - PAD_R) / n), first)
    for p in ("rsi", "cvd"):
        yf = scales[p][1]
        o.append(f'<polyline class="{"lrsi" if p == "rsi" else "lcvd"}" points="{" ".join(f"{x(first + k):.1f},{yf(v):.1f}" for k, v in enumerate(d[p].to_numpy()))}"/>')
        for k, v in enumerate(d[p].to_numpy()):
            o.append(f'<circle class="{"drsi" if p == "rsi" else "dcvd"}" cx="{x(first + k):.1f}" cy="{yf(v):.1f}" r="2"/>')
    back = ex.get("back", 1)          # 1: against the previous candle; 2: against the candle two back
    prev, cur = S.iloc[j - back], S.iloc[j]
    key = "high" if side == SHORT else "low"
    rd = cur["rsi"] < prev["rsi"] if side == SHORT else cur["rsi"] > prev["rsi"]
    cd = cur["cvd"] < prev["cvd"] if side == SHORT else cur["cvd"] > prev["cvd"]
    if "hits" in ex:          # the caller's verdict (rule 2 needs more than the two values)
        rd, cd = ex["hits"]["rsi"], ex["hits"]["cvd"]
    beyond = cur[key] > prev[key] if side == SHORT else cur[key] < prev[key]
    which = "önceki mum" if back == 1 else "iki önceki mum"
    rows = [(yp, prev[key], cur[key], f"{('HH' if beyond else 'tepe geçilmedi') if side == SHORT else ('LL' if beyond else 'dip geçilmedi')}: "
             f"{prev[key]:,.1f} → {cur[key]:,.1f}", f"{prev[key]:,.1f}", True),
            (scales["rsi"][1], prev["rsi"], cur["rsi"], f"RSI {prev['rsi']:.2f} → {cur['rsi']:.2f}: " + ("uyumsuz" if rd else "uyumsuzluk yok"), f"{prev['rsi']:.2f}", rd),
            (scales["cvd"][1], prev["cvd"], cur["cvd"], f"CVD {'düştü' if cur['cvd'] < prev['cvd'] else 'yükseldi'} ({(cur['cvd'] - prev['cvd']) / 1e6:+.2f} M$): "
             + ("uyumsuz" if cd else "uyumsuzluk yok"), f"{prev['cvd'] / 1e6:,.1f} M$", cd)]
    for yf, v0, v1, text, level, hit in rows:
        o.append(f'<line class="level" x1="{x(j - back):.1f}" x2="{x(min(last, j + 5)):.1f}" y1="{yf(v0):.1f}" y2="{yf(v0):.1f}"/>'
                 f'<text class="ax" x="{x(min(last, j + 5)) + 4:.1f}" y="{yf(v0) + 4:.1f}">{which} {level}</text>'
                 f'<line class="mark" x1="{x(j - back):.1f}" y1="{yf(v0):.1f}" x2="{x(j):.1f}" y2="{yf(v1):.1f}"/>'
                 f'<circle class="dot" cx="{x(j - back):.1f}" cy="{yf(v0):.1f}" r="4.5"/><circle class="{"hit" if hit else "miss"}" cx="{x(j):.1f}" cy="{yf(v1):.1f}" r="5.5"/>'
                 f'<text class="note" x="{x(j) - 10:.1f}" y="{yf(v1) + (-12 if v1 > v0 else 20):.1f}" text-anchor="end">{html.escape(text)}</text>')
    for k in range(0, n, max(1, n // 9)):
        o.append(f'<text class="ax" x="{x(first + k):.1f}" y="{H}" text-anchor="middle">{(d.index[k] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def section(B: pd.DataFrame, S: pd.DataFrame, ex: dict, n: int, name: str) -> str:
    kind, has = name.split("|")
    side = ex["side"]
    word = "N.U" if side == SHORT else "P.U"
    i, j = ex["i"], ex["j"]
    ext = B["high"].iloc[i] if side == SHORT else B["low"].iloc[i]
    prev, cur = S.iloc[j - 1], S.iloc[j]
    fib = ex["fib"]
    tr = lambda v: f"{v:,.1f}".replace(",", " ").replace(".", ",").replace(" ", ".")          # noqa: E731
    if fib:
        ratio, edge = f"{fib['ratio']:.3f}".replace(".", ","), f"{fib['low_edge']:g}".replace(".", ",")
        fib_text = (f"Fib (önceki {ex['big']} bacağı, {'tepe' if side == SHORT else 'dip'} 1 = {tr(fib['one'])} → 0 = {tr(fib['zero'])}): bu {kind} "
                    f"bacağın {ratio} seviyesinde → {'BÖLGEDE' if fib['in'] else 'bölge dışında'} ({edge} – 0,886)")
    else:
        fib_text = "Fib: önceki bacak yok"
    title = f"{n} · {ex['big']} {kind}, {ex['small']}'de {word} {'VAR' if has == 'var' else 'YOK'}"
    lead = (f"{ex['big']} {kind}: {(ex['start'] + TR):%d.%m.%Y %H:%M} mumu, {ext:,.1f}. Bu fiyatın oluştuğu {ex['small']} mumu "
            f"{(S.index[j] + TR):%d.%m %H:%M}; bir önceki {ex['small']} mumuyla ({(S.index[j - 1] + TR):%H:%M}) kıyaslandı.")
    verdict = (f"Sonuç: RSI {'uyumsuz' if has == 'var' else 'uyumsuz değil'}, CVD {'uyumsuz' if has == 'var' else 'uyumsuz değil'}. {fib_text}.")
    facts = (f"Önceki {ex['small']} mumu: {'tepe' if side == SHORT else 'dip'} {prev['high' if side == SHORT else 'low']:,.1f}, RSI {prev['rsi']:.2f}, delta {prev['delta'] / 1e6:+.2f} M$ · "
             f"Tepe/dip {ex['small']} mumu: {cur['high' if side == SHORT else 'low']:,.1f}, RSI {cur['rsi']:.2f}, delta {cur['delta'] / 1e6:+.2f} M$")
    return (f"<section><h2>{html.escape(title)}</h2><p>{html.escape(lead)}</p><p class='{'yes' if has == 'var' else 'no'}'>{html.escape(verdict)}</p>"
            f"<p class='facts'>{html.escape(facts)}</p>{overview(B, ex)}{zoom(S, ex)}</section>")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parts, n = [], 0
    for big, small in PAIRS:
        found, B, S = find(big, small)
        for name in ("tepe|var", "tepe|yok", "dip|var", "dip|yok"):
            n += 1
            if name in found:
                parts.append(section(B, S, found[name], n, name))
            else:
                parts.append(f"<section><h2>{n} · {big} {name}: bulunamadı</h2></section>")
    target = Path.home() / "Downloads" / "tepe-dip-uyumsuzluk-ornekleri.html"
    page = (f"<!doctype html><meta charset='utf-8'><title>Tepe-dip uyumsuzluk örnekleri</title><style>{CSS}{EXTRA_CSS}</style>"
            "<h1>Backtest 1 örnekleri: tepe ve diplerde küçük dilimde uyumsuzluk var mı?</h1>"
            "<p>1h tepe/dipleri 5m'de, 4h tepe/dipleri 15m'de incelendi. Tepe/dip: o dilimin yüzde zigzag'ı (1h %3, 4h %5; tepe ancak sonraki bir mumla onaylanır). "
            "Üstte: büyük dilim, tepe/dip mumu kutulu, önceki bacağın fib'i ve bölgesi taralı. Altta: küçük dilim; mavi alan büyük mumun süresi; "
            "tepenin (dibin) tam oluştuğu küçük mum ile bir önceki küçük mum fiyatta, RSI'de ve CVD'de çizgiyle bağlı; kırmızı nokta = uyumsuz, gri = uyumsuz değil. "
            "Saatler Türkiye saati, veri BYBIT:BTCUSD.P (bizim indirdiğimiz, Bybit'in mumlarıyla %100 aynı).</p>" + "".join(parts))
    target.write_text(page, encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
