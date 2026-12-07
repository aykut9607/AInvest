r"""The single table (Aykut, 30 Nov 2026): every RSI + CVD signal with every rule known at its close and what happened after it.

Data: Binance BTCUSDT perp (data/raw/frames/BTCBN), 27.11.2023 - 27.11.2026.
Rows: RSI and CVD divergence on the same candle (Aykut's rule 1 or the confirmed rule 2) on 15m, 30m, 45m, 1h; tops (N.U) and bottoms
(P.U). The decision moment = the close of that candle.
Outcome (known only afterwards, never a rule):
  t1 / t4 / t6   the candle holds a real 1h / 4h / 6h zigzag top (bottom)
  r              net R of TRADE_SPEC v1: entry at the close; stop = the extreme + the frame's SFP room (15m 0.73 / 0.77 %, 30m and 45m
                 1.08 / 1.07 %, 1h 1.75 / 1.55 %), no trade over 5 %; plan C: 30 % at 1.5 R (stop to the entry), 30 % at 2 R (stop to
                 1.5 R), 20 % at 3 R (stop to 2 R), 20 % at 5 R; 300 candles at most; minus a 0.11 % round-trip fee
Rules (tags, "group|value"), all from what was known at the close:
  uyumsuzluk   frame, rule 1 or 2 for RSI and CVD, the same divergence on the lower frames inside the candle
  fib          where the extreme sits in the confirmed 1h / 4h / 1d leg (bands)
  seviye       level events confirmed at this candle (levels.py: test, SFP fitil / 2 mum, S/R flip; their branches)
  üçgen        a converging-lines break (wedges.py) in the last 3 candles, with or against the signal
  bağlam       4h / 1d rule tree (rules_bridge.htf_tags: closed candles only) and the trigger frame's own rule tree, groups and rules
  piyasa       4h / 1d trend (last two confirmed swings), 1h volatility against its last 30 days, session, weekend, funding, OI over 24 h,
               the move into the signal (from the last confirmed opposite 1h swing), the signal candle's delta and volume against the
               frame's previous 30 days (z-score of the delta, volume / median)

  .\venv\Scripts\python.exe -m signals.divergence.table [sample] [rsi]     -> data/work/tablo.pkl
  rsi: RSI-only rows (the CVD divergence becomes a tag)              -> data/work/tablo-rsi.pkl
  1h:  every 1h candle with a higher high (lower low) than the previous one, no divergence required; the divergences on 1h, 45m, 30m,
       15m at the 5m moment of its extreme become tags ("eş zamanlı|..."), and a 15m S/R flip SFP inside the hour too
                                                                     -> data/work/tablo-1h.pkl
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.data import derivatives
from signals.divergence import rules_bridge as rb
from signals.divergence.backtest2 import closes
from signals.divergence.cvd_rule import flags, prepare
from signals.divergence.htf_measure import groups_of
from signals.divergence.levels import Frame as LevelFrame, events, level_frames, levels
from signals.divergence.manage import simulate
from signals.divergence.manage_test import top_label
from signals.divergence.measure import LONG, SHORT
from signals.divergence.score_r import rooms
from signals.divergence.sr_sfp import DIMS, label
from signals.divergence.swings import TURN, zigzag_confirmed
from signals.divergence.trigger_v2 import LAST_YEAR, leg_arrays
from signals.divergence.turns import RAW_DIR
from signals.divergence.wedges import find as find_wedges

PAIR = "BTCBN"
TRIG = ("15m", "30m", "45m", "1h")
LOWER = ("5m", "15m", "30m", "45m")
PLAN_C = [(1.5, 0.3), (2.0, 0.3), (3.0, 0.2), (5.0, 0.2)]
W, FEE, MAX_STOP = 300, 0.11, 5.0
# unit mode (one row per new-high candle of the unit, the divergences of these frames at its extreme as tags)
SIMF = {"30m": ("30m", "15m", "5m"), "1h": ("1h", "45m", "30m", "15m"), "4h": ("4h", "1h", "30m", "15m")}
ROOM_4H = {"N.U": 5.263, "P.U": 3.423}          # backtest 2, the 4h SFP room
MAX_STOP_4H = 10.0
FIB_BANDS = ((0.0, 0.34, "<0,34"), (0.34, 0.5, "0,34–0,5"), (0.5, 0.618, "0,5–0,618"), (0.618, 0.786, "0,618–0,786"), (0.786, 0.886, "0,786–0,886"),
             (0.886, 1.0, "0,886–1"), (1.0, 1.13, "1–1,13 (uç SFP bölgesi)"), (1.13, 99, ">1,13"))
OUT = Path(__file__).resolve().parents[2] / "data" / "work" / "tablo.pkl"


def trade_r(D: pd.DataFrame, j: np.ndarray, ext: np.ndarray, side: int, room_pct: float, max_stop: float = MAX_STOP) -> tuple[np.ndarray, np.ndarray]:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    px = c[j]
    stop = ext * (1 + room_pct / 100) if side == SHORT else ext * (1 - room_pct / 100)
    risk = (stop - px) if side == SHORT else (px - stop)
    risk_pct = 100 * risk / px
    r = np.full(len(j), np.nan)
    ok = (risk > 0) & (risk_pct <= max_stop)
    if ok.any():
        e, rr, p = j[ok], risk[ok][:, None], px[ok][:, None]
        wh, wl, wc = (sliding_window_view(a, W)[e + 1] for a in (h, l, c))
        if side == SHORT:
            fav, adv, cl = (p - wl) / rr, (wh - p) / rr, (p - wc) / rr
        else:
            fav, adv, cl = (wh - p) / rr, (p - wl) / rr, (wc - p) / rr
        r[ok] = simulate(fav, adv, cl, PLAN_C) - FEE / risk_pct[ok]
    return r, risk_pct


def swing_state(F: pd.DataFrame, frame: str) -> tuple[np.ndarray, list]:
    """Confirmed zigzag points with the time they became known: (known times, [(kind, price, index)])."""
    ct = closes(F)
    pts = zigzag_confirmed(F["high"].to_numpy(), F["low"].to_numpy(), TURN[frame])
    pts = sorted(pts, key=lambda p: p[2])
    known = np.array([ct[p[2]].value for p in pts])
    h, l = F["high"].to_numpy(), F["low"].to_numpy()
    return known, [(k, h[i] if k == 1 else l[i], i) for i, k, _ in pts]


def trend_at(known: np.ndarray, pts: list, t: int) -> str:
    n = int(np.searchsorted(known, t, side="right"))
    seen = pts[:n]
    tops = [p for k, p, _ in seen if k == 1][-2:]
    bots = [p for k, p, _ in seen if k == -1][-2:]
    if len(tops) < 2 or len(bots) < 2:
        return "belirsiz"
    if tops[1] > tops[0] and bots[1] > bots[0]:
        return "yukarı"
    if tops[1] < tops[0] and bots[1] < bots[0]:
        return "aşağı"
    return "yatay"


def series(name: str) -> pd.Series:
    rows = derivatives.load(name)
    s = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    if s.index.tz is None:
        s.index = s.index.tz_localize("UTC")
    return s.sort_index()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:]]
    rsi_only = "rsi" in args
    unit = next((a for a in args if a in SIMF), None)
    unit1h = unit is not None          # (the name stayed from the first, 1h-only version)
    run = (unit,) if unit else TRIG
    sample = int(next((a for a in args if a.isdigit()), "0"))
    rb.PAIR = PAIR
    frames = prepare()
    fl = flags(frames, look=("5m",) + TRIG + (("4h",) if unit == "4h" else ()))
    room = rooms()
    funding, oi = series("funding"), series("oi_1h")
    lv = {L: levels(L, frames[L]) for L in {L for f in TRIG + run for L in level_frames(f)}}
    swing = {h: swing_state(frames[h], h) for h in ("1h", "4h", "1d")}
    h1 = frames["1h"]
    atr1 = (h1["high"] - h1["low"]).rolling(14).mean() / h1["close"]
    atr_rel = (atr1 / atr1.rolling(24 * 30).median()).shift(1)          # the previous closed hour against its last 30 days
    rows = []
    t0 = time.time()
    if unit1h:
        from signals.divergence.div_frames import moments
        five, d15 = frames["5m"], frames["15m"]
        lv15 = [x for x in levels("15m", d15) if x.source == "pivot"]
        ev15 = events(LevelFrame("15m", d15), lv15)
        flip15 = {sd: set(ev15.loc[(ev15.phase == "flip") & (ev15.kind == "SFP fitil") & (ev15.side == sd), "e"].astype(int)) for sd in (SHORT, LONG)}
        c15 = closes(d15)
    for f in run:
        D = frames[f]
        ct = closes(D)
        h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
        ev = label(pd.concat([events(LevelFrame(f, D), lv[L]) for L in level_frames(f)], ignore_index=True))
        wedges = find_wedges(D)
        n30 = int(30 * 24 * 60 / {"15m": 15, "30m": 30, "45m": 45, "1h": 60, "4h": 240}[f])
        dl = D["delta"]
        dz = ((dl - dl.rolling(n30).mean().shift(1)) / dl.rolling(n30).std().shift(1)).to_numpy()
        vx = (D["volume"] / D["volume"].rolling(n30).median().shift(1)).to_numpy()
        for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
            if unit1h:
                base = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
            else:
                base = fl[(f, side, "RSI")] if rsi_only else fl[(f, side, "RSI")] & fl[(f, side, "CVD (kapanış)")]
            j = np.flatnonzero(base)
            j = j[(j >= 50) & (j + W + 1 < len(D))]
            if sample:
                j = j[:: max(1, len(j) // sample)][:sample]
            ext = h[j] if side == SHORT else l[j]
            r, risk = trade_r(D, j, ext, side, ROOM_4H[name], MAX_STOP_4H) if f == "4h" else trade_r(D, j, ext, side, room[f][name])
            t1, t4, t6 = (top_label(frames, f, j, side, big) for big in ("1h", "4h", "6h"))
            # rule 1 alone (rule 2 = the rest of the flag)
            new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
            r1 = {}
            for ind in ("rsi", "cvd"):
                d = np.r_[np.nan, np.diff(D[ind].to_numpy())]
                r1[ind] = new & ((d < 0) if side == SHORT else (d > 0))
            legs = {s: leg_arrays(D, frames[s], s, side) for s in ("1h", "4h", "1d")}
            # level events confirmed at their entry candle e (no look-ahead: a 2-candle SFP is known at e only)
            by_e: dict[int, set] = {}
            for x in ev[ev.side == side].itertuples():
                tg = {f"seviye|{x.tür}", "seviye|herhangi olay"} | {f"seviye|{x.tür} → {getattr(x, d)}" for d in DIMS if getattr(x, d) != "–"}
                by_e.setdefault(int(x.e), set()).update(tg)
            wd = [(w.brk, w.side) for w in wedges]
            if unit1h:          # divergences at the 5m moment of the hour's extreme, on 1h 45m 30m 15m (a candle not closed by the hour: no)
                pos = moments(D, five, side == SHORT)[j]
                sim = {}
                for g in SIMF[unit]:
                    G = frames[g]
                    cg = G.index.searchsorted(five.index[np.maximum(pos, 0)], side="right") - 1
                    known = (pos >= 0) & (cg >= 3) & (closes(G)[np.clip(cg, 0, len(G) - 1)] <= ct[j])
                    for ind, key in (("RSI", "RSI"), ("CVD", "CVD (kapanış)")):
                        v = np.zeros(len(j), dtype=bool)
                        v[known] = fl[(g, side, key)][cg[known]]
                        sim[(ind, g)] = v
                # 15m candles of the hour that confirmed a wick SFP of a broken 15m pivot level
                fl15 = flip15[side]
            for n, (jj, ee) in enumerate(zip(j, ext)):
                jj = int(jj)
                tclose = ct[jj]
                if unit1h:
                    tags = set()
                    rs = [g for g in SIMF[unit] if sim[("RSI", g)][n]]
                    cs = [g for g in SIMF[unit] if sim[("CVD", g)][n]]
                    tags |= {f"eş zamanlı|RSI {g}" for g in rs} | {f"eş zamanlı|CVD {g}" for g in cs}
                    tags |= {f"eş zamanlı|RSI+CVD {g}" for g in rs if g in cs}
                    tags.add(f"eş zamanlı|RSI {len(rs)} dilimde")
                    if set(rs) == set(SIMF[unit]):
                        tags.add("eş zamanlı|RSI hepsi")
                        if SIMF[unit][-1] in cs:
                            tags.add(f"eş zamanlı|RSI hepsi ve CVD {SIMF[unit][-1]}")
                    if unit == "1h" and {"1h", "30m", "15m"} <= set(rs):
                        tags.add("eş zamanlı|RSI 1h+30m+15m")
                        if "15m" in cs:
                            tags.add("eş zamanlı|RSI 1h+30m+15m ve CVD 15m")
                    a15 = c15.searchsorted(D.index[jj], side="right")
                    b15 = c15.searchsorted(tclose, side="right")
                    if any(e in fl15 for e in range(a15, b15)):
                        tags.add("seviye|15m S/R flip SFP fitil (saat içinde)")
                else:
                    tags = {f"uyumsuzluk|dilim {f}",
                            f"uyumsuzluk|RSI {'1' if r1['rsi'][jj] else '2'}. kural", f"uyumsuzluk|CVD {'1' if r1['cvd'][jj] else '2'}. kural"}
                lower_n = 0
                for g in LOWER:
                    if g == f or ["5m", "15m", "30m", "45m", "1h", "4h"].index(g) >= ["5m", "15m", "30m", "45m", "1h", "4h"].index(f):
                        continue
                    G = frames[g]
                    a = G.index.searchsorted(D.index[jj], side="left")
                    b = G.index.searchsorted(tclose, side="left")          # g candles opening inside the signal candle (they close by its close)
                    both = (fl[(g, side, "RSI")][a:b] & fl[(g, side, "CVD (kapanış)")][a:b]).any()
                    if both:
                        tags.add(f"uyumsuzluk|alt dilim {g} RSI+CVD")
                        lower_n += 1
                tags.add(f"uyumsuzluk|alt dilimde RSI+CVD {min(lower_n, 2)}{'+' if lower_n >= 2 else ''}")
                for s_, (one, zero) in legs.items():
                    o, z = one[jj], zero[jj]
                    if np.isnan(o):
                        tags.add(f"fib|{s_} bacak yok")
                        continue
                    q = (ee - z) / (o - z)
                    for lo_, hi_, nm in FIB_BANDS:
                        if lo_ <= q < hi_:
                            tags.add(f"fib|{s_} {nm}")
                tags |= by_e.get(jj, set())
                for b_, sd in wd:
                    if jj - 3 <= b_ <= jj:
                        same = (sd == 1) == (side == SHORT)          # a break up into a top (N.U) / down into a bottom (P.U)
                        tags.add("üçgen|" + ("kırılım tepeye doğru (fake adayı)" if same else "kırılım sinyal yönünde"))
                ltf = rb.tags(f, jj, float(ee), side)
                htf = {hh: rb.htf_tags(hh, tclose.timestamp(), float(ee), side) for hh in ("4h", "1d")}
                groups, rules_ = groups_of(ltf, htf)
                tags |= {f"bağlam|{x}" for x in groups} | {f"bağlam kural|{x}" for x in rules_}
                tags |= {f"tetik dilimi|{t.split('|')[0]}" for t in ltf} | {f"tetik dilimi kural|{'|'.join(t.split('|')[:2]).strip('|')}" for t in ltf}
                for hh in ("4h", "1d"):
                    tr = trend_at(*swing[hh], tclose.value)
                    tags.add(f"piyasa|{hh} trend {tr}")
                    if tr in ("yukarı", "aşağı"):
                        tags.add(f"piyasa|{hh} trend " + ("sinyale karşı" if (tr == "yukarı") == (side == SHORT) else "sinyal yönünde"))
                ar = atr_rel.asof(tclose)          # shifted by one hour: the hour that closed at or before the signal's close
                if not np.isnan(ar):
                    tags.add("piyasa|oynaklık " + ("düşük" if ar < 0.8 else "yüksek" if ar > 1.25 else "normal"))
                hr = tclose.hour
                tags.add("piyasa|seans " + ("Asya (00–08 UTC)" if hr < 8 else "Avrupa (08–13)" if hr < 13 else "ABD (13–21)" if hr < 21 else "gece (21–24)"))
                if tclose.day_of_week >= 5:
                    tags.add("piyasa|hafta sonu")
                fv = funding.asof(tclose)
                if not np.isnan(fv):
                    tags.add("piyasa|funding " + ("negatif" if fv < 0 else "≤ %0,01" if fv <= 0.0001 else "> %0,01"))
                o_now, o_before = oi.asof(tclose), oi.asof(tclose - pd.Timedelta("24h"))
                if o_before and not np.isnan(o_now) and not np.isnan(o_before):
                    ch = o_now / o_before - 1
                    tags.add("piyasa|OI 24s " + ("düşüş > %2" if ch < -0.02 else "artış > %2" if ch > 0.02 else "±%2"))
                if rsi_only and not unit1h:
                    tags.add("uyumsuzluk|CVD de var" if fl[(f, side, "CVD (kapanış)")][jj] else "uyumsuzluk|CVD yok")
                z = dz[jj]
                if not np.isnan(z):
                    tags.add("piyasa|delta " + ("çok satış (z < −2)" if z < -2 else "satış (−2…−1)" if z < -1 else "çok alış (z > 2)" if z > 2
                                                else "alış (1…2)" if z > 1 else "normal"))
                if not np.isnan(vx[jj]):
                    tags.add("piyasa|hacim " + ("patlama (> 3x)" if vx[jj] > 3 else "yüksek (2–3x)" if vx[jj] > 2 else "normal"))
                known, pts = swing["1h"]
                k = int(np.searchsorted(known, tclose.value, side="right"))
                opp = [p for kd, p, _ in pts[:k] if kd == (-1 if side == SHORT else 1)]
                if opp:
                    mv = abs(ee / opp[-1] - 1) * 100
                    tags.add("piyasa|sinyale gelen hareket " + ("< %3" if mv < 3 else "%3–6" if mv < 6 else "> %6"))
                rows.append({"f": f, "side": name, "j": jj, "time": tclose, "last": bool(D.index[jj] >= LAST_YEAR), "r": float(r[n]),
                             "risk": float(risk[n]), "t1": bool(t1[n]), "t4": bool(t4[n]), "t6": bool(t6[n]), "tags": frozenset(tags)})
                if len(rows) % 500 == 0:
                    print(f"  {len(rows)} satır, {time.time() - t0:.0f} sn", flush=True)
            print(f"  {f} {name}: {len(j)} sinyal", flush=True)
    T = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out = OUT.with_name(f"tablo-{unit}.pkl") if unit else OUT.with_name("tablo-rsi.pkl") if rsi_only else OUT
    T.to_pickle(out if not sample else OUT.with_name("tablo-ornek.pkl"))
    print(f"{len(T)} satır, {time.time() - t0:.0f} sn ->", out if not sample else OUT.with_name("tablo-ornek.pkl"))


if __name__ == "__main__":
    main()
