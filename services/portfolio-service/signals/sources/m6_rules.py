r"""M6 backtests (signals/rules/another_source/M6.md): every measurable rule with its control, same method and verdict as m45_all.py.

Data: Binance BTCUSDT perp 27.11.2023-27.11.2026 (5m, 1h, 4h, 1d); BTC spot 2017- for the daily / weekly rules; CME S&P future (Yahoo)
for the index rules; gold future (Yahoo, daily) and spot gold 4h (histdata) for the gold rules. TOTAL market cap is not in our data: its
rules are measured on BTC (said in the row). Rules that are risk / discipline principles or need data we do not have are listed with the
reason. Results already measured for M4 / M5 (support tests, breakouts, double tops) are reused from signals/reports/m45-family3.pkl.

  .\venv\Scripts\python.exe -m signals.sources.m6_rules        -> signals/reports/m6-katalog.md
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from signals.sources import m4_rules as m4
from signals.sources.m45_all import Data, Res, asset_frame, cell, res_exp, res_mean, res_resid, res_two, verdict
from signals.sources.m4_visuals import atr, pivots, rsi, zigzag

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "m6-katalog.md"
FOMC = ["2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
        "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28"]


def last_of(F: pd.DataFrame) -> pd.Timestamp:
    return F.index[-1] - pd.Timedelta(days=365)


def first_hit(hi, lo, i0, i1, up, dn):
    """1 if `up` is touched before `dn` (from candle i0 on), 0 if `dn` first (same candle: dn), None if neither before i1."""
    for j in range(i0, min(len(hi), i1)):
        if dn is not None and lo[j] <= dn:
            return 0
        if up is not None and hi[j] >= up:
            return 1
    return None


# ------------------------------------------------------------------------------------------------ closes, weekends, level chains

def wick_vs_close(d: Data) -> Res:
    """M6-01: 1h pivot (5 / 5) high / low; the first candle beyond it either closes beyond (close break) or back inside (wick break).
    Outcome from that close: 1 ATR back past the level (reversal) before 1 ATR further out (continuation); each event against its
    random-walk expectation (distances from the close)."""
    H = d.H
    hi, lo, cl, a = H.high.to_numpy(), H.low.to_numpy(), H.close.to_numpy(), atr(H)
    rows = []
    for side, piv, arr in ((1, pivots(hi, 5, False), hi), (-1, pivots(lo, 5, True), lo)):
        for i in np.flatnonzero(piv):
            x, m = arr[i], a[i]
            t = next((t for t in range(i + 6, min(len(H), i + 6 + 720)) if (hi[t] > x if side == 1 else lo[t] < x)), None)
            if t is None or t + 1 >= len(H):
                continue
            wick = (cl[t] <= x) if side == 1 else (cl[t] >= x)
            rev, cont = x - side * m, x + side * m
            if side == 1:
                res = first_hit(lo * -1, hi * -1, t + 1, t + 49, -rev, -cont)          # reversal = down to rev before up to cont
            else:
                res = first_hit(hi, lo, t + 1, t + 49, rev, cont)
            if res is None:
                continue
            p = abs(cont - cl[t]) / abs(cont - rev)
            rows.append({"wick": wick, "hold": float(res), "p": p, "time": H.index[t]})
    X = pd.DataFrame(rows)
    return res_resid(X[X.wick], X[~X.wick], "hold", "p", last_of(H),
                     "1h seviyesinin yalnız fitille kırıldığı mumdan sonra ters dönüş (1 ATR) vs kapanışla kırıldığı mumdan sonra")


def weekend_breaks(K: pd.DataFrame, last) -> Res:
    """M6-02: breakout trades (m45 family 3, entry = the 1h breakout close): Saturday / Sunday breakouts vs weekday ones."""
    B = K[K.entry == "1h kapanış"].copy()
    wd = B.time.dt.day_of_week
    return res_two(B[wd < 5], B[wd >= 5], "win", last, "1h kırılımı hafta içi (2R hedef / 0,5 ATR stop) vs hafta sonu kırılımı", r="r")


def level_chain(d: Data) -> Res:
    """M6-03: a 4h close beyond a 4h pivot (5 / 5) support / resistance; does price reach the next pivot level beyond it before coming back
    to the broken level? Expected (random walk from the close): distance back / (distance back + distance to the next level)."""
    F = d.H4
    hi, lo, cl = F.high.to_numpy(), F.low.to_numpy(), F.close.to_numpy()
    rows = []
    for side, piv, arr in ((-1, pivots(lo, 5, True), lo), (1, pivots(hi, 5, False), hi)):
        idx = np.flatnonzero(piv)
        for n, i in enumerate(idx):
            x = arr[i]
            k = next((t for t in range(i + 6, min(len(F), i + 6 + 360)) if (cl[t] < x if side == -1 else cl[t] > x)), None)
            if k is None:
                continue
            older = [arr[j] for j in idx[:n] if j < i and (arr[j] < x * 0.99 if side == -1 else arr[j] > x * 1.01)]
            if not older:
                continue
            nxt = max(older) if side == -1 else min(older)          # the nearest earlier level beyond the broken one
            if side == -1:
                res = first_hit(-lo, -hi, k + 1, k + 181, -nxt, -x)          # down to nxt before back up to x
            else:
                res = first_hit(hi, lo, k + 1, k + 181, nxt, x)
            if res is None:
                continue
            p = abs(cl[k] - x) / (abs(cl[k] - x) + abs(nxt - cl[k]))
            rows.append({"hit": float(res), "p": p, "time": F.index[k]})
    return res_exp(pd.DataFrame(rows), "hit", "p", last_of(F), "4h kapanışla kırılan seviyeden sonra bir sonraki seviyeye, kırılan seviyeye dönmeden ulaşma")


# ------------------------------------------------------------------------------------------------ moving averages

def ma21_daily(SD: pd.DataFrame) -> list[Res]:
    """M6-04: after a >= 10 % drop from the 30-day high, the first daily close above the 21-day mean -> next 20 days; and the fakeout:
    back below it within 5 days -> a new low below the drop's low within 20 days, vs staying above (spot 2017-)."""
    c, lo = SD.close, SD.low
    ma = c.rolling(21).mean()
    dd = c / SD.high.rolling(30).max() - 1
    f20 = (c.shift(-20) / c - 1) * 100
    n = len(SD)
    lo_a, c_a = lo.to_numpy(), c.to_numpy()
    fut20 = np.array([lo_a[i + 1:i + 21].min() / c_a[i] - 1 if i + 20 < n else np.nan for i in range(n)])
    valid = fut20[~np.isnan(fut20)]
    ev, rows = [], []
    armed = False
    for i in range(30, len(SD) - 21):
        if dd.iloc[i] <= -0.10 and c.iloc[i] < ma.iloc[i]:
            armed, low_i = True, lo.iloc[i - 30:i + 1].min()
        if armed and c.iloc[i] > ma.iloc[i] and c.iloc[i - 1] <= ma.iloc[i - 1]:
            armed = False
            ev.append(i)
            bk = next((j for j in range(i + 1, i + 6) if c.iloc[j] < ma.iloc[j]), None)
            if bk is not None and bk + 20 < n:
                x = low_i / c_a[bk] - 1
                rows.append({"time": SD.index[bk], "hit": float(fut20[bk] < x), "p": float(np.mean(valid < x))})
    last = last_of(SD)
    a = res_mean(f20.iloc[ev], f20.dropna(), last, "spot 1d: %10+ düşüşten sonra 21 günlük ortalamanın üstünde ilk günlük kapanış → 20 gün getirisi vs bütün günler")
    b = res_exp(pd.DataFrame(rows), "hit", "p", last,
                "21 günlük ortalamanın üstüne çıkıp 5 günde geri inerse 20 günde yeni dip vs aynı uzaklığa herhangi bir günden inme")
    return [a, b]


def hourly_mas(d: Data) -> list[Res]:
    """M6-06 (100 / 200-hour means), M6-07 (8-day mean, spot), M6-10 (30m 33-bar mean in drops)."""
    H = d.H
    c = H.close
    m100, m200 = c.rolling(100).mean(), c.rolling(200).mean()
    f24 = (c.shift(-24) / c - 1) * 100
    above, below = (c > m100) & (c > m200), (c < m100) & (c < m200)
    out = [res_mean(f24[above], f24[below], d.last, "1h kapanış 100 ve 200 saatlik ortalamanın üstünde → 24 saat getirisi vs ikisinin altında", overlap=24)]
    SD = d.SD
    m8 = SD.close.rolling(8).mean()
    f5 = (SD.close.shift(-5) / SD.close - 1) * 100
    out.append(res_mean(f5[SD.close > m8], f5[SD.close < m8], last_of(SD), "spot 1d: 8 günlük ortalamanın üstünde kapanış → 5 gün getirisi vs altında", overlap=5))
    F = m4.frame(d.b, "30m")
    m33 = F.close.rolling(33).mean()
    drop = F.close / F.close.shift(48) - 1 <= -0.03
    cross = (F.close > m33) & (F.close.shift(1) <= m33.shift(1))
    f12 = (F.close.shift(-24) / F.close - 1) * 100
    out.append(res_mean(f12[cross & drop], f12[drop], d.last, "30m: 24 saatte %3+ düşüşte 33 barlık ortalamanın üstüne çıkış → 12 saat getirisi vs düşüşteki bütün mumlar", overlap=24))
    return out


def ma200_and_weekly(d: Data) -> list[Res]:
    """M6-08: 5+ days within 3 % under the 200-day mean without a close above -> next 20 days (spot); M6-09 (TOTAL on BTC): first weekly
    close above the 21-week mean after 8+ weeks under it -> next 8 weeks; M6-42: weekly close below the previous 8 weeks' low -> next week."""
    SD, SW = d.SD, d.SW
    c = SD.close
    m200 = c.rolling(200).mean()
    near = ((c < m200) & (c > m200 * 0.97)).astype(int)
    run = near.groupby((near == 0).cumsum()).cumsum()
    f20 = (c.shift(-20) / c - 1) * 100
    ev = run == 5
    out = [res_mean(f20[ev], f20.dropna(), last_of(SD), "spot 1d: 200 günlük ortalamanın %3 altında 5 gün, üstünde kapanış yok → 20 gün getirisi vs bütün günler", sign=-1)]
    w = SW.close
    m21 = w.rolling(21).mean()
    under = (w < m21).astype(int)
    streak = under.groupby((under == 0).cumsum()).cumsum().shift(1)
    first = (w > m21) & (streak >= 8)
    f8 = (w.shift(-8) / w - 1) * 100
    out.append(res_mean(f8[first], f8.dropna(), last_of(SW), "BTC haftalık (TOTAL yerine): 8+ hafta sonra 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta getirisi"))
    low8 = SW.low.rolling(8).min().shift(1)
    brk = w < low8
    f1 = (w.shift(-1) / w - 1) * 100
    out.append(res_mean(f1[brk], f1.dropna(), last_of(SW), "BTC haftalık: önceki 8 haftanın dibinin altında haftalık kapanış → sonraki hafta getirisi", sign=-1))
    return out


# ------------------------------------------------------------------------------------------------ divergences

def divergences(d: Data) -> list[Res]:
    """M6-05 / M6-11 / M6-12 / M6-13 / M6-14. A positive divergence (PU) at a 4h close: the candle's low is below the lowest low of the
    previous 20 candles while its RSI is above the RSI at that earlier low; strong = the new low is >= 0.3 % below, weak = less.
    Trades: long at the entry close, stop under the PU low - 0.1 %, target 2R; expectation 1/3."""
    F = d.H4
    hi, lo, cl, op = (F[x].to_numpy() for x in ("high", "low", "close", "open"))
    r = rsi(F.close).to_numpy()
    ma21 = F.close.rolling(21).mean().to_numpy()
    rows = []
    for i in range(30, len(F) - 60):
        w = lo[i - 20:i]
        k = int(np.argmin(w)) + i - 20
        if not (lo[i] < lo[k] and r[i] > r[k] and r[i] < 45):
            continue
        strong = lo[i] <= lo[k] * 0.997
        stop = lo[i] * 0.999
        for kind, e in (("pu", i), ("green", i if cl[i] > op[i] else None),
                        ("ma21", next((j for j in range(i, i + 12) if cl[j] > ma21[j] and lo[i:j + 1].min() >= stop), None))):
            if e is None or cl[e] <= stop:
                continue
            tgt = cl[e] + 2 * (cl[e] - stop)
            res = first_hit(hi, lo, e + 1, e + 121, tgt, stop)
            if res is not None:
                rows.append({"kind": kind, "strong": strong, "win": float(res), "p": 1 / 3, "time": F.index[e],
                             "r": 2 * res - (1 - res) - 0.11 / (100 * (cl[e] - stop) / cl[e])})
    X = pd.DataFrame(rows)
    last = d.last
    pu = X[X.kind == "pu"]
    out = [res_exp(pu, "win", "p", last, "4h PU kapanışında long (stop PU dibinin altı, 2R)", r="r"),
           res_two(X[X.kind == "ma21"], pu, "win", last, "PU'dan sonra 4h 21'lik ortalamanın üstünde kapanışla giriş vs PU kapanışında giriş"),
           res_two(X[X.kind == "green"], pu, "win", last, "PU mumu yeşil kapandıysa giriş vs bütün PU'lar"),
           res_two(pu[pu.strong], pu[~pu.strong], "win", last, "güçlü PU (yeni dip önceki dibin %0,3+ altı) vs zayıf PU (neredeyse aynı dip)")]
    # failed PU -> another low: after a PU, a 4h close below the PU candle's low within 6 candles -> a low 1 ATR lower within 24 candles
    a = atr(F)
    fr = []
    for i in pu.time.map(lambda t: F.index.get_loc(t)):
        j = next((j for j in range(i + 1, i + 7) if cl[j] < lo[i]), None)
        if j is None:
            continue
        fr.append({"time": F.index[j], "hit": float((lo[j + 1:j + 25] <= lo[i] - a[i]).any())})
    base = []
    for j in range(25, len(F) - 25, 3):
        if cl[j] < lo[j - 6:j].min():
            base.append({"time": F.index[j], "hit": float((lo[j + 1:j + 25] <= lo[j - 6:j].min() - a[j]).any())})
    out.append(res_two(pd.DataFrame(fr), pd.DataFrame(base), "hit", last, "PU bozulunca (PU mumunun dibinin altında 4h kapanış) 1 ATR daha aşağı dip vs sıradan 6 mumluk dip kırılımı"))
    # daily RSI < 30 then a daily PU (spot 2017-)
    SD = d.SD
    rd = rsi(SD.close).to_numpy()
    ld, cd = SD.low.to_numpy(), SD.close.to_numpy()
    f20 = (SD.close.shift(-20) / SD.close - 1) * 100
    ev = []
    for i in range(40, len(SD) - 20):
        k = int(np.argmin(ld[i - 30:i])) + i - 30
        if rd[k] < 30 and ld[i] < ld[k] and rd[i] > rd[k]:
            ev.append(i)
    ev = [e for n, e in enumerate(ev) if n == 0 or e - ev[n - 1] > 10]
    out.append(res_mean(f20.iloc[ev], f20.dropna(), last_of(SD), "spot 1d: RSI 30 altından sonra günlük PU → 20 gün getirisi vs bütün günler"))
    # negative divergence: 12h and 4h
    for name, fr_, n_ in (("12h", m4.frame(d.b, "12h"), 6), ("4h", F, 6)):
        h2, c2 = fr_.high.to_numpy(), fr_.close.to_numpy()
        r2 = rsi(fr_.close).to_numpy()
        f = (fr_.close.shift(-n_) / fr_.close - 1) * 100
        ev = [i for i in range(30, len(fr_) - n_) if h2[i] > h2[i - 20:i].max() and r2[i] < r2[int(np.argmax(h2[i - 20:i])) + i - 20] and r2[i] > 55]
        out.append(res_mean(f.iloc[ev], f.dropna(), d.last, f"{name} NU (yeni tepe, RSI daha alçak) → sonraki {n_} mum getirisi vs bütün mumlar", sign=-1, overlap=n_))
    return out


# ------------------------------------------------------------------------------------------------ fib

def fib_rules(d: Data) -> list[Res]:
    """M6-16 (0.5 / 0.618 in a correction), M6-17 (fib ladder), M6-18 (0.618 of the last drop leg), M6-19 (broken 0.786 retest).
    Legs are the fib-game legs of M4 (1h and 4h, pivot low -> pivot high, >= 3 ATR, used once confirmed). Coordinates: 0 = the leg's
    start, 1 = its end; a pullback's 0.5 retracement = 0.5, 0.618 retracement = 0.382, 0.786 retracement = 0.214."""
    rng = np.random.default_rng(3)
    R, C, lad, rel, flip = [], [], [], [], []
    for fname in ("1h", "4h"):
        F = m4.frame(d.b, fname)
        S = m4.setups(F)
        R += m4.level_reactions(F, S, lambda s, g: (0.5, 0.382))
        C += m4.level_reactions(F, S, lambda s, g: tuple(float(x) for x in g.uniform(0.25, 0.75, 2)), rng=rng)
        hi, lo, cl = F.high.to_numpy(), F.low.to_numpy(), F.close.to_numpy()
        for s in S:
            sd = s["side"]
            L = lambda x: m4.level(s, x)          # noqa: E731
            beyond = (lambda j, p: lo[j] <= p) if sd == 1 else (lambda j, p: hi[j] >= p)          # noqa: E731  deeper into the pullback
            back = (lambda j, p: hi[j] >= p) if sd == 1 else (lambda j, p: lo[j] <= p)          # noqa: E731  toward the leg's end
            r0 = s["ready"]
            end = min(len(F), r0 + 120)
            # M6-17: price touched 0.5, then a close back beyond 0.382-coordinate's mirror (0.618 coord) -> 0.786 coord before 0.5 again
            t5 = next((j for j in range(r0, end) if beyond(j, L(0.5))), None)
            if t5 is not None:
                k = next((j for j in range(t5 + 1, min(end, t5 + 7)) if ((cl[j] > L(0.618)) if sd == 1 else (cl[j] < L(0.618)))), None)
                if k is not None:
                    tgt, stp = L(0.786), L(0.5)
                    res = first_hit(hi, lo, k + 1, k + 61, tgt, stp) if sd == 1 else first_hit(-lo, -hi, k + 1, k + 61, -tgt, -stp)
                    pr = abs(cl[k] - stp) / abs(tgt - stp)
                    if res is not None and 0 < pr < 1:          # a close already beyond the target is not an event
                        lad.append({"hit": float(res), "p": pr, "time": F.index[k]})
            # M6-18: the counter-move (a bounce against the leg) closes beyond its 0.618 retracement (coordinate 0.382) -> "relief" goes
            # on to the 0.786 retracement (coordinate 0.214) before falling back under the 0.5 retracement (coordinate 0.5)
            k = next((j for j in range(r0, end) if ((cl[j] < L(0.382)) if sd == 1 else (cl[j] > L(0.382)))), None)
            if k is not None:
                tgt, stp = L(0.214), L(0.5)
                res = first_hit(-lo, -hi, k + 1, k + 121, -tgt, -stp) if sd == 1 else first_hit(hi, lo, k + 1, k + 121, tgt, stp)
                pr = abs(cl[k] - stp) / abs(tgt - stp)
                if res is not None and 0 < pr < 1:
                    rel.append({"hit": float(res), "p": pr, "time": F.index[k]})
        # M6-19: a pullback that went past 0.214 (0.786 retracement) and then closed back beyond it: the first retest of that level
        flip += m4.level_reactions(F, [s for s in S], lambda s, g: (0.214,))
    out = []
    X, Y = pd.DataFrame(R), pd.DataFrame(C)
    out.append(res_two(X, Y, "react", d.last, "geri çekilmede 0,5 ve 0,618 seviyelerine ilk temasta 1 ATR tepki vs rastgele 0,25–0,75 geri çekilme"))
    out.append(res_exp(pd.DataFrame(lad), "hit", "p", d.last, "0,5'e değip 6 mum içinde 0,618'in ötesinde kapanış → 0,786'ya, 0,5'e dönmeden ulaşma"))
    out.append(res_exp(pd.DataFrame(rel), "hit", "p", d.last, "karşı hareket bacağın 0,618 geri çekilmesinin ötesinde kapandı → 0,786'ya, 0,5'e dönmeden ulaşma"))
    Z = pd.DataFrame(flip)
    out.append(res_two(Z, Y, "react", d.last, "0,786 geri çekilme seviyesine ilk temasta 1 ATR tepki vs rastgele geri çekilme seviyeleri"))
    return out


def index_and_gold(d: Data) -> list[Res]:
    """M6-20 (S&P: touch from below where the 21- and 100-day means are within 1 % -> 2 % down before 2 % up, vs a touch of the 21-day
    alone), M6-21 (gold: the 0.382 retracement of its up-legs vs random levels), M6-41 (gold 4h Supertrend 10 / 3 flip up -> 5 days),
    M6-32 (BTC follows the S&P: the S&P's day return vs BTC's next day)."""
    out = []
    es = asset_frame("ES", "1d")
    c, h, l_ = es.close.to_numpy(), es.high.to_numpy(), es.low.to_numpy()
    m21, m100 = es.close.rolling(21).mean().to_numpy(), es.close.rolling(100).mean().to_numpy()
    rows = []
    for i in range(101, len(es) - 30):
        if c[i - 1] < m21[i - 1] and h[i] >= m21[i]:
            both = abs(m21[i] - m100[i]) / m21[i] <= 0.01
            x = m21[i]
            res = first_hit(-l_, -h, i + 1, i + 31, -x * 0.98, -x * 1.02)          # 2 % down before 2 % up
            if res is not None:
                rows.append({"both": both, "hit": float(res), "time": es.index[i]})
    X = pd.DataFrame(rows)
    out.append(res_two(X[X.both], X[~X.both], "hit", last_of(es), "S&P vadelisi: aşağıdan 21 günlüğe temas, 21 ve 100 günlük %1 içinde → %2 düşüş önce vs 21 günlük tek başına"))
    gc = asset_frame("GC", "1d")
    S = [s for s in m4.setups(gc) if s["side"] == 1]
    rng = np.random.default_rng(4)
    a = pd.DataFrame(m4.level_reactions(gc, S, lambda s, g: (0.618,)))
    b = pd.DataFrame(m4.level_reactions(gc, S, lambda s, g: (float(g.uniform(0.3, 0.9)),), rng=rng))
    out.append(res_two(a, b, "react", last_of(gc), "altın 1d: yükseliş bacağının 0,382 geri çekilmesine ilk temasta 1 ATR tepki vs rastgele geri çekilme"))
    x4 = asset_frame("XAU", "4h")
    hh, ll, cc = x4.high, x4.low, x4.close
    at = pd.Series(atr(x4), index=x4.index)
    mid = (hh + ll) / 2
    up_b, dn_b = (mid - 3 * at).to_numpy(), (mid + 3 * at).to_numpy()
    cv = cc.to_numpy()
    trend = np.ones(len(x4))
    fu, fd = up_b.copy(), dn_b.copy()
    for i in range(1, len(x4)):
        fu[i] = max(up_b[i], fu[i - 1]) if cv[i - 1] > fu[i - 1] else up_b[i]
        fd[i] = min(dn_b[i], fd[i - 1]) if cv[i - 1] < fd[i - 1] else dn_b[i]
        trend[i] = 1 if cv[i] > fd[i - 1] else (-1 if cv[i] < fu[i - 1] else trend[i - 1])
    flip_up = (trend == 1) & (np.roll(trend, 1) == -1)
    f30 = (cc.shift(-30) / cc - 1) * 100          # ~5 trading days of 4h candles
    out.append(res_mean(f30[flip_up], f30.dropna(), last_of(x4), "spot altın 4h: Supertrend (10, 3) yukarı döndü → ~5 gün getirisi vs bütün mumlar", overlap=30))
    bt = d.SD.close.pct_change() * 100
    sp = es.close.pct_change() * 100
    bt.index = pd.DatetimeIndex(bt.index.strftime("%Y-%m-%d"))          # both by calendar day
    sp.index = pd.DatetimeIndex(sp.index.strftime("%Y-%m-%d"))
    bt = bt[~bt.index.duplicated()]
    sp = sp[~sp.index.duplicated()]
    j = pd.concat([sp.rename("sp"), bt.shift(-1).rename("btc_next"), bt.rename("btc")], axis=1).dropna()
    j = j[j.index >= pd.Timestamp("2018-01-01")]
    rr = j.sp.corr(j.btc_next)
    same = j.sp.corr(j.btc)
    out.append(Res("S&P'nin gün getirisi ile BTC'nin ertesi gün getirisi arasındaki ilişki (önden gitme); aynı gün ilişki ek bilgi", len(j), 100 * rr, 0.0,
                   rr * np.sqrt(len(j) - 2) / np.sqrt(1 - rr ** 2), 0, extra=f"değer = korelasyon × 100; aynı gün korelasyon {same:.2f}"))
    return out


# ------------------------------------------------------------------------------------------------ calendar and structure

def fed_and_structure(d: Data) -> list[Res]:
    """M6-31 (FOMC: the direction of the first 1h candle after the statement vs the next 24 h; control: the same hour on other days),
    M6-24 (near last week's low: next 24 h vs all hours; near last week's high: the mirror), M6-26 (after a >= 10 % drop and a >= 5 %
    bounce, back within 1 % of the low within 30 days vs any day reaching the same distance)."""
    H = d.H
    out = []
    rows = []
    for t, r in zip(H.index, range(len(H))):
        if r + 25 >= len(H) or r < 1:
            continue
        hour = 19 if t.month in (11, 12, 1, 2) or (t.month == 3 and t.day < 10) else 18          # 14:00 New York
        if t.hour != hour:
            continue
        first = np.sign(H.close.iloc[r] - H.open.iloc[r])
        nxt = np.sign(H.close.iloc[r + 24] - H.close.iloc[r])
        rows.append({"fomc": t.strftime("%Y-%m-%d") in FOMC, "hit": float(first != nxt and first != 0), "time": t})
    X = pd.DataFrame(rows)
    out.append(res_two(X[X.fomc], X[~X.fomc], "hit", d.last, "Fed açıklamasından sonraki ilk 1h mumun yönü sonraki 24 saatte tersine döndü vs diğer günlerin aynı saati"))
    D = d.D
    wl = D.low.resample("W-MON", label="left", closed="left").min().shift(1)
    wh = D.high.resample("W-MON", label="left", closed="left").max().shift(1)
    wk = H.index.floor("D") - pd.to_timedelta(H.index.floor("D").day_of_week, unit="D")
    pl, ph = wl.reindex(wk).to_numpy(), wh.reindex(wk).to_numpy()
    c = H.close.to_numpy()
    f24 = (H.close.shift(-24) / H.close - 1) * 100
    near_lo = pd.Series((c >= pl) & (c <= pl * 1.003), index=H.index)
    near_hi = pd.Series((c <= ph) & (c >= ph * 0.997), index=H.index)
    signed = pd.concat([f24[near_lo], -f24[near_hi]])
    out.append(res_mean(signed, pd.concat([f24, -f24]).dropna() * 0, d.last,
                        "önceki haftanın dibine %0,3 yakınken 24 saat getirisi (tepesine yakınken işaret çevrildi) vs sıfır", overlap=24))
    SD = d.SD
    hi, lo, cl = SD.high.to_numpy(), SD.low.to_numpy(), SD.close.to_numpy()
    n = len(SD)
    fut_min = np.array([lo[i + 1:i + 31].min() / cl[i] - 1 if i + 30 < n else np.nan for i in range(n)])
    valid = fut_min[~np.isnan(fut_min)]
    rows = []
    for i0, L, k in zigzag(SD, 0.10):
        if k != "L":
            continue
        j = next((j for j in range(i0 + 1, min(n - 31, i0 + 30)) if hi[j] >= L * 1.05), None)
        if j is None:
            continue
        x = L * 1.01 / cl[j] - 1
        rows.append({"hit": float(fut_min[j] <= x), "p": float(np.mean(valid <= x)), "time": SD.index[j]})
    out.append(res_exp(pd.DataFrame(rows), "hit", "p", last_of(SD), "spot 1d: %10+ düşüş dibinden %5 tepkiden sonra 30 günde dibin %1 yakınına dönüş vs aynı uzaklığa herhangi bir gün"))
    return out


# ------------------------------------------------------------------------------------------------ catalog

REUSE = {"test2": "M6-22", "test3": "M6-23", "test3p": "M6-15", "double_top": "M6-29", "brk_1h": "M6-40"}
TESTS = {
    "wick": "M6-01", "weekend": "M6-02", "chain": "M6-03", "ma21": "M6-04", "ma21_fake": "M6-04", "ma100_200": "M6-06", "ma8": "M6-07",
    "ma33": "M6-10", "ma200": "M6-08", "w21": "M6-09", "w_break": "M6-42", "pu": "M6-11", "pu_ma21": "M6-05", "pu_green": "M6-11",
    "pu_strong": "M6-11", "pu_fail": "M6-14", "rsi30_pu": "M6-12", "nu12h": "M6-13", "nu4h": "M6-13", "fib_05": "M6-16", "fib_ladder": "M6-17",
    "fib_618": "M6-18", "fib_786": "M6-19", "sp_ma": "M6-20", "gold_382": "M6-21", "gold_st": "M6-41", "sp_btc": "M6-32",
    "fomc": "M6-31", "week_lvl": "M6-24", "low_retest": "M6-26",
}
REASONS = {
    "M6-25": "az örnek (çok yıllık direnç denemesi)", "M6-27": "TP seviyelerinin nereden geldiği yazılmamış (grafik); ölçülmedi",
    "M6-28": "önceki ölçümümüz var: daralan üçgen kırılımı LTF %47 başarılı / %48 sahte, HTF %56 / %39 (`reports/trend-ucgen.md`)",
    "M6-30": "tanım (kutu çizimi yargı)", "M6-33": "bağlam (petrol verisi yok)", "M6-34": "bağlam (makro takvim yok)",
    "M6-35": "R sistemi (kasa bölme)", "M6-36": "R sistemi (kademeli alım)", "M6-37": "R sistemi (hedge)", "M6-38": "bağlam",
    "M6-39": "R sistemi (kademeli satış; M4-R19 kademeli giriş testi: M4 planından farksız)", "M6-43": "R sistemi (kapanışla stop)",
}


def main() -> None:
    d = Data()
    fam3 = pd.read_pickle(ROOT / "reports" / "m45-family3.pkl")
    R: dict[str, Res] = {k: fam3[k] for k in REUSE}
    K = m4.breakouts(d.H, d.H4, m4.frame(d.b, "12h"))
    K["win"] = K.win.astype(float)
    R["wick"] = wick_vs_close(d)
    R["weekend"] = weekend_breaks(K, d.last)
    R["chain"] = level_chain(d)
    R["ma21"], R["ma21_fake"] = ma21_daily(d.SD)
    R["ma100_200"], R["ma8"], R["ma33"] = hourly_mas(d)
    R["ma200"], R["w21"], R["w_break"] = ma200_and_weekly(d)
    R["pu"], R["pu_ma21"], R["pu_green"], R["pu_strong"], R["pu_fail"], R["rsi30_pu"], R["nu12h"], R["nu4h"] = divergences(d)
    R["fib_05"], R["fib_ladder"], R["fib_618"], R["fib_786"] = fib_rules(d)
    R["sp_ma"], R["gold_382"], R["gold_st"], R["sp_btc"] = index_and_gold(d)
    R["fomc"], R["week_lvl"], R["low_retest"] = fed_and_structure(d)
    for r in R.values():
        r.verdict = verdict(r)
    titles = {}
    for line in (ROOT / "rules" / "another_source" / "M6.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (M6-\d+) \| \*\*(.+?)\*\*", line) or re.match(r"^\| (M6-\d+) \| (.+?) \|", line)
        if m:
            titles[m.group(1)] = m.group(2).rstrip(":")[:90]
    by = {}
    for k, rid in {**{k: v for k, v in REUSE.items()}, **TESTS}.items():
        by.setdefault(rid, []).append(R[k])
    rank = {"BAŞARILI": 0, "UMUT": 1, "İSABET VAR, R EKSİ": 2, "ŞANS": 3, "AZ ÖRNEK": 4, "TERS": 5}
    counts, body, best = {}, ["| kural | ne | test | son 3 yıl | son 1 yıl | karar |", "|---|---|---|---|---|---|"], {}
    for rid in sorted(titles, key=lambda x: int(x.split("-")[1])):
        tests = by.get(rid, [])
        if tests:
            for n, r in enumerate(tests):
                body.append(f"| {rid if n == 0 else '″'} | {titles[rid] if n == 0 else ''} | {r.what} | {cell(r)} | **{r.verdict}** |")
            v = min((r.verdict for r in tests), key=lambda k: rank.get(k, 9))
        else:
            body.append(f"| {rid} | {titles[rid]} | {REASONS.get(rid, 'ölçülmedi')} | — | — | ölçülmedi |")
            v = "ölçülmedi"
        best[rid] = v
        counts[v] = counts.get(v, 0) + 1
    good = [f"{k} ({v})" for k, v in best.items() if v in ("BAŞARILI", "UMUT")]
    lines = ["# M6: bütün kurallar, tek tek test", "",
             "Yöntem ve karar kuralı M4 / M5 ile aynı (`signals/sources/m45_all.py`, kod `signals/sources/m6_rules.py`). TOTAL kuralları BTC ile ölçüldü. "
             "Destek testleri, kırılımlar ve ikili tepe M4 / M5 katalogundaki ölçümden alındı.", "", "## Özet", "",
             " · ".join(f"{k}: {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])), "",
             "**Başarılı ve umut veren:** " + (", ".join(good) or "yok"), "", "## Kural kural", ""] + body
    lines += ["", "## Testler (ham)", "", "| test | ne | son 3 yıl | son 1 yıl | karar | not |", "|---|---|---|---|---|---|"]
    lines += [f"| {k} | {r.what} | {cell(r)} | {r.verdict} | {r.extra} |" for k, r in R.items()]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT, counts)


if __name__ == "__main__":
    main()
