r"""From the frame of an SFP down to 5m: RSI and CVD on every frame of the list (Aykut, 28 Nov 2026; DIVERGENCE_PLAN.md 1b).

Frames: 5m 15m 30m 1h 4h 6h 8h 12h 1d 1w. On each frame, the candle that holds the exact moment of the SFP's extreme (found on 5m):
  rule 1: against the previous candle;
  rule 2: against the candle two back when the indicator made its peak (trough) there (ind[c-2] >= ind[c-3]), price beyond both
          candles, ind[c] >= ind[c-1]; confirmed inside the candle on the next frame down (on 5m it counts on its own).
Found or not, every frame below is checked down to 5m (extra confirmation).

  .\venv\Scripts\python.exe -m signals.divergence.cascade     -> Downloads\sfp-kademe-ornekleri.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import pandas as pd

from signals.divergence.examples import CSS, TR
from signals.divergence.measure import LONG, SHORT
from signals.divergence.sfp_examples import AFTER, chart, outcome
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turn_examples import EXTRA_CSS, zoom
from signals.divergence.turns import load
from signals.divergence.two_back import confirm, turned, two_back

FRAMES = ("5m", "15m", "30m", "1h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")          # 3d added (Aykut, 28 Nov)
CONFIRM = {"15m": "5m", "30m": "15m", "1h": "30m", "4h": "1h", "6h": "1h", "8h": "4h", "12h": "6h", "1d": "12h", "3d": "1d", "1w": "1d"}


def rule1(D: pd.DataFrame, c: int, side: int, ind: str) -> bool:
    h, l, v = D["high"].to_numpy(), D["low"].to_numpy(), D[ind].to_numpy()
    return bool(h[c] > h[c - 1] and v[c] < v[c - 1]) if side == SHORT else bool(l[c] < l[c - 1] and v[c] > v[c - 1])


def rule2(D: pd.DataFrame, c: int, side: int, ind: str, lower: pd.DataFrame | None) -> bool:
    if c < 3 or not two_back(D, c, side, ind) or not turned(D, c, side, ind):
        return False
    if lower is None:          # 5m: counts on its own
        return True
    cf = confirm(D, lower, c, side, ind)
    return bool(cf and cf["ok"])


def cascade(frames: dict[str, pd.DataFrame], top_frame: str, moment: pd.Timestamp, side: int) -> list[dict]:
    rows = []
    for f in reversed(FRAMES[: FRAMES.index(top_frame) + 1]):
        D = frames[f]
        c = D.index.searchsorted(moment, side="right") - 1
        lower = frames[CONFIRM[f]] if f in CONFIRM else None
        r = {"frame": f, "c": c}
        for ind in ("rsi", "cvd"):
            r[f"{ind}1"] = rule1(D, c, side, ind)
            r[f"{ind}2"] = rule2(D, c, side, ind, lower)
        r["any"] = any(r[k] for k in ("rsi1", "cvd1", "rsi2", "cvd2"))
        rows.append(r)
    return rows


def find(frame: str, frames: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """The SFPs that worked (see events), the one with the most frames divergent per kind; |yok = none on the SFP's own frame."""
    best: dict[str, dict] = {}
    for e in events(frame, frames):
        if not e["worked"]:
            continue
        rows = e["rows"]
        score = sum(r["any"] for r in rows) + (2 if any(r["rsi2"] or r["cvd2"] for r in rows) else 0)
        tag = ("NU" if e["side"] == SHORT else "PU") + ("" if rows[0]["any"] else "|yok")
        if score > best.get(tag, {}).get("score", -1):
            best[tag] = e | {"score": score}
    return best


def events(frame: str, frames: dict[str, pd.DataFrame]) -> list[dict]:
    """Every SFP of the frame that re-entered (one close outside, the next back inside), newest first, with its outcome:
    'worked' = price then moved the frame's threshold the other way within 20 candles; 'failed' = within 20 candles a candle CLOSED
    beyond the SFP's own extreme (the SFP did not hold)."""
    F, five = frames[frame], frames["5m"]
    hi, lo, cl = F["high"].to_numpy(), F["low"].to_numpy(), F["close"].to_numpy()
    pts = zigzag(hi, lo, TURN[frame])
    step = F.index[1] - F.index[0]
    out = []
    for p in range(len(pts) - 3, -1, -1):
        a, kind = pts[p]
        b, end = pts[p + 1][0], pts[p + 2][0]
        side = SHORT if kind == 1 else LONG
        level = hi[a] if side == SHORT else lo[a]
        k = next((i for i in range(b + 1, min(end, len(F) - 2) + 1) if (cl[i] > level if side == SHORT else cl[i] < level)), None)
        if k is None or k + 1 + AFTER >= len(F) or not (cl[k + 1] < level if side == SHORT else cl[k + 1] > level):
            continue
        t = (k if hi[k] >= hi[k + 1] else k + 1) if side == SHORT else (k if lo[k] <= lo[k + 1] else k + 1)
        res = outcome(hi, lo, cl, k, t, side, TURN[frame] / 100)          # the one verdict shared with every page
        win = five.loc[F.index[t]: F.index[t] + step - pd.Timedelta("1ns")]
        moment = win["high"].idxmax() if side == SHORT else win["low"].idxmin()
        rows = cascade(frames, frame, moment, side)
        out.append({"frame": frame, "a": a, "b": b, "k": k, "t": t, "side": side, "level": level, "moved": res["moved"], "moment": moment, "rows": rows,
                    "worked": res["worked"], "failed": res["failed"], "broke": res["broke"],
                    "any": any(r["any"] for r in rows),
                    "divs": {ind: {"ok": rows[0][f"{ind}1"] or rows[0][f"{ind}2"], "cf": None} for ind in ("rsi", "cvd")}})
    return out


def section(frames, frame: str, ex: dict, n: int) -> str:
    F = frames[frame]
    side, t, k, rows = ex["side"], ex["t"], ex["k"], ex["rows"]
    up = side == SHORT
    T = lambda i: f"{(F.index[i] + TR):%d.%m.%Y %H:%M}"          # noqa: E731
    lead = (f"{'Önceki tepe' if up else 'Önceki dip'} (fib 1) {ex['level']:,.1f} ({T(ex['a'])}). {T(k)} mumu {'üstünde' if up else 'altında'} kapattı "
            f"({F['close'].iloc[k]:,.1f}), {T(k + 1)} içeride kapattı ({F['close'].iloc[k + 1]:,.1f}) → SFP. SFP'nin {'tepesi' if up else 'dibi'}: "
            f"{(F['high'] if up else F['low']).iloc[t]:,.1f}, tam anı 5m {(ex['moment'] + TR):%d.%m %H:%M}. ")
    if ex.get("failed"):
        bi = ex["broke"]
        lead += (f"SFP BAŞARISIZ: {T(bi)} mumu SFP'nin {'tepesinin üstünde' if up else 'dibinin altında'} kapattı ({F['close'].iloc[bi]:,.1f}); "
                 f"fiyat {'yükselmeye' if up else 'düşmeye'} devam etti.")
    else:
        lead += f"SFP ÇALIŞTI: sonraki {AFTER} mumda fiyat %{100 * ex['moved']:.1f} {'düştü' if up else 'yükseldi'}."
    mark = lambda b: "✔" if b else "–"          # noqa: E731
    table = ("<table class='casc'><tr><th>Dilim</th><th>Mum (tam anı içeren)</th><th>RSI · önceki mum</th><th>RSI · iki önceki (onaylı)</th>"
             "<th>CVD · önceki mum</th><th>CVD · iki önceki (onaylı)</th><th>Sonuç</th></tr>")
    for r in rows:
        D = frames[r["frame"]]
        table += (f"<tr class='{'on' if r['any'] else ''}'><td>{r['frame']}</td><td>{(D.index[r['c']] + TR):%d.%m %H:%M}</td><td>{mark(r['rsi1'])}</td>"
                  f"<td>{mark(r['rsi2'])}</td><td>{mark(r['cvd1'])}</td><td>{mark(r['cvd2'])}</td><td>{'UYUMSUZ' if r['any'] else 'yok'}</td></tr>")
    table += "</table>"
    charts = f"<h3>{frame} · SFP</h3>{chart(F, frame, ex)}"
    for r in rows:
        D = frames[r["frame"]]
        back = 2 if (r["rsi2"] or r["cvd2"]) and not (r["rsi1"] or r["cvd1"]) else 1
        hits = {ind: r[f"{ind}{back}"] for ind in ("rsi", "cvd")}
        zex = {"j": r["c"], "side": side, "start": F.index[t], "step": F.index[1] - F.index[0], "big": frame, "small": r["frame"],
               "back": back, "hits": hits}
        charts += (f"<h3>{r['frame']} · {'UYUMSUZ' if r['any'] else 'uyumsuzluk yok'} "
                   f"({'iki önceki mumla' if back == 2 else 'önceki mumla'} kıyas gösteriliyor)</h3>{zoom(D, zex)}")
    found_at = [r["frame"] for r in rows if r["any"]]
    own = (f"{'N.U' if up else 'P.U'} VAR ({', '.join(found_at)})" if found_at else f"{'N.U' if up else 'P.U'} YOK ({frame} → 5m hiçbir dilimde)")
    title = (f"{n} · {frame} {'tepe' if up else 'dip'} SFP · {'BAŞARISIZ' if ex.get('failed') else 'ÇALIŞTI'} · {own}")
    return f"<section><h2>{html.escape(title)}</h2><p>{html.escape(lead)}</p>{table}{charts}</section>"


def main12() -> None:
    """12 examples: worked with a divergence (2 tops, 2 bottoms), worked without any (2 + 2), failed without any (2 + 2)."""
    frames = {f: load("BTC", f) for f in FRAMES}
    groups = [("worked", True), ("worked", False), ("failed", False)]
    picked: list[tuple[str, dict]] = []
    # 4h first; 1h, 6h, 8h, 12h, 1d only when 4h has too few of a kind
    pool = [e for f in ("4h", "1h", "6h", "8h", "12h", "1d") for e in events(f, frames)]
    for state, has in groups:
        for side in (SHORT, LONG):
            got = [e for e in pool if e[state] and e["any"] == has and e["side"] == side][:2]
            picked += [(f"{state}|{has}|{side}", e) for e in got]
            if len(got) < 2:
                print("eksik:", state, has, "tepe" if side == SHORT else "dip", len(got))
    parts = []
    for n, (_, e) in enumerate(picked, 1):
        parts.append(section(frames, e["frame"], e, n))
        print(n, e["frame"], "tepe" if e["side"] == SHORT else "dip", "ÇALIŞTI" if e["worked"] else "BAŞARISIZ", (e["moment"] + TR).strftime("%d.%m.%Y %H:%M"),
              "| uyumsuz:", ",".join(r["frame"] for r in e["rows"] if r["any"]) or "yok")
    css = ".casc{border-collapse:collapse;margin:8px 0 12px;font-size:13px}.casc td,.casc th{border:1px solid #ddd;padding:4px 10px;text-align:center}" \
          ".casc tr.on td{background:#fdecea;font-weight:600}h3{font-size:14px;margin:16px 0 2px}"
    target = Path.home() / "Downloads" / "sfp-olan-olmayan-12-ornek.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>SFP olan / olmayan</title><style>{CSS}{EXTRA_CSS}{css}</style>"
                      "<h1>SFP: çalışan (uyumsuzluk var / yok) ve başarısız (uyumsuzluk yok)</h1>"
                      "<p>1–4: SFP çalıştı, N.U/P.U var · 5–8: SFP çalıştı, hiçbir dilimde N.U/P.U yok · 9–12: SFP başarısız (içeri girdikten sonra 20 mum içinde "
                      "SFP'nin tepesi/dibi dışında kapanış), N.U/P.U yok. Her örnekte SFP dilimi → 5m kademe kademe RSI ve CVD (önceki mum ve onaylı iki önceki mum). "
                      "Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if "12" in sys.argv:
        main12()
        return
    frames = {f: load("BTC", f) for f in FRAMES}
    parts, n = [], 0
    for frame in ("4h",):
        best = find(frame, frames)
        for tag in ("NU", "NU|yok", "PU", "PU|yok"):
            n += 1
            parts.append(section(frames, frame, best[tag], n) if tag in best else f"<section><h2>{n} · {frame} {tag}: bulunamadı</h2></section>")
            if tag in best:
                print(frame, tag, (best[tag]["moment"] + TR).strftime("%d.%m.%Y %H:%M"),
                      " | ".join(f"{r['frame']}: " + ",".join(k for k in ("rsi1", "rsi2", "cvd1", "cvd2") if r[k]) for r in best[tag]["rows"]))
    css = ".casc{border-collapse:collapse;margin:8px 0 12px;font-size:13px}.casc td,.casc th{border:1px solid #ddd;padding:4px 10px;text-align:center}" \
          ".casc tr.on td{background:#fdecea;font-weight:600}h3{font-size:14px;margin:16px 0 2px}"
    target = Path.home() / "Downloads" / "sfp-kademe-ornekleri.html"
    target.write_text(f"<!doctype html><meta charset='utf-8'><title>SFP kademe kademe</title><style>{CSS}{EXTRA_CSS}{css}</style>"
                      "<h1>SFP'den 5m'ye kademe kademe RSI ve CVD</h1>"
                      "<p>SFP'nin tepesinin (dibinin) tam anı 5m'de bulunur. Sonra 4h → 1h → 30m → 15m → 5m her dilimde o anı içeren mum, önceki mumla (1. kural) ve "
                      "gösterge orada döndüyse iki önceki mumla (2. kural; bir alt dilimde onaylı, 5m'de onaysız) kıyaslanır. Bir dilimde bulunsa da 5m'ye kadar inilir. "
                      "Tablo özet; altında her dilimin grafiği (mavi alan = SFP mumu). Saatler Türkiye saati, veri BYBIT:BTCUSD.P.</p>" + "".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
