r"""Divergence against the candle two back, confirmed inside the candle on the lower frame (Aykut, 28 Nov 2026).

Example (BTC 4h top 23 Nov 2026, 15m, Turkey time): 16:45 the indicator peaks, 17:00 it drops, 17:15 price makes the higher high but
its RSI is above 17:00's and below 16:45's -> a N.U against the candle two back (not against the previous one). Confirmation:
inside the 17:15 candle on the lower frame (15m -> 5m; 30m -> 15m and 5m), the candle of the high against the indicator's peak
within the candle two back (and the one between): price higher, indicator lower.

  N.U on candle c:  high[c] > high[c-1] and high[c] > high[c-2],  ind[c] < ind[c-2]  and  ind[c] >= ind[c-1]  (not against the previous one)
  P.U the mirror on the lows.
  Lower frame: m = the small candle of c's extreme; r = the small candle of the indicator's peak (trough for P.U) within c-2 and c-1;
  confirmed if price at m is beyond price at r and ind[m] < ind[r] (> for P.U).

  .\venv\Scripts\python.exe -m signals.divergence.two_back     -> Downloads\iki-mum-onceki-uyumsuzluk.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.examples import CSS, PAD_L, PAD_R, TR, W, candles_svg
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turn_examples import EXTRA_CSS, fib_of, overview
from signals.divergence.turns import load

LOWER = {"15m": "5m", "30m": "15m", "45m": "15m", "1h": "15m"}


def two_back(S: pd.DataFrame, c: int, side: int, ind: str) -> bool:
    h, l, v = S["high"].to_numpy(), S["low"].to_numpy(), S[ind].to_numpy()
    if c < 2:
        return False
    if side == SHORT:
        return h[c] > h[c - 1] and h[c] > h[c - 2] and v[c] < v[c - 2] and v[c] >= v[c - 1]
    return l[c] < l[c - 1] and l[c] < l[c - 2] and v[c] > v[c - 2] and v[c] <= v[c - 1]


def turned(S: pd.DataFrame, c: int, side: int, ind: str) -> bool:
    """The indicator made its peak (trough) on the candle two back: rule 2 only applies then (Aykut: 'RSI-CVD 2 mum önce tepe yaptıysa')."""
    v = S[ind].to_numpy()
    return c >= 3 and (v[c - 2] >= v[c - 3] if side == SHORT else v[c - 2] <= v[c - 3])


def confirm(S: pd.DataFrame, L: pd.DataFrame, c: int, side: int, ind: str) -> dict | None:
    """Inside candle c on the lower frame L: m = the small candle of c's extreme, r = the indicator's peak (trough) in c-2 and c-1."""
    step = S.index[1] - S.index[0]
    inside = L.loc[S.index[c]: S.index[c] + step - pd.Timedelta("1ns")]
    before = L.loc[S.index[c - 2]: S.index[c] - pd.Timedelta("1ns")]
    if inside.empty or before.empty:
        return None
    m_t = inside["high"].idxmax() if side == SHORT else inside["low"].idxmin()
    r_t = before[ind].idxmax() if side == SHORT else before[ind].idxmin()
    m, r = L.index.get_loc(m_t), L.index.get_loc(r_t)
    key = "high" if side == SHORT else "low"
    price_ok = L[key].iloc[m] > L[key].iloc[r] if side == SHORT else L[key].iloc[m] < L[key].iloc[r]
    ind_ok = L[ind].iloc[m] < L[ind].iloc[r] if side == SHORT else L[ind].iloc[m] > L[ind].iloc[r]
    return {"m": m, "r": r, "ok": bool(price_ok and ind_ok), "price_ok": bool(price_ok), "ind_ok": bool(ind_ok)}


CLEAR = {"rsi": 1.0, "cvd": 0.5e6}          # examples only: a difference that can be seen on a chart (the rule has no minimum)


def clear(D: pd.DataFrame, a: int, b: int, ind: str) -> bool:
    return abs(D[ind].iloc[b] - D[ind].iloc[a]) >= CLEAR[ind]


def find(big: str = "4h", small: str = "15m") -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    five, B, S, L = load("BTC", "5m"), load("BTC", big), load("BTC", small), load("BTC", LOWER[small])
    hi, lo = B["high"].to_numpy(), B["low"].to_numpy()
    pts = zigzag(hi, lo, TURN[big])
    step = B.index[1] - B.index[0]
    found = {}
    for n in range(len(pts) - 1, 1, -1):
        i, kind = pts[n]
        side = SHORT if kind == 1 else LONG
        window = five.loc[B.index[i]: B.index[i] + step - pd.Timedelta("1ns")]
        if window.empty:
            continue
        moment = window["high"].idxmax() if kind == 1 else window["low"].idxmin()
        c = S.index.searchsorted(moment, side="right") - 1
        for ind in ("rsi", "cvd"):
            name = f"{ind}|{'NU' if side == SHORT else 'PU'}"
            if name in found or not two_back(S, c, side, ind) or not turned(S, c, side, ind):
                continue
            cf = confirm(S, L, c, side, ind)
            if cf and cf["ok"] and clear(S, c - 2, c, ind) and clear(L, cf["r"], cf["m"], ind):
                found[name] = {"big": big, "small": small, "lower": LOWER[small], "i": i, "c": c, "side": side, "ind": ind, "cf": cf,
                               "start": B.index[i], "step": step, "fib": fib_of(pts, n, hi, lo, big)}
        if len(found) == 4:
            break
    return found, B, S, L


def panel_chart(D: pd.DataFrame, first: int, last: int, points: list[tuple[int, str]], ref: int, cur: int, side: int, ind: str,
                spans: list[tuple[int, int, str]], title: str) -> str:
    """Price + one indicator; `ref` -> `cur` joined (the divergence), `points` labelled, `spans` shaded (start, end, label)."""
    d = D.iloc[first: last + 1]
    n = len(d)
    x = lambda k: PAD_L + (k - first + 0.5) / n * (W - PAD_L - PAD_R)          # noqa: E731
    PH, IH, GAP = 300, 160, 30
    lo, hi = d["low"].min(), d["high"].max()
    pad = (hi - lo) * 0.1
    lo, hi = lo - pad, hi + pad
    yp = lambda v: 20 + (hi - v) / (hi - lo) * PH          # noqa: E731
    v = d[ind].to_numpy()
    a, b = np.nanmin(v), np.nanmax(v)
    pv = (b - a) * 0.15 or 1
    top = 20 + PH + GAP
    yi = lambda val: top + (b + pv - val) / (b - a + 2 * pv) * IH          # noqa: E731
    H = top + IH + 26
    unit = (W - PAD_L - PAD_R) / n
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">']
    for s0, s1, label in spans:
        o.append(f'<rect class="turnspan" x="{x(s0) - unit / 2:.1f}" y="20" width="{(s1 - s0 + 1) * unit:.1f}" height="{H - 46}"/>'
                 f'<text class="ax" x="{x(s0) - unit / 2 + 3:.1f}" y="{H - 30}">{html.escape(label)}</text>')
    o.append(f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{PH}" class="frame" style="fill:none"/>'
             f'<text class="lbl" x="{PAD_L + 6}" y="34">{html.escape(title)}</text>'
             f'<rect x="{PAD_L}" y="{top}" width="{W - PAD_L - PAD_R}" height="{IH}" class="frame" style="fill:none"/>'
             f'<text class="lbl" x="{PAD_L + 6}" y="{top + 14}">{"RSI 14" if ind == "rsi" else "CVD (USD, perp agresör alış − satış)"}</text>')
    candles_svg(o, d, x, yp, max(2.0, 0.6 * unit), first)
    o.append(f'<polyline class="{"lrsi" if ind == "rsi" else "lcvd"}" points="{" ".join(f"{x(first + k):.1f},{yi(val):.1f}" for k, val in enumerate(v))}"/>')
    for k, val in enumerate(v):
        o.append(f'<circle class="{"drsi" if ind == "rsi" else "dcvd"}" cx="{x(first + k):.1f}" cy="{yi(val):.1f}" r="2"/>')
    key = "high" if side == SHORT else "low"
    fmt = (lambda q: f"{q:.2f}") if ind == "rsi" else (lambda q: f"{q / 1e6:,.1f} M$")
    # the divergence: ref -> cur in price and in the indicator
    for yf, v0, v1 in ((yp, D[key].iloc[ref], D[key].iloc[cur]), (yi, D[ind].iloc[ref], D[ind].iloc[cur])):
        o.append(f'<line class="level" x1="{x(ref):.1f}" x2="{x(cur) + 12:.1f}" y1="{yf(v0):.1f}" y2="{yf(v0):.1f}"/>'
                 f'<line class="mark" style="stroke:#d9534f;stroke-width:2.5" x1="{x(ref):.1f}" y1="{yf(v0):.1f}" x2="{x(cur):.1f}" y2="{yf(v1):.1f}"/>'
                 f'<circle class="dot" cx="{x(ref):.1f}" cy="{yf(v0):.1f}" r="4.5"/><circle class="hit" cx="{x(cur):.1f}" cy="{yf(v1):.1f}" r="5.5"/>')
    for k, label in points:
        py = yp(D[key].iloc[k])
        iy = yi(D[ind].iloc[k])
        o.append(f'<text class="note" x="{x(k):.1f}" y="{py + (-10 if side == SHORT else 20):.1f}" text-anchor="middle">{html.escape(label)}</text>'
                 f'<text class="ax" x="{x(k):.1f}" y="{iy + (-9 if side == SHORT else 16):.1f}" text-anchor="middle" style="font-weight:600;fill:#1d2433">{fmt(D[ind].iloc[k])}</text>')
    for k in range(0, n, max(1, n // 9)):
        o.append(f'<text class="ax" x="{x(first + k):.1f}" y="{H}" text-anchor="middle">{(d.index[k] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def section(ex: dict, B: pd.DataFrame, S: pd.DataFrame, L: pd.DataFrame, n: int) -> str:
    side, ind, c, cf = ex["side"], ex["ind"], ex["c"], ex["cf"]
    key = "high" if side == SHORT else "low"
    word, nu = ("tepe", "N.U") if side == SHORT else ("dip", "P.U")
    acc = "tepeyi" if side == SHORT else "dibi"
    I = "RSI" if ind == "rsi" else "CVD"
    fmt = (lambda q: f"{q:.2f}") if ind == "rsi" else (lambda q: f"{q / 1e6:,.1f} M$")
    t = lambda k, D: f"{(D.index[k] + TR):%H:%M}"          # noqa: E731
    v2, v1, v0 = S[ind].iloc[c - 2], S[ind].iloc[c - 1], S[ind].iloc[c]
    p2, p1, p0 = S[key].iloc[c - 2], S[key].iloc[c - 1], S[key].iloc[c]
    m, r = cf["m"], cf["r"]
    rel = ("düşük" if side == SHORT else "yüksek")
    diff = lambda a, b: (f"{b - a:+.2f}" if ind == "rsi" else f"{(b - a) / 1e6:+.2f} M$")          # noqa: E731
    lead = (f"{ex['big']} {word}: {(ex['start'] + TR):%d.%m.%Y %H:%M} mumu. Bu {acc} yapan {ex['small']} mumu {t(c, S)}. "
            f"{ex['small']}: {t(c - 2, S)} {word} {p2:,.1f} {I} {fmt(v2)} · {t(c - 1, S)} {word} {p1:,.1f} {I} {fmt(v1)} · {t(c, S)} {word} {p0:,.1f} {I} {fmt(v0)}. "
            f"Fiyat iki mumu da {'aştı' if side == SHORT else 'kırdı'} ({'HH' if side == SHORT else 'LL'}); {I} bir önceki mumdan "
            f"{'yüksek' if side == SHORT else 'düşük'} (uyumsuzluk yok), ama İKİ MUM ÖNCEKİNDEN {rel} ({diff(v2, v0)}) → {nu}.")
    conf = (f"Onay {ex['lower']}'de ({ex['small']} {t(c, S)} mumunun içi): {acc} yapan {ex['lower']} mumu {t(m, L)} {L[key].iloc[m]:,.1f} {I} {fmt(L[ind].iloc[m])}; "
            f"{t(c - 2, S)}–{t(c, S)} arasındaki {I} {'tepesi' if side == SHORT else 'dibi'} {ex['lower']} {t(r, L)}: fiyat {L[key].iloc[r]:,.1f}, {I} {fmt(L[ind].iloc[r])}. "
            f"Fiyat {'daha yüksek' if side == SHORT else 'daha düşük'}, {I} {rel} ({diff(L[ind].iloc[r], L[ind].iloc[m])}) → {ex['lower']}'de de {nu}.")
    s_first, s_last = max(0, c - 14), min(len(S) - 1, c + 10)
    small_chart = panel_chart(S, s_first, s_last, [(c - 2, "2 mum önce"), (c - 1, "1 mum önce"), (c, word)], c - 2, c, side, ind,
                              [(c, c, f"{ex['small']} {t(c, S)}")], f"{ex['small']} · kırmızı çizgi: iki mum önceki → {word} mumu")
    l0 = L.index.searchsorted(S.index[c - 2])
    l1 = L.index.searchsorted(S.index[c] + (S.index[1] - S.index[0])) - 1
    lower_chart = panel_chart(L, max(0, l0 - 6), min(len(L) - 1, l1 + 6), [(r, f"{I} {'tepesi' if side == SHORT else 'dibi'}"), (m, word)], r, m, side, ind,
                              [(L.index.searchsorted(S.index[c - 2]), L.index.searchsorted(S.index[c - 1]) - 1, f"{ex['small']} {t(c - 2, S)}"),
                               (L.index.searchsorted(S.index[c]), l1, f"{ex['small']} {t(c, S)}")],
                              f"{ex['lower']} · {ex['small']} {t(c, S)} mumunun içi (mavi alanlar = ilgili {ex['small']} mumları)")
    title = f"{n} · {I} {nu} · {ex['big']} {word}, {ex['small']}'de iki mum önceki ile, {ex['lower']}'de onay"
    return (f"<section><h2>{html.escape(title)}</h2><p>{html.escape(lead)}</p><p class='yes'>{html.escape(conf)}</p>"
            f"{overview(B, ex | {'j': c})}<h3>{ex['small']}</h3>{small_chart}<h3>{ex['lower']} (onay)</h3>{lower_chart}</section>")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    found, B, S, L = find()
    parts = []
    for n, name in enumerate(("rsi|NU", "rsi|PU", "cvd|NU", "cvd|PU"), 1):
        parts.append(section(found[name], B, S, L, n) if name in found else f"<section><h2>{n} · {name}: bulunamadı</h2></section>")
    target = Path.home() / "Downloads" / "iki-mum-onceki-uyumsuzluk.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>İki mum önceki uyumsuzluk</title><style>{CSS}{EXTRA_CSS}h3{{font-size:14px;margin:14px 0 2px}}</style>"
                      "<h1>4h tepe/dipleri: 15m'de iki mum önceki ile uyumsuzluk, 5m'de onay</h1>"
                      "<p>Uyumsuzluk bir önceki mumla değil, ondan önceki mumla (gösterge orada dönmüş). Onay için uyumsuz 15m mumunun içine 5m'de girildi. "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P (bizim veri).</p>" + "".join(parts), encoding="utf-8")
    print(target, "|", sum(1 for k in ("rsi|NU", "rsi|PU", "cvd|NU", "cvd|PU") if k in found), "örnek")


if __name__ == "__main__":
    main()
