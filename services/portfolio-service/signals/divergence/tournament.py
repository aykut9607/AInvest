r"""Which LTF trigger should the engine start with? All candidates on the realized data, the same success test (Aykut, 29 Nov 2026).

worked = price went X % from the entry before any candle CLOSED beyond the signal's top (bottom); failed = that close first (X: 5m 1,
15m 1.5, 30m 2, 45m 2.5, 1h 3 %). LTF frames 5m 15m 30m 45m 1h; the fib zone = 0.5 ... 0.886 of the confirmed 1h leg.
Candidates
  barbar (the SERS41 divergence logic: oscillator pivots, the label 5 candles later, entry = the label candle's close, top = the pivot's
  price): on RSI, on CVD, on both at the same pivot; each anywhere and in the fib zone.
  ours (rule 1 previous candle / rule 2 two back confirmed one frame down; in the fib zone; the first signal of the leg; 5 candles without a
  close beyond the top; entry = the close of the 5th): RSI, CVD, RSI and CVD on the same candle, RSI or CVD; plus RSI + 5 candles without fib.
  SFP on 1h (one close outside at most, the next back inside) with our divergence on 1h or below, and with a barbar label.
Winner per side: the highest success over the five frames together among candidates with at least 100 signals.

  .\venv\Scripts\python.exe -m signals.divergence.tournament     -> signals/reports/tetik-secimi.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import Candle
from signals.divergence.backtest2 import closes, rule2_flags, windows
from signals.divergence.cascade import FRAMES as CASCADE_FRAMES
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import LOWER, X, first_per_leg, test_sfp, verdict, wait
from signals.divergence.turns import load
from signals.indicators.rsi_divergence import REGULAR_BEARISH, REGULAR_BULLISH, divergences as osc_divergences, rsi

LTF_FRAMES = ("5m", "15m", "30m", "45m", "1h")
MIN_N = 100
REPORT = Path(__file__).resolve().parents[1] / "reports" / "tetik-secimi"


def barbar_lists(T: pd.DataFrame) -> dict:
    candles = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume) for t, r in T.iterrows()]
    r = [None if v is None else v for v in rsi(list(T["close"].to_numpy()))]
    c = list(T["cvd"].to_numpy())
    keep = lambda ds: [d for d in ds if d.kind in (REGULAR_BULLISH, REGULAR_BEARISH)]          # noqa: E731
    return {"RSI": keep(osc_divergences(candles, r, "RSI")), "CVD": keep(osc_divergences(candles, c, "CVD"))}


def frame_candidates(f: str, frames: dict) -> dict[str, dict]:
    """{candidate|side: verdict dict} for one LTF frame."""
    T, S = frames[f], frames["1h"]
    ws = windows(S, "1h")
    ct = closes(T)
    h, l = T["high"].to_numpy(), T["low"].to_numpy()
    lower = frames[LOWER[f]] if f in LOWER else None
    bb = barbar_lists(T)
    out = {}
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        ext_of = h if side == SHORT else l
        leg_id = np.full(len(T), -1)
        zone_one = np.full(len(T), np.nan)
        zone_zero = np.full(len(T), np.nan)
        for n, w in enumerate(ws):
            if w["side"] != side:
                continue
            span = np.arange(ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right"))
            leg_id[span], zone_one[span], zone_zero[span] = n, w["one"], w["zero"]
        in_zone = lambda idx, price: (leg_id[idx] >= 0) & (np.nan_to_num((price - zone_zero[idx]) / (zone_one[idx] - zone_zero[idx]), nan=-1) >= 0.5) \
            & (np.nan_to_num((price - zone_zero[idx]) / (zone_one[idx] - zone_zero[idx]), nan=9) <= 0.886)          # noqa: E731
        # barbar
        kind = REGULAR_BEARISH if side == SHORT else REGULAR_BULLISH
        sets = {}
        for osc in ("RSI", "CVD"):
            ds = [d for d in bb[osc] if d.kind == kind]
            sets[osc] = {d.pivot_index: d for d in ds}
        both = [sets["RSI"][p] for p in sets["RSI"] if p in sets["CVD"]]
        for label, ds in (("barbar RSI", list(sets["RSI"].values())), ("barbar CVD", list(sets["CVD"].values())), ("barbar RSI+CVD", both)):
            e = np.array([d.confirmed_at for d in ds], dtype=int)
            x = np.array([d.price for d in ds], dtype=float)
            out[f"{label}|{name}"] = verdict(T, e, x, side, X[f])
            z = in_zone(e, x) if len(e) else np.zeros(0, dtype=bool)
            out[f"{label} + fib|{name}"] = verdict(T, e[z], x[z], side, X[f])
        # ours
        new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
        cand = np.flatnonzero(new)
        cand = cand[cand >= 3]
        div = {}
        for ind, col in (("RSI", "rsi"), ("CVD", "cvd")):
            r1 = divergences(T, side, ind)[cand]
            r2 = np.zeros(len(cand), dtype=bool)
            r2[~r1] = rule2_flags(T, side, col, lower, cand[~r1])
            div[ind] = r1 | r2
        zc = in_zone(cand, ext_of[cand])
        variants = {"bizim RSI": div["RSI"], "bizim CVD": div["CVD"], "bizim RSI ve CVD (aynı mum)": div["RSI"] & div["CVD"],
                    "bizim RSI veya CVD": div["RSI"] | div["CVD"]}
        for label, m in variants.items():
            sig = cand[m & zc]
            first = first_per_leg(sig, leg_id[sig])
            e, x = wait(T, first, ext_of[first], side, 5, True)
            out[f"{label} + fib + ilk + 5 mum|{name}"] = verdict(T, e, x, side, X[f])
        sig = cand[div["RSI"]]
        e, x = wait(T, sig, ext_of[sig], side, 5, True)
        out[f"bizim RSI + 5 mum (fib'siz)|{name}"] = verdict(T, e, x, side, X[f])
        ref = cand[~div["RSI"] & ~div["CVD"]]
        out[f"referans: uyumsuzluksuz yeni tepe/dip|{name}"] = verdict(T, ref, ext_of[ref], side, X[f])
        rz = ref[zc[~div["RSI"] & ~div["CVD"]]]
        out[f"referans: uyumsuzluksuz, fib bölgesinde|{name}"] = verdict(T, rz, ext_of[rz], side, X[f])
    return out


def summary(v: dict) -> dict:
    if not v.get("n"):
        return {"n": 0}
    return {"n": int(v["n"]), "worked": round(float(v["worked"].mean()), 3), "failed": round(float(v["failed"].mean()), 3)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(LTF_FRAMES) | set(CASCADE_FRAMES)}
    per_frame, pooled = {}, {}
    for f in LTF_FRAMES:
        per_frame[f] = frame_candidates(f, frames)
        for key, v in per_frame[f].items():
            if v.get("n"):
                p = pooled.setdefault(key, {"w": 0, "f": 0, "n": 0})
                p["w"] += int(v["worked"].sum()); p["f"] += int(v["failed"].sum()); p["n"] += int(v["n"])
        print("  ", f, flush=True)
    sfp, counts = test_sfp("1h", frames)
    sfp_rows: dict[str, list] = {"N.U": [], "P.U": []}
    for key, d in sfp.items():          # keys are "N.U|SFP + ..." (side first)
        side, label = key.split("|", 1)
        if d.get("n") and label != "SFP, bizim RSI yok":
            sfp_rows[side].append((f"{label} (SFP 1h)", {"w": round(d["worked"] * d["n"]), "f": round(d["failed"] * d["n"]), "n": d["n"]}))
    lines = ["# Tetik seçimi: bütün adaylar, gerçekleşmiş sonuçlar", "",
             "Başarılı = girişten X % (5m %1, 15m %1,5, 30m %2, 45m %2,5, 1h %3), sinyalin tepesi (dibi) dışında kapanıştan önce. "
             "Toplam = 5m + 15m + 30m + 45m + 1h birlikte. Kazanan: toplam en az 100 sinyal, en yüksek başarı. BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026.", ""]
    result = {}
    for side in ("N.U", "P.U"):
        rows = [(key.split("|")[0], p) for key, p in pooled.items() if key.endswith("|" + side)] + sfp_rows[side]
        rows.sort(key=lambda r: -(r[1]["w"] / r[1]["n"]))
        eligible = [r for r in rows if r[1]["n"] >= MIN_N and not r[0].startswith("referans")]
        winner = eligible[0][0] if eligible else None
        result[side] = {"winner": winner, "rows": {r[0]: r[1] for r in rows}}
        lines += [f"## {side} · kazanan: **{winner}**", "",
                  "| Aday | toplam n | toplam başarılı | " + " | ".join(LTF_FRAMES) + " |", "|---|---|---|" + "---|" * len(LTF_FRAMES)]
        for label, p in rows:
            cells = []
            for f in LTF_FRAMES:
                v = per_frame[f].get(f"{label}|{side}", {})
                cells.append(f"%{100 * v['worked'].mean():.0f} ({v['n']})" if v.get("n") else "–")
            mark = " ✔" if label == winner else ""
            lines.append(f"| {label}{mark} | {p['n']} | **%{100 * p['w'] / p['n']:.0f}** | " + " | ".join(cells) + " |")
        lines.append("")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps({"pooled": pooled, "sfp_1h": sfp_rows, "per_frame": {f: {k: summary(v) for k, v in r.items()} for f, r in per_frame.items()},
                                                       "result": result}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
