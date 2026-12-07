r"""SFP at the ends of the leg (fib 1 = the previous top / bottom) and the divergence there (Aykut, 28 Nov 2026).

Re-short side: the previous top T of the frame (fib 1). Price comes back and a candle CLOSES above T (once):
  - the next candle closes back below T  -> SFP done: look for the N.U on the top candle of the SFP
  - the next candle closes above T too    -> SFP cancelled (two closes outside): no N.U, the trend may have turned
Re-long side the mirror at the previous bottom. A wick beyond T that closes inside is an SFP too (no close outside); these examples
show the one-close-outside case. Divergence on the top candle of the SFP (the higher of the two candles):
  rule 1 (1h, 1d): against the previous candle;  rule 2 (4h): against the candle two back, confirmed inside it on 1h.

  .\venv\Scripts\python.exe -m signals.divergence.sfp_examples     -> Downloads\sfp-uyumsuzluk-ornekleri.html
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
from signals.divergence.turn_examples import EXTRA_CSS
from signals.divergence.turns import load
from signals.divergence.two_back import confirm, panel_chart, turned, two_back

FRAMES = (("1h", 1, None), ("4h", 2, "1h"), ("1d", 1, None))
AFTER = 20          # candles shown / measured after the SFP


def outcome(hi, lo, cl, k: int, t: int, side: int, need: float) -> dict:
    """One verdict for every page and the backtest: within AFTER candles after the re-entry, which comes first, the move of `need`
    (the frame's threshold) the other way from the SFP's extreme (worked), or a close beyond that extreme (failed)? A candle that
    does both counts as failed (the cautious order)."""
    ext = hi[t] if side == SHORT else lo[t]
    span = range(k + 2, min(k + 2 + AFTER, len(cl)))
    broke = next((i for i in span if (cl[i] > ext if side == SHORT else cl[i] < ext)), None)
    reach = next((i for i in span if ((1 - lo[i] / ext) if side == SHORT else (hi[i] / ext - 1)) >= need), None)
    if broke is not None and reach is not None and reach < broke:
        broke = None
    after = lo[t + 1: t + 1 + AFTER].min() if side == SHORT else hi[t + 1: t + 1 + AFTER].max()
    moved = (1 - after / ext) if side == SHORT else (after / ext - 1)
    return {"worked": reach is not None and broke is None, "failed": broke is not None, "broke": broke, "moved": moved}


def rule1(S: pd.DataFrame, t: int, side: int, ind: str) -> bool:
    h, l, v = S["high"].to_numpy(), S["low"].to_numpy(), S[ind].to_numpy()
    return bool(h[t] > h[t - 1] and v[t] < v[t - 1]) if side == SHORT else bool(l[t] < l[t - 1] and v[t] > v[t - 1])


def scan(frame: str, rule: int, lower: str | None) -> tuple[dict, pd.DataFrame, pd.DataFrame | None]:
    S = load("BTC", frame)
    L = load("BTC", lower) if lower else None
    hi, lo, cl = S["high"].to_numpy(), S["low"].to_numpy(), S["close"].to_numpy()
    pts = zigzag(hi, lo, TURN[frame])
    k_turn = TURN[frame] / 100
    found: dict[str, dict] = {}
    for p in range(len(pts) - 3, -1, -1):
        a, kind = pts[p]
        b = pts[p + 1][0]
        side = SHORT if kind == 1 else LONG
        level = hi[a] if side == SHORT else lo[a]
        # first close beyond the level within the move right after the leg (from its other end b to the next turning point),
        # not weeks later after other swings: then the level is no longer "the previous top"
        end = pts[p + 2][0] if p + 2 < len(pts) else len(S) - 2
        k = next((i for i in range(b + 1, min(end, len(S) - 2) + 1) if (cl[i] > level if side == SHORT else cl[i] < level)), None)
        if k is None or k + 1 + AFTER >= len(S):
            continue
        back = cl[k + 1] < level if side == SHORT else cl[k + 1] > level
        tag = "NU" if side == SHORT else "PU"
        if back:
            t = (k if hi[k] >= hi[k + 1] else k + 1) if side == SHORT else (k if lo[k] <= lo[k + 1] else k + 1)
            res = outcome(hi, lo, cl, k, t, side, k_turn)
            moved, worked = res["moved"], res["worked"]
            divs = {}
            for ind in ("rsi", "cvd"):
                if rule == 1:
                    divs[ind] = {"ok": rule1(S, t, side, ind), "cf": None}
                else:
                    ok2 = two_back(S, t, side, ind) and turned(S, t, side, ind)
                    cf = confirm(S, L, t, side, ind) if ok2 else None
                    divs[ind] = {"ok": bool(ok2 and cf and cf["ok"]), "cf": cf}
            if worked and any(d["ok"] for d in divs.values()) and f"{tag}|ok" not in found:
                found[f"{tag}|ok"] = {"a": a, "b": b, "k": k, "t": t, "side": side, "level": level, "divs": divs, "moved": moved, "rule": rule}
            if rule == 2 and worked and f"{tag}|yedek" not in found:
                one = {ind: {"ok": rule1(S, t, side, ind), "cf": None} for ind in ("rsi", "cvd")}
                if any(d["ok"] for d in one.values()):          # rule 1 stand-in, shown only when rule 2 never occurs
                    found[f"{tag}|yedek"] = {"a": a, "b": b, "k": k, "t": t, "side": side, "level": level, "divs": one, "moved": moved, "rule": 1}
        else:
            after = hi[k + 1: k + 1 + AFTER].max() if side == SHORT else lo[k + 1: k + 1 + AFTER].min()
            moved = (after / level - 1) if side == SHORT else (1 - after / level)
            if moved >= k_turn and f"{tag}|iptal" not in found:
                found[f"{tag}|iptal"] = {"a": a, "b": b, "k": k, "t": None, "side": side, "level": level, "moved": moved}
        if all(k in found for k in ("NU|ok", "NU|iptal", "PU|ok", "PU|iptal")):
            break
    for tag in ("NU", "PU"):
        if f"{tag}|ok" not in found and f"{tag}|yedek" in found:
            found[f"{tag}|ok"] = found[f"{tag}|yedek"] | {"fallback": True}
    return found, S, L


def chart(S: pd.DataFrame, frame: str, ex: dict) -> str:
    """The leg, the level (fib 1), the close outside and the next candle; RSI and CVD below with the divergence when there is one."""
    a, b, k, t, side, level = ex["a"], ex["b"], ex["k"], ex["t"], ex["side"], ex["level"]
    first = max(1, a - 6)
    last = min(len(S) - 1, k + 1 + AFTER)
    if last - first > 160:
        first = last - 160
    d = S.iloc[first: last + 1]
    n = len(d)
    unit = (W - PAD_L - PAD_R) / n
    x = lambda i: PAD_L + (i - first + 0.5) * unit          # noqa: E731
    PH, IH, GAP = 330, 120, 28
    other = S["low"].iloc[b] if side == SHORT else S["high"].iloc[b]
    lo_p, hi_p = min(d["low"].min(), other), max(d["high"].max(), level)
    pad = (hi_p - lo_p) * 0.06
    lo_p, hi_p = lo_p - pad, hi_p + pad
    yp = lambda v: 20 + (hi_p - v) / (hi_p - lo_p) * PH          # noqa: E731
    scales, top = {}, 20 + PH + GAP
    for p in ("rsi", "cvd"):
        v = d[p].to_numpy()
        lo, hi = np.nanmin(v), np.nanmax(v)
        pv = (hi - lo) * 0.1 or 1
        scales[p] = (top, lambda val, t0=top, lo=lo - pv, hi=hi + pv: t0 + (hi - val) / (hi - lo) * IH)
        top += IH + GAP
    H = top + 4
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%">', f'<rect x="{PAD_L}" y="20" width="{W - PAD_L - PAD_R}" height="{PH}" class="frame" style="fill:none"/>',
         f'<text class="lbl" x="{PAD_L + 6}" y="34">{frame} · BYBIT:BTCUSD.P</text>']
    # fib of the leg: 1 = level (previous top / bottom), 0 = the other end; zone 0.5 (1h) / 0.34 (4h+) ... 0.886
    edge = 0.5 if frame in ("1h", "2h") else 0.34
    z0, z1 = other + (level - other) * edge, other + (level - other) * 0.886
    o.append(f'<rect class="{"zone" if side == SHORT else "zoneL"}" x="{PAD_L}" width="{W - PAD_L - PAD_R}" y="{min(yp(z0), yp(z1)):.1f}" height="{abs(yp(z0) - yp(z1)):.1f}"/>')
    for r, val in ((1.0, level), (0.886, z1), (edge, z0), (0.0, other)):
        o.append(f'<line class="{"level" if r == 1.0 else "fib"}" x1="{PAD_L}" x2="{W - PAD_R}" y1="{yp(val):.1f}" y2="{yp(val):.1f}"'
                 f'{" style=&quot;stroke:#d9534f;stroke-width:1.6;opacity:1&quot;" if r == 1.0 else ""}/>'.replace("&quot;", '"')
                 + f'<text class="ax" x="{W - PAD_R + 4}" y="{yp(val) + 4:.1f}">{r:g} · {val:,.1f}</text>')
    for p in ("rsi", "cvd"):
        t0 = scales[p][0]
        o.append(f'<rect x="{PAD_L}" y="{t0}" width="{W - PAD_L - PAD_R}" height="{IH}" class="frame" style="fill:none"/>'
                 f'<text class="lbl" x="{PAD_L + 6}" y="{t0 + 14}">{"RSI 14" if p == "rsi" else "CVD (USD)"} · {frame}</text>')
    o.append(f'<rect class="turnspan" x="{x(k) - unit / 2:.1f}" y="20" width="{2 * unit:.1f}" height="{H - 44}"/>')
    candles_svg(o, d, x, yp, max(1.5, 0.6 * unit), first)
    for p in ("rsi", "cvd"):
        yf = scales[p][1]
        o.append(f'<polyline class="{"lrsi" if p == "rsi" else "lcvd"}" points="{" ".join(f"{x(first + i):.1f},{yf(v):.1f}" for i, v in enumerate(d[p].to_numpy()))}"/>')
    up = side == SHORT
    name = "önceki tepe (fib 1)" if up else "önceki dip (fib 1)"
    o.append(f'<text class="note" x="{x(a):.1f}" y="{yp(level) + (-8 if up else 18):.1f}">{name} {level:,.1f}</text>')
    c1, c2 = S["close"].iloc[k], S["close"].iloc[k + 1]
    o.append(f'<text class="note" x="{x(k):.1f}" y="{yp(S["high"].iloc[k] if up else S["low"].iloc[k]) + (-22 if up else 32):.1f}" text-anchor="middle">1. kapanış dışarıda {c1:,.1f}</text>')
    second = ("2. kapanış içeride → SFP" if (c2 < level if up else c2 > level) else "2. kapanış da dışarıda → SFP İPTAL")
    o.append(f'<text class="note" x="{x(k + 1):.1f}" y="{yp(S["high"].iloc[k + 1] if up else S["low"].iloc[k + 1]) + (-8 if up else 18):.1f}" text-anchor="start">{second} {c2:,.1f}</text>')
    if t is not None:
        for p in ("rsi", "cvd"):
            dv = ex["divs"][p]
            ref = t - 1 if dv["cf"] is None else t - 2
            yf = scales[p][1]
            v0, v1 = S[p].iloc[ref], S[p].iloc[t]
            css = "hit" if dv["ok"] else "miss"
            o.append(f'<line class="mark" style="stroke:{"#d9534f" if dv["ok"] else "#999"};stroke-width:2.2" x1="{x(ref):.1f}" y1="{yf(v0):.1f}" x2="{x(t):.1f}" y2="{yf(v1):.1f}"/>'
                     f'<circle class="dot" cx="{x(ref):.1f}" cy="{yf(v0):.1f}" r="4"/><circle class="{css}" cx="{x(t):.1f}" cy="{yf(v1):.1f}" r="5"/>')
        key = "high" if up else "low"
        ref = t - (2 if any(dv["cf"] is not None for dv in ex["divs"].values()) else 1)
        o.append(f'<line class="mark" style="stroke:#d9534f;stroke-width:2.2" x1="{x(ref):.1f}" y1="{yp(S[key].iloc[ref]):.1f}" x2="{x(t):.1f}" y2="{yp(S[key].iloc[t]):.1f}"/>'
                 f'<circle class="dot" cx="{x(ref):.1f}" cy="{yp(S[key].iloc[ref]):.1f}" r="4"/><circle class="hit" cx="{x(t):.1f}" cy="{yp(S[key].iloc[t]):.1f}" r="5"/>')
    for i in range(0, n, max(1, n // 8)):
        o.append(f'<text class="ax" x="{x(first + i):.1f}" y="{H}" text-anchor="middle">{(d.index[i] + TR):%d.%m %H:%M}</text>')
    o.append("</svg>")
    return "".join(o)


def section(S: pd.DataFrame, L: pd.DataFrame | None, frame: str, rule: int, lower: str | None, ex: dict, name: str, n: int) -> str:
    tag, state = name.split("|")
    side, k, t, level = ex["side"], ex["k"], ex["t"], ex["level"]
    fallback = ex.get("fallback", False)
    if fallback:
        rule = 1
    up = side == SHORT
    T = lambda i, D=S: f"{(D.index[i] + TR):%d.%m.%Y %H:%M}"          # noqa: E731
    lead = (f"{'Önceki tepe' if up else 'Önceki dip'} (fib 1): {level:,.1f} ({T(ex['a'])}). Bacağın öbür ucu (fib 0): "
            f"{(S['low'] if up else S['high']).iloc[ex['b']]:,.1f} ({T(ex['b'])}). {T(k)} mumu {'üstünde' if up else 'altında'} kapattı ({S['close'].iloc[k]:,.1f}); "
            f"sonraki mum {T(k + 1)} {S['close'].iloc[k + 1]:,.1f}'de kapattı.")
    if state == "iptal":
        verdict = (f"İki kapanış da {'tepenin üstünde' if up else 'dibin altında'} → SFP İPTAL, {'N.U' if up else 'P.U'} aranmaz. "
                   f"Sonraki {AFTER} mumda fiyat {'yükselmeye' if up else 'düşmeye'} devam etti: seviyeden %{100 * ex['moved']:.1f} {'yukarı' if up else 'aşağı'}.")
    else:
        key = "high" if up else "low"
        parts = []
        for p, label in (("rsi", "RSI"), ("cvd", "CVD")):
            dv = ex["divs"][p]
            fmt = (lambda q: f"{q:.2f}") if p == "rsi" else (lambda q: f"{q / 1e6:,.1f} M$")
            ref = t - 1 if rule == 1 else t - 2
            text = f"{label} {fmt(S[p].iloc[ref])} ({'önceki' if rule == 1 else 'iki önceki'} mum) → {fmt(S[p].iloc[t])}: {'uyumsuz' if dv['ok'] else 'uyumsuz değil'}"
            if rule == 2 and dv["cf"]:
                cf = dv["cf"]
                text += (f"; {lower} onayı: {lower} {T(cf['m'], L)} {fmt(L[p].iloc[cf['m']])} ↔ {T(cf['r'], L)} {fmt(L[p].iloc[cf['r']])} "
                         f"{'onaylandı' if cf['ok'] else 'onay yok'}")
            elif rule == 2:
                text += f" (iki önceki muma göre uyumsuzluk şartı yok, {lower} onayına bakılmadı)"
            parts.append(text)
        ref = t - 1 if rule == 1 else t - 2
        verdict = (f"Geri {'girdi' if True else ''} → SFP. SFP'nin {'tepe' if up else 'dip'} mumu {T(t)}: {S[key].iloc[t]:,.1f} "
                   f"({'önceki' if rule == 1 else 'iki önceki'} mum {S[key].iloc[ref]:,.1f}). " + " · ".join(parts)
                   + f". Sonraki {AFTER} mumda fiyat %{100 * ex['moved']:.1f} {'düştü' if up else 'yükseldi'}.")
    title = (f"{n} · {frame} {'N.U (reshort, önceki tepe)' if up else 'P.U (relong, önceki dip)'} · SFP {'BAŞARILI' if state == 'ok' else 'İPTAL'} · "
             f"{'1. kural: önceki mum' if rule == 1 else '2. kural: iki önceki mum + ' + str(lower) + ' onayı'}"
             + (" (4h'de 3 yılda 2. kurala uyan başarılı SFP yok; SFP'yi göstermek için 1. kural örneği)" if fallback else ""))
    extra = ""
    if state == "ok" and rule == 2:
        for p in ("rsi", "cvd"):
            dv = ex["divs"][p]
            if dv["ok"] and dv["cf"]:
                cf = dv["cf"]
                l0 = L.index.searchsorted(S.index[t - 2])
                l1 = L.index.searchsorted(S.index[t] + (S.index[1] - S.index[0])) - 1
                extra += f"<h3>{lower} onayı ({p.upper()})</h3>" + panel_chart(
                    L, max(0, l0 - 4), min(len(L) - 1, l1 + 4), [(cf["r"], f"{p.upper()} {'tepesi' if up else 'dibi'}"), (cf["m"], "tepe" if up else "dip")],
                    cf["r"], cf["m"], side, p, [(L.index.searchsorted(S.index[t - 2]), L.index.searchsorted(S.index[t - 1]) - 1, f"{frame} {T(t - 2)[-5:]}"),
                                                (L.index.searchsorted(S.index[t]), l1, f"{frame} {T(t)[-5:]}")],
                    f"{lower} · {frame} {T(t)[-5:]} mumunun içi")
    return (f"<section><h2>{html.escape(title)}</h2><p>{html.escape(lead)}</p><p class='{'yes' if state == 'ok' else 'no'}'>{html.escape(verdict)}</p>"
            f"{chart(S, frame, ex)}{extra}</section>")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parts, n = [], 0
    for frame, rule, lower in FRAMES:
        found, S, L = scan(frame, rule, lower)
        for name in ("NU|ok", "NU|iptal", "PU|ok", "PU|iptal"):
            n += 1
            parts.append(section(S, L, frame, rule, lower, found[name], name, n) if name in found else f"<section><h2>{n} · {frame} {name}: bulunamadı</h2></section>")
    target = Path.home() / "Downloads" / "sfp-uyumsuzluk-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>SFP ve uyumsuzluk</title><style>{CSS}{EXTRA_CSS}h3{{font-size:14px;margin:14px 0 2px}}</style>"
                      "<h1>Fib uçlarında (önceki tepe/dip) SFP ve uyumsuzluk</h1>"
                      "<p>Kırmızı yatay çizgi: önceki tepe/dip (fib 1). Bir mum dışarıda kapatır; sonraki mum içeride kapatırsa SFP (uyumsuzluk aranır), "
                      "o da dışarıda kapatırsa SFP iptal (aranmaz, trend dönmüş olabilir). Mavi alan: dışarıdaki kapanış ve sonraki mum. "
                      "Taralı alan: bacağın 0,5 (4h+: 0,34) – 0,886 bölgesi. RSI ve CVD panellerinde kırmızı çizgi = uyumsuz, gri = değil. "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
