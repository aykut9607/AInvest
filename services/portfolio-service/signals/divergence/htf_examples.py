r"""6 + 6 examples with the higher-frame context (4h, 1d) next to the trigger frame's rules (Aykut, 29 Nov 2026). Trigger 1h, X = 3 %.

  Backtest 1 (real 4h tops / bottoms, the 1h candle of the exact moment): trigger fired with a rich 4h/1d context, fired with a poor one,
             did not fire although the 4h/1d context was there; tops and bottoms.
  Backtest 2 (trigger v2 on 1h): rich 4h/1d context and worked, rich context and failed, no 4h/1d context; N.U and P.U.
4h / 1d context: rules_bridge.htf_tags (only closed 4h / 1d candles; the signal's price as the forming extreme).

  .\venv\Scripts\python.exe -m signals.divergence.htf_examples     -> Downloads\htf-baglam-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np

from signals.divergence import rules_bridge as rb
from signals.divergence.backtest1 import moment_of
from signals.divergence.backtest2 import closes
from signals.divergence.examples import CSS, TR
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.rules_examples import TAG_CSS, leg_for, tag_list
from signals.divergence.success_examples import chart, outcome
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import signals
from signals.divergence.turn_examples import EXTRA_CSS, fib_of, overview
from signals.divergence.turns import load

TF, HTF = "1h", ("4h", "1d")


def cats(tags: set[str]) -> set[str]:
    return {t.split("|")[0] for t in tags}


def htf_cats(row: dict) -> set[str]:
    return {f"{h} {c}" for h in HTF for c in cats(row["htf"][h])}


def blocks(row: dict) -> str:
    out = ""
    for label, tg in (("1h (tetik dilimi)", row["tags"]), ("4h bağlamı", row["htf"]["4h"]), ("1d bağlamı", row["htf"]["1d"])):
        out += f"<h3>{label} · {len(cats(tg))} kategori</h3>{tag_list(tg)}"
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in {"5m", "15m", "30m", "1h", "4h", "1d"}}
    T = frames[TF]
    osc = T["rsi"].to_numpy()
    ct = closes(T)
    hi, lo = T["high"].to_numpy(), T["low"].to_numpy()

    def row_at(j: int, side: int) -> dict:
        ext = float(hi[j] if side == SHORT else lo[j])
        when = ct[j].timestamp()
        return {"j": j, "ext": ext, "side": side, "tags": rb.tags(TF, j, ext, side), "htf": {h: rb.htf_tags(h, when, ext, side) for h in HTF}}

    sig = {}
    for side in (SHORT, LONG):
        r = signals(TF, frames, side)
        rows = []
        for j, e in zip(r["signal"], r["entry"]):
            row = row_at(int(j), side)
            row["e"] = int(e)
            row["res"], row["k"] = outcome(T, int(e), row["ext"], side)
            rows.append(row)
        sig[side] = rows
    print("  sinyaller ve bağlam hazır", flush=True)

    def ev_of(row: dict) -> dict:
        side, j, e = row["side"], row["j"], row["e"]
        back = 1 if divergences(T, side, "RSI")[j] or divergences(T, side, "CVD")[j] else 2
        one, zero, s = leg_for(frames, T, j, e, side)
        return {"method": "bizim", "side": side, "j": j, "ref": j - back, "e": e, "ext": row["ext"], "res": row["res"], "k": row["k"],
                "back": back, "one": one, "zero": zero, "wait": (j + 1, e), "leg": s}

    parts, n = [], 0
    F, five = frames["4h"], frames["5m"]
    pts = zigzag(F["high"].to_numpy(), F["low"].to_numpy(), TURN["4h"])
    for side, word in ((SHORT, "tepe"), (LONG, "dip")):
        fired = {r["j"]: r for r in sig[side]}
        want = {"zengin": None, "zayıf": None, "yok": None}
        for p in range(len(pts) - 1, 1, -1):
            i, kind = pts[p]
            if (kind == 1) != (side == SHORT):
                continue
            m = moment_of(F, five, i, side == SHORT)
            if m is None:
                continue
            j = int(T.index.searchsorted(m, side="right") - 1)
            if j in fired:
                c = len(htf_cats(fired[j]))
                key = "zengin" if c >= 4 else "zayıf" if c <= 2 else None          # <= 1 never happened at a 4h turn
                if key and want[key] is None:
                    want[key] = ("fired", fired[j], i, p)
            elif want["yok"] is None:
                row = row_at(j, side)
                if len(htf_cats(row)) >= 3:
                    want["yok"] = ("missed", row, i, p)
            if all(want.values()):
                break
        for key, label in (("zengin", "tetik çalıştı, 4h/1d bağlamı zengin"), ("zayıf", "tetik çalıştı, 4h/1d bağlamı zayıf"),
                           ("yok", "tetik çalışmadı, 4h/1d bağlamı var")):
            n += 1
            got = want[key]
            if got is None:
                parts.append(f"<section><h2>{n} · Backtest 1 · 4h {word} · {label}: bulunamadı</h2></section>")
                continue
            state, row, i, p = got
            head = f"{n} · Backtest 1 · 4h {word} {(F.index[i] + TR):%d.%m.%Y %H:%M} · {label}"
            lead = (f"4h {word} {(F['high'] if side == SHORT else F['low']).iloc[i]:,.1f}; tam anını içeren 1h mumu {(T.index[row['j']] + TR):%d.%m %H:%M}. "
                    + ("Tetik v2 bu mumda çalıştı." if state == "fired" else "Tetik v2 bu mumda çalışmadı."))
            body = blocks(row) + (chart(T, osc, ev_of(row)) if state == "fired" else
                                  overview(F, {"i": i, "side": side, "fib": fib_of(pts, p, F["high"].to_numpy(), F["low"].to_numpy(), "4h"), "big": "4h"}))
            parts.append(f"<section><h2>{html.escape(head)}</h2><p>{html.escape(lead)}</p>{body}</section>")
            print(n, head, flush=True)
    for side, word in ((SHORT, "N.U"), (LONG, "P.U")):
        rows = sorted(sig[side], key=lambda r: -r["e"])
        picks = [("4h/1d bağlamı zengin, BAŞARILI", next((r for r in rows if r["res"] == "worked" and len(htf_cats(r)) >= 4), None)),
                 ("4h/1d bağlamı zengin, BAŞARISIZ", next((r for r in rows if r["res"] == "failed" and len(htf_cats(r)) >= 4), None)),
                 ("4h/1d bağlamı yok", next((r for r in rows if not htf_cats(r) and r["res"] in ("worked", "failed")), None))]
        for label, row in picks:
            n += 1
            if row is None:
                parts.append(f"<section><h2>{n} · Backtest 2 · 1h {word} · {label}: bulunamadı</h2></section>")
                continue
            ev = ev_of(row)
            res = {"worked": "başarılı", "failed": "başarısız", "undecided": "belirsiz"}[row["res"]]
            head = f"{n} · Backtest 2 · 1h {word} · {label}"
            lead = (f"Sinyal {(T.index[row['j']] + TR):%d.%m.%Y %H:%M}, {'tepe' if side == SHORT else 'dip'} {row['ext']:,.1f} ({ev['leg']} bacağı), "
                    f"giriş {(T.index[row['e']] + TR):%d.%m %H:%M}; sonuç: {res}.")
            parts.append(f"<section><h2>{html.escape(head)}</h2><p>{html.escape(lead)}</p>{blocks(row)}{chart(T, osc, ev)}</section>")
            print(n, head, res, flush=True)
    target = Path.home() / "Downloads" / "htf-baglam-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>HTF bağlam örnekleri</title><style>{CSS}{EXTRA_CSS}{TAG_CSS}h3{{font-size:14px;margin:10px 0 2px}}</style>"
                      "<h1>Tetik v2 + 4h / 1d bağlamı: 6 + 6 örnek (1h, hedef %3)</h1>"
                      "<p>4h ve 1d bağlamı yalnız kapanmış mumlardan: o anda bilinen order block, FVG, arz/talep, breaker, S/R flip, range uçları, onaylanmış "
                      "salınımlarla Elliott / harmonik / reshort bantları / trend fib hedefleri, trend çizgileri, key level'lar, hacim profili. Oluşan 4h/1d mumunun "
                      "mum formasyonu sayılmaz. Grafik: kırmızı = uyumsuzluk, taralı = 5 mum bekleme, mavi = giriş, kırmızı yatay = tepe/dip, yeşil = %3 hedef, "
                      "daire = sonuç. Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
