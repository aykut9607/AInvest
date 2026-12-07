r"""Backtest 1 (Aykut, 28 Nov 2026; signals/rules/DIVERGENCE_PLAN.md 1b): at BTC's real tops and bottoms, was there a divergence?

  .\venv\Scripts\python.exe -m signals.divergence.backtest1      -> signals/reports/backtest1-tepe-dip.md + .json

Tops / bottoms: percent zigzag of 1h 3, 4h 5, 6h 6, 8h 7, 12h 8, 1d 10, 3d 15, 1w 20 % (wicks; confirmed only by a later candle).
For each one, the exact 5m candle of the extreme; then from its frame down to 5m (frames 5m 15m 30m 1h 4h 6h 8h 12h 1d 3d 1w), on every
frame the candle holding that moment is checked, RSI and CVD separately:
  rule 1 against the previous candle; rule 2 against the candle two back when the indicator turned there, price beyond both,
  confirmed inside the candle on the next frame down (on 5m on its own)   -- signals/divergence/cascade.py
Where the top / bottom stands on the frame's previous leg (top: previous top = 1, the bottom after it = 0):
  zone     LTF (1h) 0.5 ... 0.886, HTF 0.34 ... 0.886
  SFP      beyond 1 with at most one close outside (a wick only, or one close outside and the next back inside)
  break    beyond 1 with two or more closes outside in a row (an SFP cancelled; still a real turn afterwards)
  0.886-1, shallow (below the zone), none (no previous leg)
  "fib" in the combinations = zone or SFP.
Reference: the same cascade on ordinary candles of the frame that made a higher high (lower low) than the previous candle but were
not a turning point (a sample of up to 1,500 per frame), so a rate at the tops can be read as more or less than usual.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.cascade import CONFIRM, FRAMES, rule1, rule2
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import load

TURN_FRAMES = ("1h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
LTF_EDGE, HTF_EDGE, TOP_EDGE = 0.5, 0.34, 0.886
SAMPLE = 1500
REPORT = Path(__file__).resolve().parents[1] / "reports" / "backtest1-tepe-dip"


def location(F: pd.DataFrame, pts: list, n: int, frame: str) -> tuple[str, float | None]:
    if n < 2:
        return "yok", None
    hi, lo, cl = F["high"].to_numpy(), F["low"].to_numpy(), F["close"].to_numpy()
    (a, _), (b, _), (i, kind) = pts[n - 2], pts[n - 1], pts[n]
    up = kind == 1
    one, zero = (hi[a], lo[b]) if up else (lo[a], hi[b])
    ext = hi[i] if up else lo[i]
    r = (ext - zero) / (one - zero)
    edge = LTF_EDGE if frame == "1h" else HTF_EDGE
    if r > 1:
        outside = (lambda j: cl[j] > one) if up else (lambda j: cl[j] < one)
        start = i if outside(i) else (i + 1 if i + 1 < len(cl) and outside(i + 1) else None)
        if start is None:
            return "SFP", r          # a wick beyond, no close outside
        s, e = start, start
        while s - 1 > b and outside(s - 1):
            s -= 1
        while e + 1 < len(cl) and outside(e + 1):
            e += 1
        return ("SFP" if e - s + 1 == 1 else "kırılım"), r
    if r >= TOP_EDGE:
        return "0,886–1", r
    if r >= edge:
        return "bölge", r
    return "sığ", r


def moment_of(F: pd.DataFrame, five: pd.DataFrame, i: int, up: bool) -> pd.Timestamp | None:
    step = F.index[1] - F.index[0] if F.index[1] - F.index[0] <= F.index[-1] - F.index[-2] else F.index[-1] - F.index[-2]
    end = F.index[i + 1] if i + 1 < len(F) else F.index[i] + step
    win = five.loc[F.index[i]: end - pd.Timedelta("1ns")]
    if win.empty:
        return None
    return win["high"].idxmax() if up else win["low"].idxmin()


def check(frames: dict, top: str, moment: pd.Timestamp, side: int) -> dict:
    """{frame: {rsi: bool, cvd: bool}} from `top` down to 5m (rule 1 or rule 2)."""
    out = {}
    for f in reversed(FRAMES[: FRAMES.index(top) + 1]):
        D = frames[f]
        c = D.index.searchsorted(moment, side="right") - 1
        if c < 3:
            continue
        lower = frames[CONFIRM[f]] if f in CONFIRM else None
        out[f] = {ind: bool(rule1(D, c, side, ind) or rule2(D, c, side, ind, lower)) for ind in ("rsi", "cvd")}
    return out


def run() -> dict:
    frames = {f: load("BTC", f) for f in FRAMES}
    five = frames["5m"]
    rng = np.random.default_rng(7)
    result = {}
    for top in TURN_FRAMES:
        F = frames[top]
        hi, lo = F["high"].to_numpy(), F["low"].to_numpy()
        pts = zigzag(hi, lo, TURN[top])
        rows = []
        for n, (i, kind) in enumerate(pts):
            up = kind == 1
            m = moment_of(F, five, i, up)
            if m is None:
                continue
            loc, r = location(F, pts, n, top)
            rows.append({"time": str(F.index[i]), "side": "tepe" if up else "dip", "loc": loc, "ratio": r,
                         "div": check(frames, top, m, SHORT if up else LONG)})
        # reference: ordinary higher highs / lower lows of the frame that were not turning points
        turns = {i for i, _ in pts}
        ref = {}
        for side, name in ((SHORT, "tepe"), (LONG, "dip")):
            cand = np.flatnonzero(np.r_[False, hi[1:] > hi[:-1]] if side == SHORT else np.r_[False, lo[1:] < lo[:-1]])
            cand = np.array([c for c in cand if c not in turns and c >= 3])
            pick = rng.choice(cand, size=min(SAMPLE, len(cand)), replace=False)
            sample = []
            for c in pick:
                m = moment_of(F, five, int(c), side == SHORT)
                if m is not None:
                    sample.append(check(frames, top, m, side))
            ref[name] = sample
        result[top] = {"rows": rows, "ref": ref}
        print(f"  {top}: {len(rows)} tepe/dip, referans {len(ref['tepe'])} + {len(ref['dip'])}", flush=True)
    return result


def pct(x: float) -> str:
    return f"%{100 * x:.0f}"


def summarize(result: dict) -> tuple[str, dict]:
    lines = ["# Backtest 1: BTC tepe ve diplerinde RSI, CVD ve fib", "",
             "Veri: BYBIT:BTCUSD.P, 27.11.2023 – 27.11.2026. Tepe/dip: yüzde zigzag (1h %3, 4h %5, 6h %6, 8h %7, 12h %8, 1d %10, 3d %15, 1w %20). "
             "Uyumsuzluk: 1. kural (önceki mum) veya 2. kural (gösterge iki mum önce döndüyse iki önceki mum, bir alt dilimde onaylı; 5m'de onaysız). "
             "Her tepe/dip için o dilimden 5m'ye kadar her dilimde, tepenin tam anını içeren mum. "
             "Parantez: aynı dilimde tepe olmayan sıradan 'önceki mumdan yüksek tepe' mumlarında aynı oran (referans).", ""]
    summary = {}
    for top, res in result.items():
        rows = res["rows"]
        for side in ("tepe", "dip"):
            s = [r for r in rows if r["side"] == side]
            ref = res["ref"][side]
            if not s:
                continue
            locs = pd.Series([r["loc"] for r in s]).value_counts()
            fib = [r["loc"] in ("bölge", "SFP") for r in s]
            word = "N.U" if side == "tepe" else "P.U"
            lines += [f"## {top} {side}leri ({len(s)}) · {word}", "",
                      "Konum: " + " · ".join(f"{k} {v} ({pct(v / len(s))})" for k, v in locs.items()) + f" · fib (bölge veya SFP) {pct(np.mean(fib))}", "",
                      "| Dilim | RSI | CVD | RSI ve CVD | fib + RSI | fib + CVD | fib + RSI + CVD |", "|---|---|---|---|---|---|---|"]
            frames_here = [f for f in reversed(FRAMES[: FRAMES.index(top) + 1])]
            stats = {}
            for f in frames_here:
                have = [r for r in s if f in r["div"]]
                rr = [r["div"][f] for r in have]
                fb = [r["loc"] in ("bölge", "SFP") for r in have]
                refs = [x[f] for x in ref if f in x]
                if not rr:
                    continue
                rsi = np.mean([d["rsi"] for d in rr]); cvd = np.mean([d["cvd"] for d in rr]); both = np.mean([d["rsi"] and d["cvd"] for d in rr])
                r_rsi = np.mean([d["rsi"] for d in refs]); r_cvd = np.mean([d["cvd"] for d in refs]); r_both = np.mean([d["rsi"] and d["cvd"] for d in refs])
                f_rsi = np.mean([d["rsi"] and b for d, b in zip(rr, fb)]); f_cvd = np.mean([d["cvd"] and b for d, b in zip(rr, fb)])
                f_both = np.mean([d["rsi"] and d["cvd"] and b for d, b in zip(rr, fb)])
                lines.append(f"| {f} | {pct(rsi)} ({pct(r_rsi)}) | {pct(cvd)} ({pct(r_cvd)}) | {pct(both)} ({pct(r_both)}) | {pct(f_rsi)} | {pct(f_cvd)} | {pct(f_both)} |")
                stats[f] = {"rsi": rsi, "cvd": cvd, "both": both, "ref_rsi": r_rsi, "ref_cvd": r_cvd, "ref_both": r_both,
                            "fib_rsi": f_rsi, "fib_cvd": f_cvd, "fib_both": f_both}
            own = frames_here[0]
            anyf = lambda r, k: any(v[k] for v in r["div"].values())          # noqa: E731
            any_rsi, any_cvd = np.mean([anyf(r, "rsi") for r in s]), np.mean([anyf(r, "cvd") for r in s])
            any_div = np.mean([anyf(r, "rsi") or anyf(r, "cvd") for r in s])
            ref_any = np.mean([any(v["rsi"] or v["cvd"] for v in x.values()) for x in ref]) if ref else float("nan")
            count = [sum(v["rsi"] or v["cvd"] for v in r["div"].values()) for r in s]
            lines += ["", f"Kendi diliminde ({own}) RSI veya CVD: {pct(np.mean([r['div'][own]['rsi'] or r['div'][own]['cvd'] for r in s if own in r['div']]))} · "
                      f"{own} → 5m herhangi bir dilimde: RSI {pct(any_rsi)}, CVD {pct(any_cvd)}, ikisinden biri {pct(any_div)} (referans {pct(ref_any)}) · "
                      f"uyumsuz dilim sayısı medyan {np.median(count):.0f} / {len(frames_here)}", ""]
            for loc in ("bölge", "SFP", "kırılım"):
                sub = [r for r in s if r["loc"] == loc]
                if sub:
                    lines.append(f"- {loc} ({len(sub)}): herhangi bir dilimde RSI {pct(np.mean([anyf(r, 'rsi') for r in sub]))}, "
                                 f"CVD {pct(np.mean([anyf(r, 'cvd') for r in sub]))}, kendi diliminde RSI veya CVD "
                                 f"{pct(np.mean([r['div'][own]['rsi'] or r['div'][own]['cvd'] for r in sub if own in r['div']]))}")
            lines.append("")
            summary[f"{top}|{side}"] = {"n": len(s), "locations": locs.to_dict(), "frames": stats, "any_rsi": any_rsi, "any_cvd": any_cvd,
                                        "any": any_div, "ref_any": ref_any}
    return "\n".join(lines), summary


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    result = run()
    text, summary = summarize(result)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text(text, encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps({"summary": summary, "events": {k: v["rows"] for k, v in result.items()}},
                                                      ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
