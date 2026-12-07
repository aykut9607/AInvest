r"""12 examples from the two backtests, before the other rules are added (Aykut, 28 Nov 2026).

  Backtest 1 (real 4h tops / bottoms, the cascade 4h -> 5m):  N.U on 4h itself · only on a lower frame · none;  the same for P.U at bottoms
  Backtest 2 (signals and what came after):  4h zone N.U worked / failed, 4h zone P.U worked / failed (worked = 3 % from the entry before
             a stop 2 % beyond the signal's top; failed = stopped before 1 %), 1h SFP with a divergence that worked / failed.

  .\venv\Scripts\python.exe -m signals.divergence.examples_bt     -> Downloads\backtest-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest1 import check, location, moment_of
from signals.divergence.backtest2 import EDGE_HTF, TOP, WINDOW, closes, rule2_flags, windows
from signals.divergence.cascade import CONFIRM, FRAMES, events, rule1, section as sfp_section
from signals.divergence.examples import CSS, TR, chart
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turn_examples import EXTRA_CSS, fib_of, overview, zoom
from signals.divergence.turns import load

CASC_CSS = (".casc{border-collapse:collapse;margin:8px 0 12px;font-size:13px}.casc td,.casc th{border:1px solid #ddd;padding:4px 10px;text-align:center}"
            ".casc tr.on td{background:#fdecea;font-weight:600}h3{font-size:14px;margin:16px 0 2px}")
ROOM, GOOD, BAD = 2.0, 3.0, 1.0          # 4h: stop 2 % beyond the top; worked = 3 % before it; failed = stopped before 1 %


# ---------- backtest 1 ----------
def bt1_section(frames: dict, top: str, ev: dict, n: int, label: str) -> str:
    F = frames[top]
    side, i = ev["side"], ev["i"]
    up = side == SHORT
    rows = ev["div"]
    table = ("<table class='casc'><tr><th>Dilim</th><th>Tepenin tam anını içeren mum</th><th>RSI</th><th>CVD</th><th>Sonuç</th></tr>")
    for f, v in rows.items():
        D = frames[f]
        c = D.index.searchsorted(ev["moment"], side="right") - 1
        on = v["rsi"] or v["cvd"]
        table += (f"<tr class='{'on' if on else ''}'><td>{f}</td><td>{(D.index[c] + TR):%d.%m %H:%M}</td><td>{'✔' if v['rsi'] else '–'}</td>"
                  f"<td>{'✔' if v['cvd'] else '–'}</td><td>{'UYUMSUZ' if on else 'yok'}</td></tr>")
    table += "</table>"
    fib = fib_of(ev["pts"], ev["n"], F["high"].to_numpy(), F["low"].to_numpy(), top)
    ext = (F["high"] if up else F["low"]).iloc[i]
    lead = (f"{top} {'tepe' if up else 'dip'} {(F.index[i] + TR):%d.%m.%Y %H:%M} · {ext:,.1f} · tam anı 5m {(ev['moment'] + TR):%d.%m %H:%M} · "
            f"konum: {ev['loc']}{f' (bacağın {ev[chr(114)]:.3f}’ü)' if ev['r'] is not None else ''}.")
    charts = overview(F, {"i": i, "side": side, "fib": fib, "big": top})
    for f, v in rows.items():
        D = frames[f]
        c = D.index.searchsorted(ev["moment"], side="right") - 1
        r1 = {ind: rule1(D, c, side, ind) for ind in ("rsi", "cvd")}
        back = 2 if (v["rsi"] or v["cvd"]) and not (r1["rsi"] or r1["cvd"]) else 1
        zex = {"j": c, "side": side, "start": F.index[i], "step": F.index[1] - F.index[0], "big": top, "small": f, "back": back,
               "hits": {"rsi": v["rsi"], "cvd": v["cvd"]}}
        charts += f"<h3>{f} · {'UYUMSUZ' if v['rsi'] or v['cvd'] else 'yok'}</h3>{zoom(D, zex)}"
    return f"<section><h2>{html.escape(f'{n} · Backtest 1 · {label}')}</h2><p>{html.escape(lead)}</p>{table}{charts}</section>"


def bt1_pick(frames: dict, top: str = "4h") -> list[tuple[str, dict]]:
    F, five = frames[top], frames["5m"]
    hi, lo = F["high"].to_numpy(), F["low"].to_numpy()
    pts = zigzag(hi, lo, TURN[top])
    want = {(SHORT, "own"): "tepe · N.U 4h'nin kendisinde var", (SHORT, "ltf"): "tepe · N.U yalnız alt dilimlerde",
            (SHORT, "none"): "tepe · hiçbir dilimde N.U yok", (LONG, "own"): "dip · P.U 4h'nin kendisinde var",
            (LONG, "ltf"): "dip · P.U yalnız alt dilimlerde", (LONG, "none"): "dip · hiçbir dilimde P.U yok"}
    got = {}
    for n in range(len(pts) - 1, 1, -1):
        i, kind = pts[n]
        side = SHORT if kind == 1 else LONG
        m = moment_of(F, five, i, side == SHORT)
        if m is None:
            continue
        div = check(frames, top, m, side)
        own = div[top]["rsi"] or div[top]["cvd"]
        low = any(v["rsi"] or v["cvd"] for f, v in div.items() if f != top)
        cat = "own" if own else "ltf" if low else "none"
        if (side, cat) in want and (side, cat) not in got:
            loc, r = location(F, pts, n, top)
            got[(side, cat)] = {"i": i, "side": side, "moment": m, "div": div, "loc": loc, "r": r, "pts": pts, "n": n}
        if len(got) == len(want):
            break
    return [(want[k], got[k]) for k in want if k in got]


# ---------- backtest 2 ----------
def zone_events(frames: dict, trig: str) -> list[dict]:
    """The 4h zone signals with a divergence (as in backtest2.zone_signals), each with its outcome."""
    T = frames[trig]
    lower = frames[CONFIRM[trig]]
    ct = closes(T)
    h, l, c = T["high"].to_numpy(), T["low"].to_numpy(), T["close"].to_numpy()
    out = []
    for w in windows(T, trig):
        side = w["side"]
        j0, j1 = ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right")
        for j in range(max(j0, 3), min(j1, len(T) - WINDOW - 1)):
            ext = h[j] if side == SHORT else l[j]
            ratio = (ext - w["zero"]) / (w["one"] - w["zero"])
            if not (EDGE_HTF <= ratio <= TOP):
                continue
            rsi = divergences(T, side, "RSI")[j] or rule2_flags(T, side, "rsi", lower, np.array([j]))[0]
            cvd = divergences(T, side, "CVD")[j] or rule2_flags(T, side, "cvd", lower, np.array([j]))[0]
            if not (rsi or cvd):
                continue
            px = c[j]
            stop = ext * (1 + ROOM / 100) if side == SHORT else ext * (1 - ROOM / 100)
            best, stopped_at = 0.0, None
            for k in range(j + 1, j + 1 + WINDOW):
                if (h[k] >= stop) if side == SHORT else (l[k] <= stop):
                    stopped_at = k
                    break
                best = max(best, (1 - l[k] / px) * 100 if side == SHORT else (h[k] / px - 1) * 100)
            out.append({"j": j, "side": side, "rsi": bool(rsi), "cvd": bool(cvd), "one": w["one"], "zero": w["zero"], "ratio": ratio,
                        "best": best, "stopped": stopped_at, "stop": stop})
    return out


def bt2_zone_section(frames: dict, trig: str, ev: dict, n: int, label: str) -> str:
    T = frames[trig]
    hi, lo = T["high"].to_numpy(), T["low"].to_numpy()
    pts = zigzag(hi, lo, TURN[trig])
    one_i = next(i for i, _ in reversed(pts) if (hi[i] if ev["side"] == SHORT else lo[i]) == ev["one"] and i < ev["j"])
    zero_i = next(i for i, _ in reversed(pts) if (lo[i] if ev["side"] == SHORT else hi[i]) == ev["zero"] and i < ev["j"])
    kind = "RSI+CVD" if ev["rsi"] and ev["cvd"] else "RSI" if ev["rsi"] else "CVD"
    up = ev["side"] == SHORT
    j = ev["j"]
    T_ = lambda k: f"{(T.index[k] + TR):%d.%m.%Y %H:%M}"          # noqa: E731
    res = (f"stop ({ev['stop']:,.1f}, tepenin %{ROOM:g} ötesi) {T_(ev['stopped'])} mumunda oldu" if ev["stopped"] is not None else "100 mumda stop olmadı")
    explain = (f"Sinyal {T_(j)}: {kind} {'N.U' if up else 'P.U'}, {'tepe' if up else 'dip'} {(hi if up else lo)[j]:,.1f}, bacağın {ev['ratio']:.3f}'ünde "
               f"(bölge 0,34 – 0,886). Bacak (onaylanmış): {ev['one']:,.1f} → {ev['zero']:,.1f}. Giriş = kapanış {T['close'].iloc[j]:,.1f}. "
               f"Stoptan önce girişten en fazla %{ev['best']:.2f} {'düştü' if up else 'yükseldi'}; {res}.")
    ex = {"j": j, "side": ev["side"], "one": ev["one"], "zero": ev["zero"], "t_one": T.index[one_i], "t_zero": T.index[zero_i],
          "ratio": ev["ratio"], "after": (ev["stopped"] - j + 8) if ev["stopped"] is not None else 60}
    return chart(T, trig, ex, kind, f"{n} · Backtest 2 · {label}", explain)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in FRAMES}
    parts, n = [], 0
    for label, ev in bt1_pick(frames):
        n += 1
        parts.append(bt1_section(frames, "4h", ev, n, label))
        print(n, "BT1", label, (ev["moment"] + TR).strftime("%d.%m.%Y %H:%M"), ev["loc"])
    zev = zone_events(frames, "4h")
    for side, word in ((SHORT, "N.U"), (LONG, "P.U")):
        mine = [e for e in reversed(zev) if e["side"] == side]
        good = next((e for e in mine if e["best"] >= GOOD), None)
        bad = next((e for e in mine if e["stopped"] is not None and e["best"] < BAD), None)
        for e, state in ((good, "BAŞARILI"), (bad, "BAŞARISIZ")):
            n += 1
            if e is None:
                parts.append(f"<section><h2>{n} · Backtest 2 · 4h bölge {word} {state}: bulunamadı</h2></section>")
                continue
            parts.append(bt2_zone_section(frames, "4h", e, n, f"4h bölge {word} · {state}"))
            print(n, "BT2", word, state, (frames["4h"].index[e["j"]] + TR).strftime("%d.%m.%Y %H:%M"), f"en çok %{e['best']:.2f}")
    sev = [e for e in events("1h", frames) if e["any"]]
    for e, state in ((next((x for x in sev if x["worked"]), None), "ÇALIŞTI"), (next((x for x in sev if x["failed"]), None), "BAŞARISIZ")):
        n += 1
        if e is None:
            parts.append(f"<section><h2>{n} · Backtest 2 · 1h SFP {state}: bulunamadı</h2></section>")
            continue
        parts.append(sfp_section(frames, "1h", e, n).replace("<h2>", "<h2>Backtest 2 · ", 1))
        print(n, "BT2 SFP", state, (e["moment"] + TR).strftime("%d.%m.%Y %H:%M"))
    target = Path.home() / "Downloads" / "backtest-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>Backtest örnekleri</title><style>{CSS}{EXTRA_CSS}{CASC_CSS}</style>"
                      "<h1>Backtest 1 ve 2'den örnekler (diğer kurallar eklenmeden)</h1>"
                      "<p>1–6 Backtest 1: gerçek 4h tepe/dipleri, 4h → 5m her dilimde RSI ve CVD (tablo + her dilimin grafiği). "
                      "7–10 Backtest 2: 4h fib bölgesinde uyumsuzluk sinyali ve sonrası (başarılı = stoptan önce girişten ≥%3; başarısız = %1'e varmadan stop; stop = tepenin %2 ötesi). "
                      "11–12 Backtest 2: 1h SFP + uyumsuzluk, çalıştı / başarısız. Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
