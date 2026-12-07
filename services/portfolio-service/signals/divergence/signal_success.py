r"""Signal success, no R (Aykut, 29 Nov 2026): did the signal work or fail?

  worked    = after the entry, price went X % the signal's way BEFORE any candle CLOSED beyond the signal's extreme (top for N.U, bottom
              for P.U); a wick beyond is allowed (the SFP logic). A candle that does both counts as failed.
  failed    = a close beyond the extreme came first.          undecided = neither within 100 candles.
  X per frame: 5m 1, 15m 1.5, 30m 2, 45m 2.5, 1h 3, 2h 4, 4h 5, 6h 6, 8h 7, 12h 8, 1d 10, 3d 15, 1w 20 % (1h and up = the turn margins).

Tests, each kept apart:
  1. "barbar" (the SERS41 RSI Divergence indicator: RSI pivots, the label 5 candles later; entry = the close of the label candle,
     extreme = the pivot's price) against Aykut's RSI rules (rule 1 against the previous candle, rule 2 two back with the lower frame's
     confirmation; entry = the candle's close, extreme = its high / low): (a) anywhere, (b) in the fib zone (the leg confirmed by the
     entry: 0.5 ... 0.886 on 5m ... 2h with 1h legs up to 1h, 0.34 ... 0.886 on 4h and up).
  2. SFP alone on the structure frames 1h ... 1w (the first time price goes beyond the leg's 1 in a window: a wick with the close inside,
     or one close outside and the next back inside; two closes outside = cancelled, no signal). Entry = that close; extreme = the SFP's.
  3. SFP + barbar (a barbar label whose pivot is one of the SFP's candles; entry = the later of the SFP close and the label close) and
     SFP + Aykut's RSI (the SFP's extreme candle diverges, on its frame or on any frame below down to 5m).
References: (1) candles of the same place that went beyond the previous candle without any divergence; (2)/(3) SFPs without one.
No look-ahead: legs only after confirmation, labels only at their candle's close, SFPs only at the re-entry close.

  .\venv\Scripts\python.exe -m signals.divergence.signal_success     -> signals/reports/sinyal-basarisi.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.data.candles import Candle
from signals.divergence.backtest1 import check, moment_of
from signals.divergence.backtest2 import closes, rule2_flags, windows
from signals.divergence.cascade import CONFIRM, FRAMES as CASCADE_FRAMES, rule1, rule2
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.turns import load
from signals.indicators.rsi_divergence import REGULAR_BEARISH, REGULAR_BULLISH, rsi_divergences

FRAMES = ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
X = {"5m": 1, "15m": 1.5, "30m": 2, "45m": 2.5, "1h": 3, "2h": 4, "4h": 5, "6h": 6, "8h": 7, "12h": 8, "1d": 10, "3d": 15, "1w": 20}
SFP_FRAMES = ("1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
ON_1H = ("5m", "15m", "30m", "45m", "1h")
LTF = ("5m", "15m", "30m", "45m", "1h", "2h")
LOWER = CONFIRM | {"45m": "15m", "2h": "1h"}
WINDOW = 100
SPLIT = 0.7
REPORT = Path(__file__).resolve().parents[1] / "reports" / "sinyal-basarisi"


def verdict(D: pd.DataFrame, entry: np.ndarray, extreme: np.ndarray, side: int, x: float) -> dict:
    """side SHORT (-1) for N.U, LONG (+1) for P.U. Signals whose entry close is already beyond the extreme are 'invalid'."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    entry, extreme = np.asarray(entry, dtype=int), np.asarray(extreme, dtype=float)
    inside = (c[entry] <= extreme) if side == SHORT else (c[entry] >= extreme)
    room = entry + WINDOW < len(D)
    invalid = int((~inside & room).sum())
    keep = inside & room
    e, ext = entry[keep], extreme[keep]
    if len(e) == 0:
        return {"n": 0, "invalid": invalid}
    px = c[e]
    wh, wl, wc = (sliding_window_view(a, WINDOW)[e + 1] for a in (h, l, c))
    if side == SHORT:
        target, broke = wl <= (px * (1 - x / 100))[:, None], wc > ext[:, None]
    else:
        target, broke = wh >= (px * (1 + x / 100))[:, None], wc < ext[:, None]
    t = np.where(target.any(axis=1), target.argmax(axis=1), WINDOW)
    b = np.where(broke.any(axis=1), broke.argmax(axis=1), WINDOW)
    worked = t < b
    failed = (b <= t) & (b < WINDOW)
    return {"n": int(len(e)), "invalid": invalid, "entry": e, "worked": worked, "failed": failed}


def rates(v: dict, cut: int | None = None) -> dict:
    if not v.get("n"):
        return {"n": 0, "invalid": v.get("invalid", 0)}
    w, f = v["worked"], v["failed"]
    out = {"n": v["n"], "invalid": v["invalid"], "worked": round(float(w.mean()), 3), "failed": round(float(f.mean()), 3),
           "undecided": round(float((~w & ~f).mean()), 3)}
    if cut is not None:
        early = v["entry"] < cut
        if early.any() and (~early).any():
            out["early"] = round(float(w[early].mean()), 3)
            out["late"] = round(float(w[~early].mean()), 3)
    return out


def first_per_leg(idx: np.ndarray, leg: np.ndarray) -> np.ndarray:
    """The first signal of each leg window."""
    if len(idx) == 0:
        return idx
    order = np.argsort(idx, kind="stable")
    idx, leg = idx[order], leg[order]
    first = np.r_[True, leg[1:] != leg[:-1]]
    return idx[first]


def wait(D: pd.DataFrame, idx: np.ndarray, extreme: np.ndarray, side: int, n: int, strict: bool) -> tuple[np.ndarray, np.ndarray]:
    """Enter n candles after the signal candle (at the close of candle idx + n) only if the top (bottom) held: strict = none of the n
    candles CLOSED beyond it; not strict = only the entry close is checked (exactly how a barbar label is treated: invalid if the
    entry close is beyond the pivot's price)."""
    c = D["close"].to_numpy()
    ok = idx + n < len(D)
    idx, extreme = idx[ok], extreme[ok]
    if strict:
        closes_after = np.stack([c[idx + k] for k in range(1, n + 1)], axis=1)
        held = (closes_after <= extreme[:, None]).all(axis=1) if side == SHORT else (closes_after >= extreme[:, None]).all(axis=1)
    else:
        held = np.ones(len(idx), dtype=bool)          # verdict() drops the entries already beyond the extreme
    return idx[held] + n, extreme[held]


def test_divergences(f: str, frames: dict) -> dict:
    T = frames[f]
    struct = "1h" if f in ON_1H else f
    S = frames[struct]
    edge = 0.5 if f in LTF else 0.34
    ws = [w for w in windows(S, struct)]
    ct = closes(T)
    h, l = T["high"].to_numpy(), T["low"].to_numpy()
    cut = int(len(T) * SPLIT)
    lower = frames[LOWER[f]] if f in LOWER else None
    candles = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume) for t, r in T.iterrows()]
    barbar = [d for d in rsi_divergences(candles) if d.kind in (REGULAR_BULLISH, REGULAR_BEARISH)]
    res = {}
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
        ext_of = h if side == SHORT else l
        # leg window of every candle (by its close) and whether its extreme is in the zone
        leg_id = np.full(len(T), -1)
        in_zone = np.zeros(len(T), dtype=bool)
        for n, w in enumerate(ws):
            if w["side"] != side:
                continue
            j0, j1 = ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right")
            span = np.arange(j0, j1)
            leg_id[span] = n
            r = (ext_of[span] - w["zero"]) / (w["one"] - w["zero"])
            in_zone[span] = (r >= edge) & (r <= 0.886)
        # Aykut's RSI rules
        cand = np.flatnonzero(new)
        cand = cand[cand >= 3]
        rsi1 = divergences(T, side, "RSI")[cand]
        rsi2 = rule2_flags(T, side, "rsi", lower, cand[~rsi1])
        ours = np.zeros(len(cand), dtype=bool)
        ours[rsi1] = True
        ours[np.flatnonzero(~rsi1)[rsi2]] = True
        any_div = ours | divergences(T, side, "CVD")[cand]
        sig, ref = cand[ours], cand[~any_div]
        # barbar
        kind = REGULAR_BEARISH if side == SHORT else REGULAR_BULLISH
        bb = [d for d in barbar if d.kind == kind]
        b_e = np.array([d.confirmed_at for d in bb], dtype=int)
        b_x = np.array([d.price for d in bb], dtype=float)
        b_zone = np.array([(leg_id[e] >= 0 and edge <= (p - ws[leg_id[e]]["zero"]) / (ws[leg_id[e]]["one"] - ws[leg_id[e]]["zero"]) <= 0.886)
                           for e, p in zip(b_e, b_x)], dtype=bool) if len(bb) else np.zeros(0, dtype=bool)
        groups = {
            "barbar (her yerde)": (b_e, b_x),
            "bizim RSI (her yerde)": (sig, ext_of[sig]),
            "referans: uyumsuzluksuz yeni tepe/dip (her yerde)": (ref, ext_of[ref]),
            "barbar + fib": (b_e[b_zone], b_x[b_zone]),
            "bizim RSI + fib": (sig[in_zone[sig]], ext_of[sig[in_zone[sig]]]),
            "bizim RSI + fib (bacak başına ilk sinyal)": (first_per_leg(sig[in_zone[sig]], leg_id[sig[in_zone[sig]]]),) * 1,
            "referans: uyumsuzluksuz, fib bölgesinde": (ref[in_zone[ref]], ext_of[ref[in_zone[ref]]]),
        }
        g = groups["bizim RSI + fib (bacak başına ilk sinyal)"][0]
        groups["bizim RSI + fib (bacak başına ilk sinyal)"] = (g, ext_of[g])
        # waiting like the barbar label does (Aykut, 29 Nov): 5 candles strict, 5 candles as barbar, 2 candles strict
        zs = sig[in_zone[sig]]
        first = first_per_leg(zs, leg_id[zs])
        groups |= {
            "bizim RSI + 5 mum bekleme (sıkı)": wait(T, sig, ext_of[sig], side, 5, True),
            "bizim RSI + 5 mum bekleme (barbar gibi)": wait(T, sig, ext_of[sig], side, 5, False),
            "bizim RSI + 2 mum bekleme (sıkı)": wait(T, sig, ext_of[sig], side, 2, True),
            "bizim RSI + fib + 5 mum bekleme (sıkı)": wait(T, zs, ext_of[zs], side, 5, True),
            "bizim RSI + fib + ilk sinyal + 5 mum bekleme (sıkı)": wait(T, first, ext_of[first], side, 5, True),
        }
        for label, (e, x) in groups.items():
            res[f"{name}|{label}"] = rates(verdict(T, e, x, side, X[f]), cut)
    return res


def cascade_of(frames: dict, s: str, moment: pd.Timestamp, side: int) -> dict:
    """The cascade from the SFP's frame down to 5m. 2h is not in the cascade list: its own candle (rule 1 / rule 2 confirmed on 1h),
    then 1h down to 5m."""
    if s in CASCADE_FRAMES:
        return check(frames, s, moment, side)
    D = frames[s]
    c = D.index.searchsorted(moment, side="right") - 1
    own = {ind: bool(rule1(D, c, side, ind) or rule2(D, c, side, ind, frames[LOWER[s]])) for ind in ("rsi", "cvd")}
    return {s: own} | check(frames, "1h", moment, side)


def test_sfp(s: str, frames: dict) -> dict:
    S = frames[s]
    five = frames["5m"]
    ct = closes(S)
    h, l, c = S["high"].to_numpy(), S["low"].to_numpy(), S["close"].to_numpy()
    cut = int(len(S) * SPLIT)
    candles = [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume) for t, r in S.iterrows()]
    barbar = [d for d in rsi_divergences(candles) if d.kind in (REGULAR_BULLISH, REGULAR_BEARISH)]
    res, counts = {}, {}
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        kind = REGULAR_BEARISH if side == SHORT else REGULAR_BULLISH
        by_pivot = {d.pivot_index: d for d in barbar if d.kind == kind}
        rows, cancelled = [], 0
        for w in windows(S, s):
            if w["side"] != side:
                continue
            j0, j1 = ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right")
            one = w["one"]
            beyond = (lambda j: h[j] > one) if side == SHORT else (lambda j: l[j] < one)
            outside = (lambda j: c[j] > one) if side == SHORT else (lambda j: c[j] < one)
            k = next((j for j in range(j0, min(j1, len(S) - 1)) if beyond(j)), None)
            if k is None:
                continue
            if not outside(k):
                cands, e = [k], k
            elif not outside(k + 1):
                cands, e = [k, k + 1], k + 1
            else:
                cancelled += 1
                continue
            t = max(cands, key=lambda j: h[j]) if side == SHORT else min(cands, key=lambda j: l[j])
            ext = h[t] if side == SHORT else l[t]
            m = moment_of(S, five, t, side == SHORT)
            div = cascade_of(frames, s, m, side) if m is not None else {}
            ours_rsi = any(v["rsi"] for v in div.values())
            bb = next((by_pivot[j] for j in cands if j in by_pivot), None)
            rows.append({"e": e, "ext": ext, "ours": ours_rsi, "barbar": bb})
        counts[name] = {"sfp": len(rows), "iptal": cancelled}
        if not rows:
            continue
        E = np.array([r["e"] for r in rows]); A = np.array([r["ext"] for r in rows])
        O = np.array([r["ours"] for r in rows])
        B_e = np.array([max(r["e"], r["barbar"].confirmed_at) for r in rows if r["barbar"]], dtype=int)
        B_x = np.array([r["ext"] for r in rows if r["barbar"]], dtype=float)
        groups = {"SFP tek başına (hepsi)": (E, A), "SFP + bizim RSI (bu dilimde veya altında)": (E[O], A[O]),
                  "SFP, bizim RSI yok": (E[~O], A[~O]), "SFP + barbar (etiketten sonra giriş)": (B_e, B_x)}
        for label, (e, x) in groups.items():
            res[f"{name}|{label}"] = rates(verdict(S, e, x, side, X[s]), cut)
    return res, counts


def compare_page(div_res: dict) -> None:
    """One table per side: barbar against our RSI with and without the wait, the success rate and n per frame."""
    cols = [("barbar (her yerde)", "barbar"), ("bizim RSI (her yerde)", "bizim, beklemesiz"),
            ("bizim RSI + 5 mum bekleme (sıkı)", "bizim, 5 mum sıkı"), ("bizim RSI + 5 mum bekleme (barbar gibi)", "bizim, 5 mum barbar gibi"),
            ("bizim RSI + 2 mum bekleme (sıkı)", "bizim, 2 mum sıkı"), ("referans: uyumsuzluksuz yeni tepe/dip (her yerde)", "referans"),
            ("barbar + fib", "barbar + fib"), ("bizim RSI + fib + 5 mum bekleme (sıkı)", "bizim + fib, 5 mum sıkı"),
            ("bizim RSI + fib + ilk sinyal + 5 mum bekleme (sıkı)", "bizim + fib, ilk sinyal, 5 mum sıkı")]
    lines = ["# Barbar ↔ bizim RSI, bekleme şartıyla", "",
             "Hücre: başarılı % (n). Başarılı = girişten X % dönüş, sinyalin tepesi (dibi) dışında kapanıştan önce. "
             "5 mum sıkı: sinyalden sonraki 5 mumun hiçbiri tepenin dışında kapanmadı, giriş 5. mumun kapanışı. "
             "5 mum barbar gibi: yalnız girişte içeride (barbarın geçersiz sayımı). İlk %70 / son %30 ve başarısız oranları JSON'da.", ""]
    for side in ("N.U", "P.U"):
        lines += [f"## {side}", "", "| Dilim | X | " + " | ".join(c[1] for c in cols) + " |", "|" + "---|" * (len(cols) + 2)]
        for f, r in div_res.items():
            cells = []
            for key, _ in cols:
                d = r.get(f"{side}|{key}", {})
                cells.append(f"%{100 * d['worked']:.0f} ({d['n']})" if d.get("n") else "–")
            lines.append(f"| {f} | %{X[f]:g} | " + " | ".join(cells) + " |")
        lines.append("")
    path = REPORT.with_name("sinyal-basarisi-bekleme.md")
    path.write_text("\n".join(lines), encoding="utf-8")
    print(path)


def row(label: str, d: dict) -> str:
    if not d.get("n"):
        return f"| {label} | 0 | – | – | – | – | {d.get('invalid', 0)} |"
    sp = f"%{100 * d['early']:.0f} / %{100 * d['late']:.0f}" if "early" in d else "–"
    return (f"| {label} | {d['n']} | **%{100 * d['worked']:.0f}** | %{100 * d['failed']:.0f} | %{100 * d['undecided']:.0f} | {sp} | {d['invalid']} |")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(FRAMES) | set(CASCADE_FRAMES)}
    div_res, sfp_res, sfp_counts = {}, {}, {}
    for f in FRAMES:
        div_res[f] = test_divergences(f, frames)
        print("  uyumsuzluk", f, flush=True)
    if "bekleme" in sys.argv:          # only the divergence part, with the waiting variants; the SFP part is kept from the last run
        old = json.loads(REPORT.with_suffix(".json").read_text(encoding="utf-8"))
        sfp_res, sfp_counts = old["sfp"], old["sfp_counts"]
        compare_page(div_res)
    else:
        for s in SFP_FRAMES:
            sfp_res[s], sfp_counts[s] = test_sfp(s, frames)
            print("  SFP", s, flush=True)
    head = ["| Sinyal | n | başarılı | başarısız | belirsiz | başarılı: ilk %70 / son %30 | geçersiz (girişte tepe zaten kapanışla geçilmiş) |",
            "|---|---|---|---|---|---|---|"]
    lines = ["# Sinyal başarısı (R yok)", "",
             "Başarılı = girişten X % dönüş, sinyalin tepesi (dibi) dışında KAPANIŞ gelmeden önce (fitil serbest; aynı mumda ikisi = başarısız). "
             "Başarısız = önce o kapanış. Belirsiz = 100 mumda ikisi de yok. X: 5m %1, 15m %1,5, 30m %2, 45m %2,5, 1h %3, 2h %4, 4h %5, 6h %6, 8h %7, 12h %8, "
             "1d %10, 3d %15, 1w %20. BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026; yalnız sinyal anında bilinen veri.", "",
             "## 1. Barbar ↔ bizim RSI kuralları", ""]
    for f in FRAMES:
        for name in ("N.U", "P.U"):
            lines += [f"### {f} {name} (X = %{X[f]})", ""] + head
            for k, d in div_res[f].items():
                if k.startswith(name + "|"):
                    lines.append(row(k.split("|", 1)[1], d))
            lines.append("")
    lines += ["## 2–3. SFP tek başına, SFP + bizim RSI, SFP + barbar", ""]
    for s in SFP_FRAMES:
        for name in ("N.U", "P.U"):
            cn = sfp_counts[s].get(name, {})
            lines += [f"### SFP {s} {name} (X = %{X[s]}; SFP {cn.get('sfp', 0)}, iptal {cn.get('iptal', 0)})", ""] + head
            for k, d in sfp_res[s].items():
                if k.startswith(name + "|"):
                    lines.append(row(k.split("|", 1)[1], d))
            lines.append("")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps({"divergence": div_res, "sfp": sfp_res, "sfp_counts": sfp_counts},
                                                      ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
