r"""SFP that worked with NO divergence on its own frame, then looked for on the lower frames 15m and 5m (Aykut, 28 Nov 2026).

After price is back inside, the N.U / P.U is first looked for on the frame itself (rule 1: against the previous candle; rule 2:
against the candle two back, confirmed inside). When the frame has none, the SFP's extreme is looked at on 15m and 5m: the small
candle of the extreme against the small candle before it (rule 1), on 15m also against the one two back with 5m confirmation (rule 2).
4 examples: 1h N.U, 1h P.U, 4h N.U, 4h P.U, each with the frame chart and the 15m and 5m close-ups.

  .\venv\Scripts\python.exe -m signals.divergence.sfp_ltf     -> Downloads\sfp-ltf-onay-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import pandas as pd

from signals.divergence.examples import CSS, TR
from signals.divergence.measure import SHORT, LONG
from signals.divergence.sfp_examples import AFTER, chart, outcome, rule1
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turn_examples import EXTRA_CSS, zoom
from signals.divergence.turns import load
from signals.divergence.two_back import confirm, turned, two_back

LOWER_OF_FRAME = {"1h": "15m", "4h": "1h"}          # the frame's own rule-2 confirmation


def frame_has(S, L, t, side) -> bool:
    for ind in ("rsi", "cvd"):
        if rule1(S, t, side, ind):
            return True
        if two_back(S, t, side, ind) and turned(S, t, side, ind):
            cf = confirm(S, L, t, side, ind)
            if cf and cf["ok"]:
                return True
    return False


def ltf_check(F: pd.DataFrame, t: int, side: int, five, m15, m5) -> dict:
    """The SFP extreme on 15m and 5m: rule 1 on both, rule 2 (+5m confirmation) on 15m."""
    step = F.index[1] - F.index[0]
    win = five.loc[F.index[t]: F.index[t] + step - pd.Timedelta("1ns")]
    moment = win["high"].idxmax() if side == SHORT else win["low"].idxmin()
    out = {"moment": moment}
    for name, D in (("15m", m15), ("5m", m5)):
        j = D.index.searchsorted(moment, side="right") - 1
        res = {"j": j}
        for ind in ("rsi", "cvd"):
            res[f"{ind}1"] = rule1(D, j, side, ind)
            res[f"{ind}2"] = False
            if name == "15m" and two_back(D, j, side, ind) and turned(D, j, side, ind):
                cf = confirm(D, m5, j, side, ind)
                res[f"{ind}2"] = bool(cf and cf["ok"])
        res["any"] = any(res[k] for k in ("rsi1", "cvd1", "rsi2", "cvd2"))
        out[name] = res
    return out


def scan(frame: str, five, m15, m5) -> dict[str, dict]:
    F, L = load("BTC", frame), load("BTC", LOWER_OF_FRAME[frame])
    hi, lo, cl = F["high"].to_numpy(), F["low"].to_numpy(), F["close"].to_numpy()
    pts = zigzag(hi, lo, TURN[frame])
    best: dict[str, dict] = {}
    for p in range(len(pts) - 3, -1, -1):
        a, kind = pts[p]
        b, end = pts[p + 1][0], pts[p + 2][0]
        side = SHORT if kind == 1 else LONG
        level = hi[a] if side == SHORT else lo[a]
        k = next((i for i in range(b + 1, min(end, len(F) - 2) + 1) if (cl[i] > level if side == SHORT else cl[i] < level)), None)
        if k is None or k + 1 + AFTER >= len(F) or not (cl[k + 1] < level if side == SHORT else cl[k + 1] > level):
            continue
        t = (k if hi[k] >= hi[k + 1] else k + 1) if side == SHORT else (k if lo[k] <= lo[k + 1] else k + 1)
        res = outcome(hi, lo, cl, k, t, side, TURN[frame] / 100)
        moved = res["moved"]
        if not res["worked"] or frame_has(F, L, t, side):
            continue
        lt = ltf_check(F, t, side, five, m15, m5)
        both = lt["15m"]["any"] and lt["5m"]["any"]
        tag = "NU" if side == SHORT else "PU"
        rank = 2 if both else 1 if (lt["15m"]["any"] or lt["5m"]["any"]) else 0
        if rank and rank > best.get(tag, {}).get("rank", 0):
            best[tag] = {"a": a, "b": b, "k": k, "t": t, "side": side, "level": level, "moved": moved, "lt": lt, "rank": rank,
                         "divs": {ind: {"ok": False, "cf": None} for ind in ("rsi", "cvd")}}
        if all(best.get(x, {}).get("rank") == 2 for x in ("NU", "PU")):
            break
    return best, F


def verdict(name: str, r: dict, D: pd.DataFrame, side: int) -> str:
    j = r["j"]
    fmt = {"rsi": lambda q: f"{q:.2f}", "cvd": lambda q: f"{q / 1e6:,.1f} M$"}
    bits = []
    for ind, label in (("rsi", "RSI"), ("cvd", "CVD")):
        txt = f"{label} {fmt[ind](D[ind].iloc[j - 1])} → {fmt[ind](D[ind].iloc[j])}: {'uyumsuz' if r[f'{ind}1'] else 'değil'}"
        if name == "15m" and r[f"{ind}2"]:
            txt += f" · iki önceki mum ({fmt[ind](D[ind].iloc[j - 2])}) ile uyumsuz, 5m onaylı"
        bits.append(txt)
    word = "tepe" if side == SHORT else "dip"
    return (f"{name} {word} mumu {(D.index[j] + TR):%d.%m %H:%M} ({D['high' if side == SHORT else 'low'].iloc[j]:,.1f}; önceki mum "
            f"{D['high' if side == SHORT else 'low'].iloc[j - 1]:,.1f}): " + " · ".join(bits) + (" → VAR" if r["any"] else " → yok"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    five, m15, m5 = load("BTC", "5m"), load("BTC", "15m"), load("BTC", "5m")
    parts, n = [], 0
    for frame in ("1h", "4h"):
        best, F = scan(frame, five, m15, m5)
        for tag in ("NU", "PU"):
            n += 1
            ex = best.get(tag)
            if not ex:
                parts.append(f"<section><h2>{n} · {frame} {tag}: bulunamadı</h2></section>")
                continue
            side, t, k = ex["side"], ex["t"], ex["k"]
            up = side == SHORT
            T = lambda i: f"{(F.index[i] + TR):%d.%m.%Y %H:%M}"          # noqa: E731
            lead = (f"{'Önceki tepe' if up else 'Önceki dip'} (fib 1) {ex['level']:,.1f} ({T(ex['a'])}). {T(k)} mumu {'üstünde' if up else 'altında'} kapattı "
                    f"({F['close'].iloc[k]:,.1f}), {T(k + 1)} içeride kapattı ({F['close'].iloc[k + 1]:,.1f}) → SFP. SFP'nin {'tepesi' if up else 'dibi'} {T(t)} mumunda "
                    f"{(F['high'] if up else F['low']).iloc[t]:,.1f}. {frame}'de uyumsuzluk YOK (ne önceki ne iki önceki mumla). Sonraki {AFTER} mumda fiyat "
                    f"%{100 * ex['moved']:.1f} {'düştü' if up else 'yükseldi'}.")
            lt = ex["lt"]
            v15, v5 = verdict("15m", lt["15m"], m15, side), verdict("5m", lt["5m"], m5, side)
            z = []
            for name, D in (("15m", m15), ("5m", m5)):
                zex = {"j": lt[name]["j"], "side": side, "start": F.index[t], "step": F.index[1] - F.index[0], "big": frame, "small": name}
                z.append(f"<h3>{name}</h3>" + zoom(D, zex))
            title = f"{n} · {frame} {'N.U' if up else 'P.U'} · SFP çalıştı, {frame}'de uyumsuzluk yok → 15m ve 5m'de"
            parts.append(f"<section><h2>{html.escape(title)}</h2><p>{html.escape(lead)}</p><p class='yes'>{html.escape(v15)}</p>"
                         f"<p class='yes'>{html.escape(v5)}</p><h3>{frame} (SFP; gri çizgi = bu dilimde uyumsuzluk yok)</h3>{chart(F, frame, ex)}{''.join(z)}</section>")
    target = Path.home() / "Downloads" / "sfp-ltf-onay-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>SFP ve alt dilim onayı</title><style>{CSS}{EXTRA_CSS}h3{{font-size:14px;margin:14px 0 2px}}</style>"
                      "<h1>SFP çalıştı, kendi diliminde N.U/P.U yok → 15m ve 5m'de</h1>"
                      "<p>Önce SFP'nin kendi diliminde uyumsuzluk aranır. Yoksa SFP'nin tepesi (dibi) 15m ve 5m'de aranır: o anı içeren küçük mum ile bir önceki "
                      "küçük mum (15m'de ayrıca iki önceki mum + 5m onayı). Küçük dilim grafiklerinde mavi alan = SFP mumunun süresi; kırmızı nokta = uyumsuz, gri = değil. "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
