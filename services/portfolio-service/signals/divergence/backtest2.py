r"""Backtest 2 (Aykut, 28 Nov 2026; DIVERGENCE_PLAN.md): every RSI / CVD divergence in the re-short / re-long zone or at an SFP, and
what price did after it. Only what was known at the signal's close is used (no look-ahead):
  - the fib leg (previous top = 1, bottom = 0 for a N.U) is used only after its last end was CONFIRMED (zigzag_confirmed), and only
    until the next turning point is confirmed;
  - the divergence is read at the signal candle's close (rule 1 previous candle; rule 2 two back when the indicator turned there,
    confirmed inside the candle on the next frame down; on 5m on its own);
  - an SFP is known only when the candle after the close outside closes back inside (or, for a wick, at that candle's close);
    the entry is that close.

  .\venv\Scripts\python.exe -m signals.divergence.backtest2      -> signals/reports/backtest2-uyumsuzluk.md + .json

Zone signals: trigger frames 5m 15m 30m 1h on the 1h legs (zone 0.5 ... 0.886); 4h 6h 8h 12h 1d 3d 1w on their own legs
(0.34 ... 0.886). The trigger candle's high (low) is in the zone and the candle diverges. Reference: the same zone candles that made
a higher high (lower low) than the previous candle but had no divergence.
SFP signals: on the structure frame (1h ... 1w), the first time price goes beyond the leg's 1 inside the window: a wick beyond with
the close inside (SFP, wick) or one close outside and the next back inside (SFP, close); two closes outside = cancelled, no trade.
The divergence at the SFP's extreme is looked for on the frame itself and on every frame below down to 5m.
Measured on the signal's frame over the next 100 candles, from the entry (the signal close), the anchor being the signal's top
(bottom): for stop rooms beyond the anchor, stopped or not and the largest move from the entry before the stop; the SFP excursion
(how far beyond the anchor before the best point); re-entry (the stop candle is itself a divergence). Nothing is chosen by hand.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.divergence.backtest1 import check, moment_of
from signals.divergence.cascade import CONFIRM, FRAMES
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.swings import TURN, zigzag_confirmed
from signals.divergence.turns import load
from signals.divergence.two_back import confirm

WINDOW = 100
ROOMS = (0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0)
REACH = (1, 2, 3, 5, 10)
ZONE_LTF = ("5m", "15m", "30m", "1h")          # on the 1h legs
ZONE_HTF = ("4h", "6h", "8h", "12h", "1d", "3d", "1w")          # on their own legs
SFP_FRAMES = ("1h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
EDGE_LTF, EDGE_HTF, TOP = 0.5, 0.34, 0.886
SPLIT = 0.7          # first 70 % / last 30 % of the data, to see whether a result holds in both
REPORT = Path(__file__).resolve().parents[1] / "reports" / "backtest2-uyumsuzluk"


def closes(D: pd.DataFrame) -> pd.DatetimeIndex:
    """When each candle closes (the next one's open; the last one by the usual step)."""
    return D.index[1:].append(pd.DatetimeIndex([D.index[-1] + (D.index[-1] - D.index[-2])]))


def windows(S: pd.DataFrame, frame: str) -> list[dict]:
    """The legs of the structure frame and when each may be used: from the close of the candle that confirmed the leg's last end
    to the close of the candle that confirmed the next turning point. side = N.U after a bottom (re-short), P.U after a top."""
    hi, lo = S["high"].to_numpy(), S["low"].to_numpy()
    pts = zigzag_confirmed(hi, lo, TURN[frame])
    cl = closes(S)
    out = []
    for n in range(1, len(pts)):
        (a, ka, _), (b, kb, cb) = pts[n - 1], pts[n]
        start = cl[cb]
        stop = cl[pts[n + 1][2]] if n + 1 < len(pts) else cl[-1]
        if kb == -1:          # bottom b after top a: price comes back up -> re-short
            out.append({"side": SHORT, "one": hi[a], "zero": lo[b], "start": start, "stop": stop})
        else:
            out.append({"side": LONG, "one": lo[a], "zero": hi[b], "start": start, "stop": stop})
    return out


def rule2_flags(D: pd.DataFrame, side: int, ind: str, lower: pd.DataFrame | None, idx: np.ndarray) -> np.ndarray:
    """Rule 2 for the candles idx: price beyond both previous candles, the indicator turned two back, the candle not beyond the
    previous one's indicator but beyond the one two back; confirmed inside the candle on `lower` (5m: no confirmation)."""
    h, l, v = D["high"].to_numpy(), D["low"].to_numpy(), D[ind].to_numpy()
    out = np.zeros(len(idx), dtype=bool)
    for n, c in enumerate(idx):
        if c < 3:
            continue
        if side == SHORT:
            ok = h[c] > h[c - 1] and h[c] > h[c - 2] and v[c] < v[c - 2] and v[c] >= v[c - 1] and v[c - 2] >= v[c - 3]
        else:
            ok = l[c] < l[c - 1] and l[c] < l[c - 2] and v[c] > v[c - 2] and v[c] <= v[c - 1] and v[c - 2] <= v[c - 3]
        if ok and lower is not None:
            cf = confirm(D, lower, int(c), side, ind)
            ok = bool(cf and cf["ok"])
        out[n] = ok
    return out


def outcomes(D: pd.DataFrame, entry: np.ndarray, anchor: np.ndarray, side: int, again: np.ndarray) -> dict[str, np.ndarray]:
    """From the close of candle `entry`, over the next WINDOW candles of D. `anchor` = the signal's top (bottom); `again` = boolean
    per candle of D, a divergence of the same side (for the re-entry count)."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    ok = entry + WINDOW < len(D)
    entry, anchor = entry[ok], anchor[ok]
    if len(entry) == 0:
        return {"n": 0}
    px = c[entry]
    wh, wl = sliding_window_view(h, WINDOW)[entry + 1], sliding_window_view(l, WINDOW)[entry + 1]
    if side == SHORT:
        beyond, fav, gap = (wh / anchor[:, None] - 1) * 100, (1 - wl / px[:, None]) * 100, (anchor / px - 1) * 100
    else:
        beyond, fav, gap = (1 - wl / anchor[:, None]) * 100, (wh / px[:, None] - 1) * 100, (1 - anchor / px) * 100
    best = fav.argmax(axis=1)
    run_beyond = np.maximum.accumulate(beyond, axis=1)
    run_fav = np.maximum.accumulate(fav, axis=1)
    rows = np.arange(len(entry))
    out = {"n": len(entry), "entry": entry, "gap": gap, "mfe100": fav.max(axis=1), "sfp": np.maximum(run_beyond[rows, best], 0)}
    for r in ROOMS:
        hit = beyond >= r
        stopped = hit.any(axis=1)
        k = np.where(stopped, hit.argmax(axis=1), WINDOW)
        before = np.where(k > 0, run_fav[rows, np.maximum(k - 1, 0)], 0.0)
        stop_bar = entry + 1 + np.minimum(k, WINDOW - 1)
        out[f"stopped_{r}"] = stopped
        out[f"mfe_{r}"] = np.maximum(before, 0)
        out[f"again_{r}"] = stopped & again[stop_bar]
    return out


def describe(o: dict) -> dict:
    if not o or o.get("n", 0) == 0:
        return {"n": 0}
    q = lambda v, p: round(float(np.percentile(v, p)), 3)          # noqa: E731
    d = {"n": int(o["n"]), "gap_p50": q(o["gap"], 50), "sfp_p50": q(o["sfp"], 50), "sfp_p75": q(o["sfp"], 75), "sfp_p90": q(o["sfp"], 90),
         "mfe100_p50": q(o["mfe100"], 50), "rooms": {}}
    for r in ROOMS:
        st, mfe = o[f"stopped_{r}"], o[f"mfe_{r}"]
        d["rooms"][str(r)] = {"stop": round(float(st.mean()), 3), "mfe_p50": q(mfe, 50),
                              **{f"reach_{t}": round(float((mfe >= t).mean()), 3) for t in REACH},
                              "again": round(float(o[f"again_{r}"].sum() / max(st.sum(), 1)), 3)}
    return d


def split(o: dict, D: pd.DataFrame) -> dict:
    """The same description for the first 70 % and the last 30 % of the data."""
    if not o or o.get("n", 0) == 0:
        return {}
    cut = int(len(D) * SPLIT)
    early = o["entry"] < cut
    part = lambda m: {k: (v[m] if isinstance(v, np.ndarray) else v) for k, v in o.items()} | {"n": int(m.sum())}          # noqa: E731
    return {"ilk70": describe(part(early)), "son30": describe(part(~early))}


def zone_signals(frames: dict, trig: str, struct: str, edge: float) -> dict:
    T, S = frames[trig], frames[struct]
    lower = frames[CONFIRM[trig]] if trig in CONFIRM else None
    ct = closes(T)
    h, l = T["high"].to_numpy(), T["low"].to_numpy()
    res = {}
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        r1 = {ind: divergences(T, side, ind) for ind in ("RSI", "CVD")}
        new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
        cand = []
        for w in windows(S, struct):
            if w["side"] != side:
                continue
            # the trigger candles that CLOSE after the leg was confirmed and not after the next point was
            j0, j1 = ct.searchsorted(w["start"]), ct.searchsorted(w["stop"], side="right")
            if j1 <= j0:
                continue
            span = np.arange(j0, j1)
            ext = h[span] if side == SHORT else l[span]
            ratio = (ext - w["zero"]) / (w["one"] - w["zero"])
            cand.append(span[(ratio >= edge) & (ratio <= TOP)])
        idx = np.unique(np.concatenate(cand)) if cand else np.empty(0, dtype=int)
        idx = idx[new[idx]]          # the candle went beyond the previous one (needed by every divergence and by the reference)
        if len(idx) == 0:
            continue
        rsi2 = rule2_flags(T, side, "rsi", lower, idx)
        cvd2 = rule2_flags(T, side, "cvd", lower, idx)
        rsi = r1["RSI"][idx] | rsi2
        cvd = r1["CVD"][idx] | cvd2
        anchor = h[idx] if side == SHORT else l[idx]
        again = r1["RSI"] | r1["CVD"]
        groups = {"RSI": rsi & ~cvd, "CVD": cvd & ~rsi, "RSI+CVD": rsi & cvd, "uyumsuzluk yok (referans)": ~rsi & ~cvd,
                  "1. kural (RSI veya CVD)": r1["RSI"][idx] | r1["CVD"][idx], "yalnız 2. kural": (rsi2 | cvd2) & ~(r1["RSI"][idx] | r1["CVD"][idx])}
        for g, m in groups.items():
            o = outcomes(T, idx[m], anchor[m], side, again)
            res[f"{trig}|{name}|{g}"] = describe(o) | {"bolum": split(o, T)}
    return res


def sfp_signals(frames: dict, struct: str) -> dict:
    S = frames[struct]
    five = frames["5m"]
    ct = closes(S)
    h, l, c = S["high"].to_numpy(), S["low"].to_numpy(), S["close"].to_numpy()
    res, counts = {}, {}
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        r1 = divergences(S, side, "RSI") | divergences(S, side, "CVD")
        ev = []
        cancelled = 0
        for w in windows(S, struct):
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
                t, e, kind = k, k, "fitil"
            elif not outside(k + 1):
                t = (k if h[k] >= h[k + 1] else k + 1) if side == SHORT else (k if l[k] <= l[k + 1] else k + 1)
                e, kind = k + 1, "kapanış"
            else:
                cancelled += 1
                continue
            m = moment_of(S, five, t, side == SHORT)
            if m is None:
                continue
            cas = check(frames, struct, m, side)
            own = cas.get(struct, {})
            own_div = bool(own.get("rsi") or own.get("cvd"))
            ltf_div = any(v["rsi"] or v["cvd"] for f, v in cas.items() if f != struct)
            ev.append((e, h[t] if side == SHORT else l[t], kind, own_div, ltf_div))
        counts[f"{struct}|{name}"] = {"sfp": len(ev), "iptal": cancelled}
        if not ev:
            continue
        E = np.array([x[0] for x in ev]); A = np.array([x[1] for x in ev])
        kind = np.array([x[2] for x in ev]); own = np.array([x[3] for x in ev]); ltf = np.array([x[4] for x in ev])
        groups = {f"{struct}'de uyumsuzluk": own, f"yalnız alt dilimde": ~own & ltf, "hiç uyumsuzluk yok (referans)": ~own & ~ltf,
                  "fitil SFP (hepsi)": kind == "fitil", "kapanışlı SFP (hepsi)": kind == "kapanış"}
        for g, m in groups.items():
            o = outcomes(S, E[m], A[m], side, r1)
            res[f"SFP {struct}|{name}|{g}"] = describe(o) | {"bolum": split(o, S)}
    return res, counts


def table(res: dict, keys: list[str], room: str) -> list[str]:
    out = [f"| Sinyal | n | tepe–giriş % | SFP % p50 / p90 | 100 mumda en çok % (medyan) | stop (+%{room}) | stoptan önce en çok % (medyan) | ≥%2 | ≥%3 | ≥%5 | stop mumunda yeniden uyumsuzluk | ilk %70 / son %30: ≥%3 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in keys:
        d = res.get(k, {})
        if not d.get("n"):
            continue
        x = d["rooms"][room]
        b = d.get("bolum", {})
        e3 = b.get("ilk70", {}).get("rooms", {}).get(room, {}).get("reach_3")
        l3 = b.get("son30", {}).get("rooms", {}).get(room, {}).get("reach_3")
        sp = f"%{100 * e3:.0f} / %{100 * l3:.0f}" if e3 is not None and l3 is not None else "–"
        out.append(f"| {k.split('|', 1)[1]} | {d['n']} | {d['gap_p50']:.2f} | {d['sfp_p50']:.2f} / {d['sfp_p90']:.2f} | {d['mfe100_p50']:.2f} | "
                   f"%{100 * x['stop']:.0f} | {x['mfe_p50']:.2f} | %{100 * x['reach_2']:.0f} | %{100 * x['reach_3']:.0f} | %{100 * x['reach_5']:.0f} | "
                   f"%{100 * x['again']:.0f} | {sp} |")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in FRAMES}
    res, counts = {}, {}
    for trig in ZONE_LTF:
        res |= zone_signals(frames, trig, "1h", EDGE_LTF)
        print("  bölge", trig, "bitti", flush=True)
    for trig in ZONE_HTF:
        res |= zone_signals(frames, trig, trig, EDGE_HTF)
        print("  bölge", trig, "bitti", flush=True)
    for s in SFP_FRAMES:
        r, cn = sfp_signals(frames, s)
        res |= r
        counts |= cn
        print("  SFP", s, "bitti", flush=True)
    room_of = {"5m": "0.5", "15m": "0.5", "30m": "1.0", "1h": "1.0", "4h": "2.0", "6h": "2.0", "8h": "2.0", "12h": "3.0", "1d": "3.0", "3d": "5.0", "1w": "5.0"}
    lines = ["# Backtest 2: fib bölgesinde ve SFP'de her uyumsuzluk, sonrası", "",
             "Veri BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026. Yalnız sinyal anında bilinen veri: fib bacağı ancak son ucu onaylandıktan sonra, "
             "SFP ancak içeri dönen mum kapanınca. Giriş = sinyal mumunun kapanışı. Ölçüm sinyalin diliminde, sonraki 100 mumda; çapa = sinyalin tepesi (dibi). "
             "Stop = çapanın % kadar ötesi (tabloda dilime göre bir pay; JSON'da 0 – %5 hepsi). 'stoptan önce en çok %' = stop olmadan önce girişten gidilen en uzak nokta. "
             "Referans satırları: aynı bölgede, uyumsuzluğu olmayan mumlar / SFP'ler.", ""]
    for trig in ZONE_LTF + ZONE_HTF:
        for name in ("N.U", "P.U"):
            keys = [k for k in res if k.startswith(f"{trig}|{name}|")]
            if keys:
                lines += [f"## Bölge · {trig} {name} (stop payı %{room_of[trig]})", ""] + table(res, keys, room_of[trig]) + [""]
    for s in SFP_FRAMES:
        for name in ("N.U", "P.U"):
            keys = [k for k in res if k.startswith(f"SFP {s}|{name}|")]
            cn = counts.get(f"{s}|{name}", {})
            if keys:
                lines += [f"## SFP · {s} {name} (SFP {cn.get('sfp', 0)}, iptal {cn.get('iptal', 0)}; stop payı %{room_of[s]})", ""] + table(res, keys, room_of[s]) + [""]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps({"results": res, "sfp_counts": counts}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
