r"""The engine's trigger, version 2 (Aykut, 29 Nov 2026): two fixes over v1 (fib 1h + first of the leg + 5-candle wait).

  1. Fib on three legs: the signal candle's high (low) in the zone of the confirmed 1h leg (0.5 ... 0.886) OR of the 4h leg or the 1d leg
     (0.34 ... 0.886); OR an SFP at a leg's end: beyond its 1 (the previous top / bottom) and back inside at the entry close.
  2. No "first of the leg": one trade at a time per frame and side; when it is decided (target or a close beyond the top), the next signal
     may be taken, the deciding candle included (re-entry after a stop).
Divergence, the 5-candle strict wait and the success test are those of v1 (signal_success): worked = X % from the entry before a close
beyond the signal's top (X: 5m 1, 15m 1.5, 30m 2, 45m 2.5, 1h 3 %). Legs are used only once confirmed (no look-ahead).
Reported: the success rate (3 years and the last year) and how many real tops / bottoms (1h ... 1w, backtest 1) the trigger caught.

  .\venv\Scripts\python.exe -m signals.divergence.trigger_v2     -> signals/reports/tetik-v2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.divergence.backtest1 import moment_of
from signals.divergence.backtest2 import closes, rule2_flags, windows
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import LOWER, WINDOW, X
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import load

LTF_FRAMES = ("5m", "15m", "30m", "45m", "1h")
LEGS = {"1h": 0.5, "4h": 0.34, "1d": 0.34}          # structure frame -> the zone's lower edge
TURN_FRAMES = ("1h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
LAST_YEAR = pd.Timestamp("2025-11-27", tz="UTC")
WAIT = 5
REPORT = Path(__file__).resolve().parents[1] / "reports" / "tetik-v2.md"


def leg_arrays(T: pd.DataFrame, S: pd.DataFrame, s: str, side: int) -> tuple[np.ndarray, np.ndarray]:
    """The confirmed leg (1, 0) in use at each candle's close of T, NaN where none."""
    ct = closes(T)
    one, zero = np.full(len(T), np.nan), np.full(len(T), np.nan)
    ws = windows(S, s)
    for n, w in enumerate(ws):
        if w["side"] != side:
            continue
        # the last leg has no next turning point yet: it stays in use up to the newest candle of T, not only to the last closed
        # candle of S (12 Dec 2026: live, the 15m candles between two 4h closes were in no window, so M2 fills there were never
        # seen in time and H / HL read "no 4h leg"; the replay on past data is unchanged, its windows end at the next turning point)
        end = len(T) if n == len(ws) - 1 else ct.searchsorted(w["stop"], side="right")
        span = slice(ct.searchsorted(w["start"]), end)
        one[span], zero[span] = w["one"], w["zero"]
    return one, zero


def outcomes(T: pd.DataFrame, entry: np.ndarray, ext: np.ndarray, side: int, x: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """worked, failed, and the deciding candle (entry + WINDOW when undecided)."""
    h, l, c = T["high"].to_numpy(), T["low"].to_numpy(), T["close"].to_numpy()
    px = c[entry]
    wh, wl, wc = (sliding_window_view(a, WINDOW)[entry + 1] for a in (h, l, c))
    if side == SHORT:
        tgt, brk = wl <= (px * (1 - x / 100))[:, None], wc > ext[:, None]
    else:
        tgt, brk = wh >= (px * (1 + x / 100))[:, None], wc < ext[:, None]
    t = np.where(tgt.any(axis=1), tgt.argmax(axis=1), WINDOW)
    b = np.where(brk.any(axis=1), brk.argmax(axis=1), WINDOW)
    worked = t < b
    failed = (b <= t) & (b < WINDOW)
    decided = entry + 1 + np.minimum(t, b)
    return worked, failed, np.where(worked | failed, decided, entry + WINDOW)


def signals(f: str, frames: dict, side: int, keep=None) -> dict:
    """keep(T, entry_index_array) -> bool array: a filter applied BEFORE the one-trade-at-a-time selection (a filtered signal is never
    taken, so it does not block the next one). The part before the filter is computed once per frame and side (it does not depend on it)."""
    T = frames[f]
    key = (f, side, id(frames))
    if key not in _PREPARED:
        _PREPARED[key] = _prepare(f, frames, side)
    cand, entry, ext, where = _PREPARED[key]
    if keep is not None and len(cand):
        m = keep(T, entry)
        cand, entry, ext = cand[m], entry[m], ext[m]
        where = {k: v[m] for k, v in where.items()}
    worked, failed, decided = outcomes(T, entry, ext, side, X[f])
    # one trade at a time: take a signal only once the previous trade is decided (re-entry on the deciding candle allowed)
    take = np.zeros(len(cand), dtype=bool)
    busy = -1
    for n in range(len(cand)):
        if cand[n] >= busy:
            take[n] = True
            busy = decided[n]
    return {"signal": cand[take], "entry": entry[take], "worked": worked[take], "failed": failed[take],
            "where": {k: v[take] for k, v in where.items()}, "time": T.index[entry[take]]}


_PREPARED: dict = {}


def _prepare(f: str, frames: dict, side: int):
    T = frames[f]
    h, l, c = T["high"].to_numpy(), T["low"].to_numpy(), T["close"].to_numpy()
    ext_of = h if side == SHORT else l
    lower = frames[LOWER[f]] if f in LOWER else None
    new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
    cand = np.flatnonzero(new)
    cand = cand[(cand >= 3) & (cand + WAIT + WINDOW < len(T))]
    div = np.zeros(len(cand), dtype=bool)
    for ind, col in (("RSI", "rsi"), ("CVD", "cvd")):
        r1 = divergences(T, side, ind)[cand]
        r2 = np.zeros(len(cand), dtype=bool)
        r2[~r1] = rule2_flags(T, side, col, lower, cand[~r1])
        div |= r1 | r2
    cand = cand[div]
    entry = cand + WAIT
    where = {}
    for s, edge in LEGS.items():
        one, zero = leg_arrays(T, frames[s], s, side)
        o, z = one[cand], zero[cand]
        r = (ext_of[cand] - z) / (o - z)
        back_in = (c[entry] < o) if side == SHORT else (c[entry] > o)
        where[f"bölge {s}"] = np.nan_to_num((r >= edge) & (r <= 0.886), nan=False).astype(bool)
        where[f"SFP {s}"] = np.nan_to_num((r > 1) & back_in, nan=False).astype(bool)
    ok = np.zeros(len(cand), dtype=bool)
    for m in where.values():
        ok |= m
    cand, entry = cand[ok], entry[ok]
    where = {k: v[ok] for k, v in where.items()}
    # the 5-candle strict wait: no close beyond the signal's top while waiting
    closes_after = np.stack([c[cand + k] for k in range(1, WAIT + 1)], axis=1) if len(cand) else np.empty((0, WAIT))
    ext = ext_of[cand]
    held = (closes_after <= ext[:, None]).all(axis=1) if side == SHORT else (closes_after >= ext[:, None]).all(axis=1)
    cand, entry, ext = cand[held], entry[held], ext[held]
    where = {k: v[held] for k, v in where.items()}
    return cand, entry, ext, where


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(LTF_FRAMES) | set(TURN_FRAMES) | set(LEGS)}
    res = {(f, side): signals(f, frames, side) for f in LTF_FRAMES for side in (SHORT, LONG)}
    print("  sinyaller tamam", flush=True)
    lines = ["# Tetik v2: fib 1h / 4h / 1d bacakları + uçlarda SFP, yeniden giriş", "",
             "Uyumsuzluk (RSI veya CVD, 1. veya onaylı 2. kural) + sinyal mumunun tepesi (dibi) 1h bacağının 0,5 – 0,886'sında VEYA 4h / 1d bacağının "
             "0,34 – 0,886'sında VEYA bir bacağın ucunda SFP (fib 1'in ötesi, girişte tekrar içeride) + 5 mum sıkı bekleme. Aynı anda tek işlem; işlem "
             "sonuçlanınca (sonuç mumu dahil) yeni sinyal alınır. Başarılı = girişten X % (5m %1 … 1h %3), tepenin dışında kapanıştan önce. "
             "v1 (fib 1h + bacakta ilk + 5 mum, 3 yıl): N.U %27 (678), P.U %35 (685); son 1 yıl N.U %30 (202), P.U %23 (185).", ""]
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        lines += [f"## {name}: sinyal başarısı", "", "| Dilim | 3 yıl: başarılı (n) | son 1 yıl: başarılı (n) | 1h bölge | 4h bölge | 1d bölge | SFP |",
                  "|---|---|---|---|---|---|---|"]
        tw = tn = lw = ln = 0
        for f in LTF_FRAMES:
            r = res[(f, side)]
            n, w = len(r["worked"]), int(r["worked"].sum())
            last = r["time"] >= LAST_YEAR
            nl, wl = int(last.sum()), int(r["worked"][last].sum())
            tw, tn, lw, ln = tw + w, tn + n, lw + wl, ln + nl
            wh = r["where"]
            share = lambda k: f"%{100 * wh[k].mean():.0f}" if n else "–"          # noqa: E731
            sfp = (wh["SFP 1h"] | wh["SFP 4h"] | wh["SFP 1d"]).mean() if n else 0
            lines.append(f"| {f} | %{100 * w / n:.0f} ({n}) | " + (f"%{100 * wl / nl:.0f} ({nl})" if nl else "–") +
                         f" | {share('bölge 1h')} | {share('bölge 4h')} | {share('bölge 1d')} | %{100 * sfp:.0f} |")
        lines += [f"| **toplam** | **%{100 * tw / tn:.0f}** ({tn}) | **%{100 * lw / ln:.0f}** ({ln}) | | | | |", ""]
    # coverage of the real tops / bottoms
    five = frames["5m"]
    lines += ["## Gerçek tepe ve dipleri yakalama", "",
              "Tepenin tam anını içeren LTF mumunda tetik çalıştı mı (o mum alınan bir sinyal mi), herhangi bir LTF dilimde. Parantez: v1.", "",
              "| Tepe/dip | sayı | v2 yakaladı | v1 |", "|---|---|---|---|"]
    v1 = {("1h", SHORT): 12, ("1h", LONG): 13, ("4h", SHORT): 5, ("4h", LONG): 5, ("6h", SHORT): 2, ("6h", LONG): 2, ("8h", SHORT): 1, ("8h", LONG): 1,
          ("12h", SHORT): 2, ("12h", LONG): 0, ("1d", SHORT): 0, ("1d", LONG): 3, ("3d", SHORT): 0, ("3d", LONG): 0, ("1w", SHORT): 0, ("1w", LONG): 0}
    for top in TURN_FRAMES:
        F = frames[top]
        pts = zigzag(F["high"].to_numpy(), F["low"].to_numpy(), TURN[top])
        for side, name in ((SHORT, "tepe"), (LONG, "dip")):
            moments = [m for m in (moment_of(F, five, i, side == SHORT) for i, k in pts if (k == 1) == (side == SHORT)) if m is not None]
            hit = np.zeros(len(moments), dtype=bool)
            for f in LTF_FRAMES:
                T = frames[f]
                taken = set(res[(f, side)]["signal"].tolist())
                hit |= np.array([(T.index.searchsorted(m, side="right") - 1) in taken for m in moments])
            lines.append(f"| {top} {name} | {len(moments)} | **%{100 * hit.mean():.0f}** ({int(hit.sum())}) | %{v1[(top, side)]} |")
        print("  ", top, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
