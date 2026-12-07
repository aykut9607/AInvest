r"""6 + 6 examples before the rules are measured on top of trigger v2 (Aykut, 29 Nov 2026). Trigger frame 1h (X = 3 %).

  Backtest 1 (real 4h tops / bottoms, the 1h candle holding the exact moment): the trigger fired with many rules, fired with few,
             did not fire although rules were there; tops and bottoms.
  Backtest 2 (trigger v2 signals on 1h): with rules and worked, with rules and failed, without any rule; N.U and P.U.
The rules of a candle: signals/divergence/rules_bridge.py (the rule tree on the perp data, known at the candle's close).

  .\venv\Scripts\python.exe -m signals.divergence.rules_examples     -> Downloads\kural-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence import rules_bridge as rb
from signals.divergence.backtest1 import moment_of
from signals.divergence.examples import CSS, TR
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.success_examples import chart, outcome
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import LEGS, leg_arrays, signals
from signals.divergence.turn_examples import EXTRA_CSS, fib_of, overview
from signals.divergence.turns import load

TF = "1h"
TAG_CSS = ".tags{margin:6px 0 10px;padding:0;list-style:none}.tags li{display:inline-block;margin:2px 4px 2px 0;padding:2px 8px;border-radius:10px;" \
          "background:#eef3fb;font-size:12.5px}.tags li b{color:#2a6fdb}"


def tag_list(tags: set[str]) -> str:
    if not tags:
        return "<p class='no'>Bu mumda kural ağacından hiçbir kural yok.</p>"
    items = []
    for t in sorted(tags):
        cat, rest = t.split("|", 1)
        items.append(f"<li><b>{html.escape(cat)}</b> · {html.escape(rest.strip('|').replace('|', ' · '))}</li>")
    return f"<ul class='tags'>{''.join(items)}</ul>"


def leg_for(frames: dict, T: pd.DataFrame, j: int, e: int, side: int) -> tuple[float, float, str]:
    """The leg (1, 0) whose zone or SFP made the signal, for the drawing."""
    h, l, c = T["high"].to_numpy(), T["low"].to_numpy(), T["close"].to_numpy()
    ext = h[j] if side == SHORT else l[j]
    for s, edge in LEGS.items():
        one, zero = leg_arrays(T, frames[s], s, side)
        o, z = one[j], zero[j]
        if np.isnan(o):
            continue
        r = (ext - z) / (o - z)
        if edge <= r <= 0.886 or (r > 1 and ((c[e] < o) if side == SHORT else (c[e] > o))):
            return o, z, s
    return np.nan, np.nan, "?"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in {"5m", "15m", "30m", "1h", "4h", "1d"}}
    T = frames[TF]
    osc = T["rsi"].to_numpy()
    parts, n = [], 0

    # trigger v2 on 1h, with outcomes and the rules at each signal
    sig = {}
    for side in (SHORT, LONG):
        r = signals(TF, frames, side)
        ext_of = T["high"].to_numpy() if side == SHORT else T["low"].to_numpy()
        rows = []
        for j, e in zip(r["signal"], r["entry"]):
            res, k = outcome(T, int(e), float(ext_of[j]), side)
            rows.append({"j": int(j), "e": int(e), "ext": float(ext_of[j]), "res": res, "k": k, "side": side,
                         "tags": rb.tags(TF, int(j), float(ext_of[j]), side)})
        sig[side] = rows
    print("  sinyaller ve kurallar hazır", flush=True)

    def ev_of(row: dict) -> dict:
        side, j, e = row["side"], row["j"], row["e"]
        back = 1 if divergences(T, side, "RSI")[j] or divergences(T, side, "CVD")[j] else 2
        one, zero, s = leg_for(frames, T, j, e, side)
        return {"method": "bizim", "side": side, "j": j, "ref": j - back, "e": e, "ext": row["ext"], "res": row["res"], "k": row["k"],
                "back": back, "one": one, "zero": zero, "wait": (j + 1, e), "leg": s}

    def cats(tags):
        return {t.split("|")[0] for t in tags}

    # ---------- backtest 1 ----------
    F, five = frames["4h"], frames["5m"]
    pts = zigzag(F["high"].to_numpy(), F["low"].to_numpy(), TURN["4h"])
    for side, word in ((SHORT, "tepe"), (LONG, "dip")):
        fired = {r["j"]: r for r in sig[side]}
        want = {"çok": None, "az": None, "yok": None}
        for p in range(len(pts) - 1, 1, -1):
            i, kind = pts[p]
            if (kind == 1) != (side == SHORT):
                continue
            m = moment_of(F, five, i, side == SHORT)
            if m is None:
                continue
            j = T.index.searchsorted(m, side="right") - 1
            if j in fired:
                c = len(cats(fired[j]["tags"]))
                key = "çok" if c >= 3 else "az" if c >= 1 else None
                if key and want[key] is None:
                    want[key] = ("fired", fired[j], i, p)
            elif want["yok"] is None:
                ext = T["high"].iloc[j] if side == SHORT else T["low"].iloc[j]
                tg = rb.tags(TF, int(j), float(ext), side)
                if tg:
                    want["yok"] = ("missed", {"j": int(j), "tags": tg, "ext": float(ext)}, i, p)
            if all(want.values()):
                break
        for key, label in (("çok", "tetik çalıştı, çok kural"), ("az", "tetik çalıştı, az kural"), ("yok", "tetik çalışmadı, kurallar var")):
            n += 1
            got = want[key]
            if got is None:
                parts.append(f"<section><h2>{n} · Backtest 1 · 4h {word} · {label}: bulunamadı</h2></section>")
                continue
            state, row, i, p = got
            head = f"{n} · Backtest 1 · 4h {word} {(F.index[i] + TR):%d.%m.%Y %H:%M} · {label}"
            lead = (f"4h {word} {(F['high'] if side == SHORT else F['low']).iloc[i]:,.1f}; tam anını içeren 1h mumu {(T.index[row['j']] + TR):%d.%m %H:%M}. "
                    + ("Tetik v2 bu mumda çalıştı (uyumsuzluk + fib/SFP + 5 mum bekleme). " if state == "fired" else
                       "Tetik v2 bu mumda ÇALIŞMADI (uyumsuzluk, fib/SFP ya da bekleme şartlarından biri yok). ")
                    + f"Kurallar ({len(cats(row['tags']))} kategori):")
            body = tag_list(row["tags"])
            if state == "fired":
                body += chart(T, osc, ev_of(row))
            else:
                body += overview(F, {"i": i, "side": side, "fib": fib_of(pts, p, F["high"].to_numpy(), F["low"].to_numpy(), "4h"), "big": "4h"})
            parts.append(f"<section><h2>{html.escape(head)}</h2><p>{html.escape(lead)}</p>{body}</section>")
            print(n, head, flush=True)

    # ---------- backtest 2 ----------
    for side, word in ((SHORT, "N.U"), (LONG, "P.U")):
        rows = sorted(sig[side], key=lambda r: -r["e"])
        picks = [("kurallar var, BAŞARILI", next((r for r in rows if r["res"] == "worked" and len(cats(r["tags"])) >= 2), None)),
                 ("kurallar var, BAŞARISIZ", next((r for r in rows if r["res"] == "failed" and len(cats(r["tags"])) >= 2), None)),
                 ("hiç kural yok", next((r for r in rows if not r["tags"] and r["res"] in ("worked", "failed")), None))]
        for label, row in picks:
            n += 1
            if row is None:
                parts.append(f"<section><h2>{n} · Backtest 2 · {word} · {label}: bulunamadı</h2></section>")
                continue
            ev = ev_of(row)
            res = {"worked": "başarılı", "failed": "başarısız", "undecided": "belirsiz"}[row["res"]]
            head = f"{n} · Backtest 2 · 1h {word} · {label}"
            lead = (f"Sinyal {(T.index[row['j']] + TR):%d.%m.%Y %H:%M}, {'tepe' if side == SHORT else 'dip'} {row['ext']:,.1f} ({ev['leg']} bacağı), "
                    f"giriş {(T.index[row['e']] + TR):%d.%m %H:%M}; sonuç: {res}. Kurallar ({len(cats(row['tags']))} kategori):")
            parts.append(f"<section><h2>{html.escape(head)}</h2><p>{html.escape(lead)}</p>{tag_list(row['tags'])}{chart(T, osc, ev)}</section>")
            print(n, head, res, flush=True)

    target = Path.home() / "Downloads" / "kural-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>Kural örnekleri</title><style>{CSS}{EXTRA_CSS}{TAG_CSS}</style>"
                      "<h1>Tetik v2 + kural ağacı: 6 + 6 örnek (1h, hedef %3)</h1>"
                      "<p>Kurallar: Elliott, harmonik, SFP, Fibonacci (reshort bantları, trend fib hedefleri), Price action (mum, trend çizgisi, kama/üçgen, "
                      "S/R flip, range), Smart money (order block, FVG, arz/talep, breaker), key level, hacim profili, önceki dönem seviyeleri, EXT bantları. "
                      "Hepsi mumun kapanışında bilinen veriyle. Grafik: kırmızı = uyumsuzluk, taralı = 5 mum bekleme, mavi = giriş, kırmızı yatay = tepe/dip, "
                      "yeşil yatay = %3 hedef, daire = sonuç. Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
