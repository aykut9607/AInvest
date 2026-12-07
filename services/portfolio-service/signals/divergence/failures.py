r"""Failures before backtest 1 (Aykut, 28 Nov 2026):
  1. LTF (15m, 5m): a divergence in the re-short / re-long zone of the 1h leg (0.5 ... 0.886), and price went the other way:
     it closed beyond the divergent candle's extreme (the stop) and then went past the leg's start (fib 1) too.
  2. HTF (4h, 6h, 8h, 12h, 1d): an SFP that re-entered WITH a N.U / P.U on its own frame, and still failed: a candle closed beyond
     the SFP's extreme within 20 candles.

  .\venv\Scripts\python.exe -m signals.divergence.failures     -> Downloads\basarisiz-ornekler.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.cascade import FRAMES, events, section as sfp_section
from signals.divergence.examples import CSS, TR, chart
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turn_examples import EXTRA_CSS
from signals.divergence.turns import load

WINDOW = 60          # LTF candles after the divergence in which the stop and the run past fib 1 are looked for


def ltf_failures(tf_name: str) -> dict[str, dict]:
    h1, tf = load("BTC", "1h"), load("BTC", tf_name)
    hi, lo = h1["high"].to_numpy(), h1["low"].to_numpy()
    pts = zigzag(hi, lo, TURN["1h"])
    th, tl, tc = tf["high"].to_numpy(), tf["low"].to_numpy(), tf["close"].to_numpy()
    flags = {(s, k): divergences(tf, s, k) for s in (SHORT, LONG) for k in ("RSI", "CVD")}
    found: dict[str, dict] = {}
    for p in range(len(pts) - 3, -1, -1):
        (a, kind), (b, _), (c, _) = pts[p], pts[p + 1], pts[p + 2]
        side = SHORT if kind == 1 else LONG
        tag = "NU" if side == SHORT else "PU"
        if tag in found:
            continue
        one, zero = (hi[a], lo[b]) if side == SHORT else (lo[a], hi[b])
        z_lo, z_hi = sorted((zero + (one - zero) * 0.5, zero + (one - zero) * 0.886))
        j0 = tf.index.searchsorted(h1.index[b] + (h1.index[1] - h1.index[0]))
        j1 = tf.index.searchsorted(h1.index[c] + (h1.index[1] - h1.index[0]))
        for j in range(j0, min(j1, len(tf) - WINDOW - 1)):
            ext = th[j] if side == SHORT else tl[j]
            if not (z_lo <= ext <= z_hi):
                continue
            rsi, cvd = bool(flags[(side, "RSI")][j]), bool(flags[(side, "CVD")][j])
            if not (rsi or cvd):
                continue
            nxt = range(j + 1, j + 1 + WINDOW)
            stop = next((i for i in nxt if (tc[i] > ext if side == SHORT else tc[i] < ext)), None)
            past = next((i for i in nxt if (th[i] > one if side == SHORT else tl[i] < one)), None)
            if stop is not None and past is not None and stop <= past:
                kind_txt = "RSI+CVD" if rsi and cvd else "RSI" if rsi else "CVD"
                found[tag] = {"j": j, "side": side, "one": one, "zero": zero, "t_one": h1.index[a], "t_zero": h1.index[b],
                              "ratio": (ext - zero) / (one - zero), "kind": kind_txt, "stop": stop, "past": past, "after": past - j + 10}
                break
        if len(found) == 2:
            break
    return found, tf


def ltf_section(tf: pd.DataFrame, name: str, ex: dict, n: int) -> str:
    side, j = ex["side"], ex["j"]
    up = side == SHORT
    T = lambda i: f"{(tf.index[i] + TR):%d.%m.%Y %H:%M}"          # noqa: E731
    word = "tepe" if up else "dip"
    ext = tf["high" if up else "low"].iloc[j]
    title = f"{n} · {name} {ex['kind']} {'N.U' if up else 'P.U'} fib bölgesinde · BAŞARISIZ: fiyat ters gitti"
    explain = (f"Uyumsuz mum {T(j)}: {word} {ext:,.1f}, 1h bacağının {ex['ratio']:.3f}'ünde (bölge 0,5 – 0,886). "
               f"Giriş = kapanış {tf['close'].iloc[j]:,.1f}. Sonra {T(ex['stop'])} mumu uyumsuz {'tepenin üstünde' if up else 'dibin altında'} kapattı "
               f"({tf['close'].iloc[ex['stop']]:,.1f}) → stop; {T(ex['past'])} fiyat bacağın başını (fib 1 = {ex['one']:,.1f}) da geçti → "
               f"{'yükseliş' if up else 'düşüş'} devam etti.")
    return chart(tf, name, ex, ex["kind"], title, explain)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parts, n = [], 0
    for name in ("15m",):          # Aykut: 4 examples are enough (2 LTF + 2 HTF)
        found, tf = ltf_failures(name)
        for tag in ("NU", "PU"):
            n += 1
            parts.append(ltf_section(tf, name, found[tag], n) if tag in found else f"<section><h2>{n} · {name} {tag}: bulunamadı</h2></section>")
            if tag in found:
                print(n, name, tag, (tf.index[found[tag]["j"]] + TR).strftime("%d.%m.%Y %H:%M"), found[tag]["kind"])
    frames = {f: load("BTC", f) for f in FRAMES}
    pool = [e for f in ("4h", "6h", "8h", "12h", "1d") for e in events(f, frames)]
    for side in (SHORT, LONG):
        got = [e for e in pool if e["failed"] and e["rows"][0]["any"] and e["side"] == side][:1]
        for e in got:
            n += 1
            parts.append(sfp_section(frames, e["frame"], e, n))
            print(n, e["frame"], "tepe" if side == SHORT else "dip", (e["moment"] + TR).strftime("%d.%m.%Y %H:%M"),
                  "| uyumsuz:", ",".join(r["frame"] for r in e["rows"] if r["any"]))
    css = ".casc{border-collapse:collapse;margin:8px 0 12px;font-size:13px}.casc td,.casc th{border:1px solid #ddd;padding:4px 10px;text-align:center}" \
          ".casc tr.on td{background:#fdecea;font-weight:600}h3{font-size:14px;margin:16px 0 2px}"
    target = Path.home() / "Downloads" / "basarisiz-ornekler.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>Başarısız örnekler</title><style>{CSS}{EXTRA_CSS}{css}</style>"
                      "<h1>Uyumsuzluk vardı ama fiyat devam etti</h1>"
                      "<p>1–2: LTF (15m), 1h bacağının 0,5 – 0,886 bölgesinde N.U / P.U; fiyat uyumsuz mumun tepesi (dibi) dışında kapattı (stop) ve bacağın başını "
                      "(fib 1) da geçti. Üstteki grafikte bacak ve sonrası, alttaki yakın planda uyumsuzluk. "
                      "3–4: HTF (4h ve üstü) SFP; içeri girdi ve kendi diliminde N.U / P.U vardı, ama fiyat dönmeden önce SFP'nin tepesi (dibi) dışında kapattı. "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
