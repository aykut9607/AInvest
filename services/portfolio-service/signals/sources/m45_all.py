r"""Every M4 / M5 rule, one verdict each (signals/rules/another_source/M4.md, M5.md) -> signals/reports/m45-katalog.md.

Data: Binance BTCUSDT perp 5m 27.11.2023-27.11.2026 (+ its OI / funding / long-short ratio archive), Binance BTCUSDT spot 1d from 2017 for the
rules that need years (cycles, drawdowns, weekly legs), CME S&P future (Yahoo) for M4-128. Each test has a control:
  rate vs expectation  - the random-walk probability of the same target before the same stop, per event (fib games, breakouts, SFP);
  rate vs control set  - the same rule at control levels / times (random fib ratios, the period's open, other weekdays ...);
  mean vs control set  - returns after the event vs after the control events;
  matched distance     - how often ANY day reaches the same % distance in the same time.
z: binomial for rate vs expectation, two-proportion for two sets, Welch t for means (24 h windows sampled hourly: t / sqrt 24).
Verdict (the same rule everywhere): BAŞARILI = z >= 2 in the direction the rule claims over the last 3 years AND the same direction in the
last year (>= 10 events) AND, for a trade rule, mean R > 0 in both; UMUT = z >= 1.5 and the last year the same way; TERS = z <= -2;
ŞANS = the rest; AZ ÖRNEK = < 20 events in 3 years. Rules that are not trade signals (risk / discipline) or need data we do not have are
listed with the reason.

  .\venv\Scripts\python.exe -m signals.sources.m45_all       (~3 min)
"""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.download import RAW_DIR
from signals.data.perp_frames import frame, load_5m
from signals.sources import m4_rules as m4
from signals.sources.m4_visuals import asset_frame, atr, pivots, rsi, spot_frame, zigzag

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "m45-katalog.md"
RULES = ROOT / "rules" / "another_source"


# ------------------------------------------------------------------------------------------------ statistics

@dataclass
class Res:
    what: str          # what was measured, one line
    n3: int = 0
    o3: float = np.nan          # observed (rate or mean %)
    c3: float = np.nan          # control / expectation
    z3: float = np.nan
    n1: int = 0
    o1: float = np.nan
    c1: float = np.nan
    r3: float | None = None          # mean R (trade rules)
    r1: float | None = None
    unit: str = "%"          # "%" rate, "ret" mean return %
    sign: int = 1          # the direction the rule claims (+1: observed above control)
    extra: str = ""
    verdict: str = field(default="")


def _z_exp(x, p):
    x, p = np.asarray(x, float), np.asarray(p, float)
    v = (p * (1 - p)).sum()
    return (x.sum() - p.sum()) / np.sqrt(v) if len(x) >= 5 and v > 0 else np.nan


def _z_two(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 5 or len(b) < 5:
        return np.nan
    p = (a.sum() + b.sum()) / (len(a) + len(b))
    se = np.sqrt(p * (1 - p) * (1 / len(a) + 1 / len(b)))
    return (a.mean() - b.mean()) / se if se > 0 else np.nan


def _t_two(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    if len(a) < 5 or len(b) < 5:
        return np.nan
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return (a.mean() - b.mean()) / se if se > 0 else np.nan


def res_exp(df: pd.DataFrame, x: str, p: str, last, what: str, sign: int = 1, r: str | None = None) -> Res:
    """Rate of x (0/1) vs the per-event expectation p."""
    a, b = df, df[df.time >= last]
    out = Res(what, len(a), 100 * a[x].mean(), 100 * a[p].mean(), _z_exp(a[x], a[p]), len(b), 100 * b[x].mean(), 100 * b[p].mean(), sign=sign)
    if r:
        out.r3, out.r1 = float(a[r].mean()), float(b[r].mean())
    return out


def res_two(a: pd.DataFrame, b: pd.DataFrame, x: str, last, what: str, sign: int = 1, r: str | None = None) -> Res:
    """Rate of x in set a vs in the control set b."""
    a1, b1 = a[a.time >= last], b[b.time >= last]
    out = Res(what, len(a), 100 * a[x].mean(), 100 * b[x].mean(), _z_two(a[x], b[x]), len(a1), 100 * a1[x].mean(), 100 * b1[x].mean(),
              sign=sign, extra=f"kontrol n {len(b)}")
    if r:
        out.r3, out.r1 = float(a[r].mean()), float(a1[r].mean())
    return out


def res_mean(a: pd.Series, b: pd.Series, last, what: str, sign: int = 1, overlap: float = 1.0) -> Res:
    """Mean of a vs mean of the control b (both in %, indexed by time); overlap: t divided by sqrt(overlap)."""
    a, b = a.dropna(), b.dropna()
    a1, b1 = a[a.index >= last], b[b.index >= last]
    return Res(what, len(a), a.mean(), b.mean(), _t_two(a, b) / np.sqrt(overlap), len(a1), a1.mean(), b1.mean(), unit="ret", sign=sign,
               extra=f"kontrol n {len(b)}")


def res_resid(a: pd.DataFrame, b: pd.DataFrame, x: str, p: str, last, what: str, sign: int = 1) -> Res:
    """Two sets, each event's outcome minus its own random-walk expectation (so a set that starts closer to its target gets no credit)."""
    ra, rb = a[x] - a[p], b[x] - b[p]
    a1, b1 = a[a.time >= last], b[b.time >= last]
    return Res(what, len(a), 100 * ra.mean(), 100 * rb.mean(), _t_two(ra, rb), len(a1), 100 * (a1[x] - a1[p]).mean(), 100 * (b1[x] - b1[p]).mean(),
               sign=sign, extra=f"b n {len(b)}; değerler sonuç − rastgele beklenti (puan)")


def verdict(r: Res) -> str:
    if r.n3 < 20 or np.isnan(r.z3):
        return "AZ ÖRNEK"
    z = r.sign * r.z3
    d1 = r.sign * (r.o1 - r.c1) if r.n1 >= 10 and not np.isnan(r.o1) else np.nan
    r_ok = r.r3 is None or (r.r3 > 0 and (r.r1 or 0) > 0)
    if z >= 2 and d1 > 0 and r_ok:
        return "BAŞARILI"
    if z >= 2 and d1 > 0:
        return "İSABET VAR, R EKSİ"
    if z >= 1.5 and (np.isnan(d1) or d1 > 0):
        return "UMUT"
    if z <= -2:
        return "TERS"
    return "ŞANS"


def cell(r: Res) -> str:
    f = (lambda v: f"%{v:.0f}") if r.unit == "%" else (lambda v: f"{v:+.2f} %")
    s = f"{r.n3} · {f(r.o3)} (kontrol {f(r.c3)}) · z {r.z3:+.1f}"
    s1 = f"{r.n1} · {f(r.o1)} ({f(r.c1)})" if r.n1 else "—"
    if r.r3 is not None:
        s += f" · R {r.r3:+.2f}"
        s1 += f" · R {r.r1:+.2f}" if r.r1 is not None and not np.isnan(r.r1) else ""
    return f"{s} | {s1}"


# ------------------------------------------------------------------------------------------------ data

class Data:
    def __init__(self):
        self.b = load_5m("BTCBN")
        self.H, self.H4, self.D = frame(self.b, "1h"), frame(self.b, "4h"), frame(self.b, "1d")
        self.last = self.H.index[-1] - pd.Timedelta(days=365)
        self.SD = spot_frame("1d")
        self.SW = spot_frame("1w")
        self.SM = spot_frame("1M")


# ------------------------------------------------------------------------------------------------ family 1: the fib game

def family1(d: Data) -> dict[str, Res]:
    T = m4.run(d.b)
    A = T[(T.plan == "m4") & (T.system == "m4")].copy()
    O = T[(T.plan == "ours") & (T.system == "ours")].groupby(["frame", "variant", "j", "sd"]).r.first()
    A["r_ours"] = O.reindex(pd.MultiIndex.from_frame(A[["frame", "variant", "j", "sd"]])).to_numpy()
    A["tp1"] = A.tp1.astype(float)
    # tags known at the entry
    D, H = d.D, d.H
    sma = D.close.rolling(50).mean()
    up = (D.close > sma).shift(1)          # the last completed day
    day = A.time.dt.floor("D")
    A["trend"] = up.reindex(day).to_numpy()
    A["aligned"] = np.where(A.sd == 1, A.trend == True, A.trend == False)          # noqa: E712
    cross = (D.close > sma).astype(int).diff().fillna(0).ne(0)
    age = (~cross).groupby(cross.cumsum()).cumcount()          # days since the last cross of the 50-day mean
    A["age"] = age.shift(1).reindex(day).to_numpy()
    H4 = d.H4
    eff = (H4.close - H4.close.shift(30)).abs() / H4.close.diff().abs().rolling(30).sum()
    A["eff"] = eff.shift(1).reindex(A.time.dt.floor("4h")).to_numpy()
    share = (H.buy_volume / H.volume).shift(1)
    A["buy_share"] = share.reindex(A.time.dt.floor("h")).to_numpy()
    A["conf"] = confluence_tags(d, A)
    last = d.last
    rel = A[A.variant == "relong"]
    out = {}
    for v, what in (("relong", "relong limiti 0,212, stop −0,412, M4 planı; TP1 stoptan önce"),
                    ("relong+sfp", "yarım 0,212 + yarım SFP −0,112"),
                    ("confirm", "relong'a değdikten sonra alt dilimde 0,212 üstü kapanışla giriş"),
                    ("golden", "golden 0,64 geri çekilmede limit")):
        out[f"A1_{v}"] = res_exp(A[A.variant == v], "tp1", "p_rw", last, what + " (15m + 1h + 4h, iki yön)", r="r")
    # relong vs golden (M5-18): R difference
    g = A[A.variant == "golden"]
    out["A1_relong_vs_golden"] = res_mean(rel.set_index("time").r, g.set_index("time").r, last,
                                          "R / işlem: relong girişi vs golden girişi (M4 R sistemi)", sign=1)
    out["A1_relong_vs_golden"].unit = "R"
    out["A1_limit_vs_confirm"] = res_mean(rel.set_index("time").r, A[A.variant == "confirm"].set_index("time").r, last,
                                          "R / işlem: limit girişi (relong) vs kapanışla giriş (onay)", sign=-1)
    out["A1_limit_vs_confirm"].unit = "R"
    rel = rel.assign(resid=rel.tp1 - rel.p_rw)
    al, co = rel[rel.aligned == True], rel[rel.aligned == False]          # noqa: E712
    out["A1_aligned"] = diff_res(al, co, last, "relong, 1d trend yönünde (kapanış 50 günlük ortalamanın o tarafında) vs ters; TP1 − beklenen")
    old = rel[(rel.sd == 1) & (rel.trend == False) & (rel.age >= 34)]          # noqa: E712
    young = rel[(rel.sd == 1) & (rel.trend == False) & (rel.age < 34)]          # noqa: E712
    out["A1_trend_age"] = diff_res(old[old.frame != "15m"], young[young.frame != "15m"], last,
                                   "long relong (1h, 4h) yaşlı düşüşte (≥ 34 gün) vs genç düşüşte; TP1 − beklenen")
    f15 = rel[rel.frame == "15m"]
    out["A1_range"] = diff_res(f15[f15.eff >= 0.25], f15[f15.eff < 0.25], last,
                               "15m relong, 4h verimlilik ≥ 0,25 (trend) vs < 0,25 (yatay); TP1 − beklenen")
    out["A1_conf"] = diff_res(rel[rel.conf], rel[~rel.conf], last,
                              "relong girişi %0,3 yakınında test edilmemiş günlük POC / önceki hafta–ay tepe–dip var vs yok")
    sh = rel[rel.sd == -1]
    out["A1_buy_at_reshort"] = diff_res(sh[sh.buy_share >= 0.6], sh[sh.buy_share < 0.6], last,
                                        "reshort'ta (short) giriş saatinde alıcı payı ≥ %60 vs değil; TP1 − beklenen")
    for name, thr in (("A1_min15", 1.5), ("A1_min2", 2.0)):
        ok = rel[[plan_r(row) >= thr for row in rel.itertuples()]]
        out[name] = res_exp(ok, "tp1", "p_rw", last, f"relong, yalnız M4 planının net R'si ≥ {thr} olanlar (M4 planı en çok ~1,8R: 2R'yi hiçbir kurulum karşılamıyor)", r="r")
    # R systems compared on the same trades
    out["A1_systems"] = res_mean(rel.set_index("time").r, rel.set_index("time").r_ours, last,
                                 "aynı relong işlemleri: M4 R sistemi + planı vs bizim R + uzak plan (R / işlem)", sign=1)
    out["A1_systems"].unit = "R"
    out.update(plan_variants(d, rel))
    return out


def diff_res(a: pd.DataFrame, b: pd.DataFrame, last, what: str, sign: int = 1) -> Res:
    """Two subsets of fib-game trades: TP1 rate minus its expectation, a vs b (Welch t on the residuals)."""
    ra, rb = a.tp1 - a.p_rw, b.tp1 - b.p_rw
    a1, b1 = a[a.time >= last], b[b.time >= last]
    out = Res(what, len(a), 100 * ra.mean(), 100 * rb.mean(), _t_two(ra, rb), len(a1), 100 * (a1.tp1 - a1.p_rw).mean(),
              100 * (b1.tp1 - b1.p_rw).mean(), sign=sign, extra=f"b n {len(b)}; değerler TP1 − rastgele beklenti (puan)")
    out.r3, out.r1 = float(a.r.mean()), float(a1.r.mean()) if len(a1) else np.nan
    return out


def plan_r(row) -> float:
    s = {"side": row.sd, "zero": row.zero, "one": row.one}
    risk = abs(row.entry - row.stop) / row.entry * 100
    gross = sum(w * abs(m4.level(s, m4.LV[n]) - row.entry) / row.entry * 100 for n, w in m4.M4_PLAN)
    return (gross - 0.1) / (risk + 0.1)


def confluence_tags(d: Data, A: pd.DataFrame) -> np.ndarray:
    """Entry within 0.3 % of an untested daily POC, or of the previous week's / month's high or low (all known at the entry)."""
    P = m4.period_pocs(d.b, "D")
    H = d.H
    hi, lo = H.high.to_numpy(), H.low.to_numpy()
    first = []
    for p in P.itertuples():
        i0 = int(H.index.searchsorted(p.end))
        hit = np.flatnonzero((lo[i0:] <= p.poc) & (hi[i0:] >= p.poc))
        first.append(H.index[i0 + hit[0]] if len(hit) else pd.Timestamp.max.tz_localize("UTC"))
    P["first"] = first
    W = d.D.resample("W-MON", label="left", closed="left").agg({"high": "max", "low": "min"})
    M = d.D.resample("MS").agg({"high": "max", "low": "min"})
    tags = []
    for t, px in zip(A.time, A.entry):
        near = lambda x: abs(x - px) / px <= 0.003          # noqa: E731
        nk = P[(P.end <= t) & (P["first"] > t) & (P.end > t - pd.Timedelta(days=30))]
        ok = bool(nk.poc.map(near).any())
        w = W[W.index + pd.Timedelta(days=7) <= t].tail(1)
        m_ = M[M.index + pd.offsets.MonthBegin(1) <= t].tail(1)
        for X in (w, m_):
            if len(X):
                ok = ok or near(X.high.iloc[0]) or near(X.low.iloc[0])
        tags.append(ok)
    return np.array(tags)


def simulate(B, side, j, fills, stop, targets, be_after, trail, life, system):
    """General trade: fills [(price, weight of the planned size)], the first filled at 5m candle j, the rest when touched before any
    target; targets [(price, weight)]; after target number be_after the stop goes to break-even (M4: + fees), with trail also to the
    previous target after each later one. R = net P&L / risk of the planned average (M4 system: fees inside the risk)."""
    fee = 0.10 if system == "m4" else 0.11
    planned = sum(p * w for p, w in fills) / sum(w for p, w in fills)
    risk = abs(planned - stop) / planned * 100
    qty, avg = fills[0][1], fills[0][0]          # open size and its average price (exits do not change the average)
    pending = list(fills[1:])
    pnl, stage, k = 0.0, 0, j
    end = min(len(B.c), j + life)
    while k < end and qty > 1e-9:
        if stage == 0:
            for p, w in list(pending):
                if (B.l[k] <= p) if side == 1 else (B.h[k] >= p):
                    avg = (avg * qty + p * w) / (qty + w)
                    qty += w
                    pending.remove((p, w))
        if (B.l[k] <= stop) if side == 1 else (B.h[k] >= stop):
            px = stop if ((B.o[k] > stop) if side == 1 else (B.o[k] < stop)) else B.o[k]
            pnl += qty * side * (px - avg) / avg * 100
            qty = 0
            break
        while stage < len(targets) and k > j:
            tp, w = targets[stage]
            if not ((B.h[k] >= tp) if side == 1 else (B.l[k] <= tp)):
                break
            q = min(w, qty)
            pnl += q * side * (tp - avg) / avg * 100
            qty -= q
            stage += 1
            pending = []
            if stage == be_after:
                stop = avg * (1 + side * fee / 100) if system == "m4" else avg
            elif trail and stage > be_after:
                stop = targets[stage - 2][0]
        k += 1
    if qty > 1e-9:
        pnl += qty * side * (B.c[min(k, len(B.c) - 1)] - avg) / avg * 100
    filled = sum(w for p, w in fills) - sum(w for p, w in pending)
    return (pnl - fee * filled) / (risk + fee) if system == "m4" else (pnl - fee * filled) / risk


def plan_variants(d: Data, rel: pd.DataFrame) -> dict[str, Res]:
    """Exit / entry variants on the same relong trades (M4 R system), each vs M4's own plan (paired)."""
    B = m4.Bars(d.b)
    L = lambda s, r: s["zero"] + r * (s["one"] - s["zero"])          # noqa: E731
    lives = {"15m": 600, "1h": 2400, "4h": 9600}
    plans = {
        "base": (lambda s: [(L(s, 0.722), .1), (L(s, 0.902), .2), (L(s, 1.236), .3), (L(s, 1.618), .2), (L(s, 1.952), .2)], 2, False, None),
        "M4-18": (lambda s: [(L(s, 0.902), .5), (L(s, 1.236), .25), (L(s, 1.618), .125), (L(s, 1.952), .125)], 1, False, None),
        "M4-R13": (lambda s: [(L(s, 0.902), .1), (L(s, 1.236), .2), (L(s, 1.618), .3), (L(s, 2.618), .0), (L(s, 4.618), .4)], 1, True, None),
        "M4-R17": (lambda s: [(L(s, 0.722), .1), (L(s, 0.902), .2), (L(s, 1.236), .25), (L(s, 1.618), .2)], 2, True, None),
        "M4-78": (lambda s: [(L(s, 0.902), .2), (L(s, 1.236), .3), (L(s, 1.618), .25), (L(s, 1.952), .25)], 1, False, None),
        "M5-23": (lambda s: [(L(s, 0.722), .1), (L(s, 0.902), .2), (L(s, 1.236), .35), (L(s, 1.618), .35)], 2, False, None),
        "M4-44": (lambda s: [(L(s, 0.722), .1), (L(s, 0.902), .2), (L(s, 1.236), .3), (L(s, 1.618), .2), (L(s, 1.952), .2)], 2, False, "1.5%"),
        "M4-R19": (lambda s: [(L(s, 0.722), .1), (L(s, 0.902), .2), (L(s, 1.236), .3), (L(s, 1.618), .2), (L(s, 1.952), .2)], 2, False, "grid"),
    }
    rows = []
    for t in rel.itertuples():
        s = {"side": t.sd, "zero": t.zero, "one": t.one}
        rec = {"time": t.time}
        for name, (tg, be, trail, mode) in plans.items():
            stop = L(s, -0.412)
            fills = [(t.entry, 1.0)]
            j = t.j
            if mode == "1.5%":
                stop = t.entry * (1 - t.sd * 0.015)
            if mode == "grid":
                fills = [(L(s, 0.212), 1 / 6), (L(s, 0.164), 2 / 6), (L(s, 0.116), 3 / 6)]
            rec[name] = simulate(B, t.sd, j, fills, stop, tg(s), be, trail, lives[t.frame], "m4")
        rows.append(rec)
    V = pd.DataFrame(rows).set_index("time")
    out = {}
    what = {"M4-18": "her TP'de kalanın yarısı (TP1 %50, TP2 %25, TP3 %12,5, MS %12,5)",
            "M4-R13": "TP1 %10, TP2 %20, TP3 %30, kalan %40 4,618'e kadar, her TP'de stop bir öncekine",
            "M4-R17": "%75 hedeflerde, %25 hiç kapanmaz (stop izleyerek, ömür sonuna kadar)",
            "M4-78": "Scalp TP1 atlanır (TP1 %20, TP2 %30, TP3 %25, MS %25)",
            "M5-23": "Scalp TP1 %10, TP1 %20, kalan TP2 / TP3",
            "M4-44": "stop girişin %1,5 ötesi (fib stopu yerine)",
            "M4-R19": "bölgeye 3 kademe doğrusal giriş (0,212 / 0,164 / 0,116, 1:2:3)"}
    for name, txt in what.items():
        r = res_mean(V[name], V["base"], d.last, f"{txt} vs M4'ün planı; aynı relong işlemleri, R / işlem", sign=1)
        r.unit = "R"
        r.r3, r.r1 = float(V[name].mean()), float(V[name][V.index >= d.last].mean())
        out[f"P_{name}"] = r
    return out


# ------------------------------------------------------------------------------------------------ family 2: fib levels

def family2(d: Data) -> dict[str, Res]:
    out = {}
    rng = np.random.default_rng(7)
    rows, ctl, eq, dep = [], [], [], []
    for fname in ("15m", "1h", "4h"):
        F = frame(d.b, fname)
        S = m4.setups(F)
        rows += m4.level_reactions(F, S, m4.m4_levels)
        ctl += m4.level_reactions(F, S, m4.random_levels, rng=rng)
        eq += m4.eq_to_golden(F, S)
        dep += depth_reactions(F, S)
    R, C, E, P = (pd.DataFrame(x) for x in (rows, ctl, eq, dep))
    out["A2"] = res_two(R, C, "react", d.last, "M4'ün TP seviyelerine (0,722…1,952) ilk dönüşte 1 ATR tepki vs aynı bacakta rastgele oranlar")
    up = R[R.ratio > 1]
    out["A2_up"] = res_two(up, C[C.ratio > 1], "react", d.last, "yalnız 1'in ötesindeki uzantı TP'leri (1,236 / 1,618 / 1,952) vs rastgele > 1")
    out["A3"] = res_exp(E, "hit", "exp", d.last, "0,5'in ötesinde kapanıştan sonra golden'ın uzak kenarına yeni uçtan önce ulaşma")
    for cls, what in (("golden", "golden'a (0,618–0,786) değip 0,5'in ötesine dönen geri çekilme"),
                      ("relong", "relong'a (0,788–1) değip 0,5'in ötesine dönen geri çekilme")):
        X = P[P.cls == cls]
        out[f"A3_{cls}"] = res_exp(X, "hit", "exp", d.last, what + " → yeni uç, dönülen dibe inmeden")
    return out


def depth_reactions(F: pd.DataFrame, S: list[dict]) -> list[dict]:
    """M4-88 / M4-98: a pullback that reached golden (coordinate 0.214-0.382) or relong (0-0.212), then a close back beyond 0.5:
    does price make a new extreme beyond 1 before returning to the pullback's deepest point? Expected: (close - min) / (1 - min)."""
    hi, lo, cl = F.high.to_numpy(), F.low.to_numpy(), F.close.to_numpy()
    out = []
    for s in S:
        side, one, zero = s["side"], s["one"], s["zero"]
        c = lambda p: (p - zero) / (one - zero)          # noqa: E731  coordinate of a price
        deep = None
        for t in range(s["ready"], min(len(F), s["ready"] + 120)):
            if (hi[t] > one) if side == 1 else (lo[t] < one):
                break
            ext = lo[t] if side == 1 else hi[t]
            if c(ext) < 0:
                break          # beyond the 0: another game
            deep = ext if deep is None else (min(deep, ext) if side == 1 else max(deep, ext))
            if deep is not None and c(deep) <= 0.382 and c(cl[t]) > 0.5:
                cls = "golden" if c(deep) > 0.212 else "relong"
                exp = abs(cl[t] - deep) / abs(one - deep)
                res = None
                for j in range(t + 1, min(len(F), t + 241)):
                    if (lo[j] <= deep) if side == 1 else (hi[j] >= deep):
                        res = 0
                        break
                    if (hi[j] > one) if side == 1 else (lo[j] < one):
                        res = 1
                        break
                if res is not None:
                    out.append({"cls": cls, "hit": res, "exp": exp, "time": F.index[t]})
                break
    return out


# ------------------------------------------------------------------------------------------------ family 3: levels, volume, breakouts, SFP

def family3(d: Data) -> dict[str, Res]:
    out = {}
    H, last = d.H, d.last
    N = m4.npoc_tests(d.b, H)
    p1 = N[(N.test == 1) & (N.kind == "poc")]
    o1 = N[(N.test == 1) & (N.kind == "open")]
    out["nPOC_1"] = res_two(p1, o1, "react", last, "test edilmemiş günlük / haftalık POC'a ilk temasta %1 tepki vs dönemin açılış fiyatı")
    p2 = N[(N.test == 2) & (N.kind == "poc")]
    out["nPOC_2"] = res_two(p2, p1, "react", last, "POC'a ikinci temasta tepki vs ilk temasta", sign=-1)
    pd_ = p1[p1.period == "gün"]
    out["nPOC_age"] = res_two(pd_[pd_.age_h >= 72], pd_[pd_.age_h < 24], "react", last, "günlük nPOC ≥ 3 gün beklemiş vs < 1 gün; ilk temasta tepki")
    fr = N[N.test == 0]
    out["front_run"] = res_two(fr[(fr.kind == "poc") & (fr.period == "hafta")], fr[(fr.kind == "open") & (fr.period == "hafta")], "react", last,
                               "haftalık POC'a %0,3 yaklaşıp değmeden %1 dönüş (front run) vs haftanın açılışı")
    T = touched(d)
    out["nPOC_taken"] = res_two(T[T.kind == "poc"], T[T.kind == "open"], "hit", last, "günlük POC 30 gün içinde test edildi mi vs günün ortası (tepe + dip) / 2")
    out["nPOC_overlap"] = overlap_probe(d, N)
    out["prev_poc_dir"] = prev_poc_direction(d)
    W = m4.wick_fill(H)
    W["hit"] = W.fill.astype(float)
    Wc = W.assign(hit=W.ctl.astype(float))
    out["wick"] = res_two(W, Wc, "hit", last, "1h ≥ %0,5 fitilin ucu 7 günde yeniden test vs gövdenin öbür yanında aynı uzaklık")
    big = W[W.w >= 0.02]
    out["wick_big"] = res_two(big, big.assign(hit=big.ctl.astype(float)), "hit", last, "≥ %2 fitiller (çöküş fitili) aynı ölçü")
    L = m4.level_tests(H)
    L["hold"] = L.hold.astype(float)
    L = L.dropna(subset=["hold_t"])          # target and break both by touch: fair against each event's random-walk expectation
    t1, t2, t3 = L[L.test == 1], L[L.test == 2], L[L.test >= 3]
    out["test2"] = res_resid(t2, t1, "hold_t", "p", last, "1h pivot seviyesinin 2. testinde tutma vs 1. testte")
    out["test3"] = res_resid(L[L.test == 3], t1, "hold_t", "p", last, "3. testte tutma vs 1. testte")
    out["test3p"] = res_resid(t3, t1, "hold_t", "p", last, "3+ testte tutma vs 1. testte")
    out["test_red"] = res_resid(L[(L.side == 1) & L.against], L[(L.side == 1) & ~L.against], "hold_t", "p", last,
                                "destek testinde mum kırmızı kapandıysa tutma vs yeşil kapandıysa")
    K = m4.breakouts(H, d.H4, frame(d.b, "12h"))
    K["p"] = 1 / 3
    K["win"] = K.win.astype(float)
    base = K[K.entry == "1h kapanış"]
    for name, key in (("brk_1h", "1h kapanış"), ("brk_vol", "1h hacimli"), ("brk_4h", "4h kapanış"), ("brk_12h", "12h kapanış"),
                      ("brk_retest", "yeniden test")):
        out[name] = res_exp(K[K.entry == key], "win", "p", last, f"1h pivot kırılımı, giriş: {key}; 2R hedef / 0,5 ATR stop", r="r")
    out["brk_4h_vs"] = res_two(K[K.entry == "4h kapanış"], base, "win", last, "4h kapanış onaylı giriş vs ilk 1h kapanış")
    vol_bids = set(K[K.entry == "1h hacimli"].bid)
    out["brk_vol_vs"] = res_two(base[base.bid.isin(vol_bids)], base[~base.bid.isin(vol_bids)], "win", last,
                                "hacimli kırılım (≥ 2× ortalama) vs hacimsiz kırılım, aynı giriş")
    out["brk_body"] = res_two(base[base.body_atr >= 1], base[base.body_atr < 1], "win", last, "kırılım mumu gövdesi ≥ 1 ATR vs küçük")
    rt = K[(K.entry == "yeniden test") & (K.side == -1)]
    out["brk_sell"] = res_two(rt[rt.buy_share <= 0.4], rt[rt.buy_share > 0.4], "win", last,
                              "aşağı kırılım satıcı ağırlıklı (alıcı ≤ %40) iken yeniden test short'u vs değilken")
    b1 = base.assign(hit=base.retested.astype(float))
    out["brk_quiet"] = res_two(b1[b1.pre_vol < 0.8], b1[b1.pre_vol >= 1.2], "hit", last,
                               "kırılımdan önce hacim düşük (son 20 mum / önceki 100 < 0,8) iken yeniden test olma oranı vs yüksek")
    out["brk_1d3"] = daily_three_closes(d)
    out.update(sfp_probes(d))
    out.update(va_probes(d))
    out.update(period_level_probes(d))
    out["double_top"] = double_top(d)
    return out


def touched(d: Data) -> pd.DataFrame:
    H = d.H
    hi, lo = H.high.to_numpy(), H.low.to_numpy()
    rows = []
    mid = (d.D.high + d.D.low) / 2
    for p in m4.period_pocs(d.b, "D").itertuples():
        i0 = int(H.index.searchsorted(p.end))
        seg = slice(i0, min(len(H), i0 + 30 * 24))
        if p.start not in mid.index:
            continue
        for kind, x in (("poc", p.poc), ("open", mid[p.start])):
            rows.append({"kind": kind, "hit": float(((lo[seg] <= x) & (hi[seg] >= x)).any()), "time": p.end})
    return pd.DataFrame(rows)


def overlap_probe(d: Data, N: pd.DataFrame) -> Res:
    """M4-124 / M4-107: daily nPOC within 0.3 % of a weekly POC or of the previous day's low / high vs other daily nPOCs (first touch)."""
    P = m4.period_pocs(d.b, "D")
    Wk = m4.period_pocs(d.b, "W-MON")
    D = d.D
    rows = []
    for p in P.itertuples():
        w = Wk[(Wk.end <= p.end) & (Wk.end > p.end - pd.Timedelta(days=60))]
        prev = D[D.index < p.start].tail(1)
        near = bool((w.poc.sub(p.poc).abs() / p.poc <= 0.003).any())
        if len(prev):
            near = near or abs(prev.low.iloc[0] - p.poc) / p.poc <= 0.003 or abs(prev.high.iloc[0] - p.poc) / p.poc <= 0.003
        tt = m4.touches(d.H, p.poc, p.end, 30, max_tests=1)
        if tt:
            rows.append({"near": bool(near), **tt[0]})
    X = pd.DataFrame(rows)
    return res_two(X[X.near], X[~X.near], "react", d.last, "günlük nPOC haftalık POC / önceki gün dibi–tepesiyle çakışık vs değil; ilk temasta tepki")


def prev_poc_direction(d: Data) -> Res:
    """M4-68 / M4-05: the day opens above yesterday's POC -> the day closes up (vs days opening below)."""
    P = m4.period_pocs(d.b, "D").set_index("start")
    D = d.D.copy()
    D["prev_poc"] = P.poc.shift(1).reindex(D.index.floor("D")).to_numpy()
    D = D.dropna(subset=["prev_poc"])
    D["hit"] = (D.close > D.open).astype(float)
    D["time"] = D.index
    return res_two(D[D.open > D.prev_poc], D[D.open <= D.prev_poc], "hit", d.last, "gün dünün POC'u üstünde açıldı → gün artıda kapandı vs altında açılan")


def daily_three_closes(d: Data) -> Res:
    """M4-99: a 1d pivot high (spot, 2017-) broken; entry after three daily closes above it vs the first close; 2R / 0.5 ATR stop."""
    D = d.SD
    hi, lo, cl, a = D.high.to_numpy(), D.low.to_numpy(), D.close.to_numpy(), atr(D)
    rows = []
    for i in np.flatnonzero(pivots(hi, 5, False)):
        x = hi[i]
        k = next((t for t in range(i + 6, min(len(D), i + 120)) if cl[t] > x), None)
        if k is None:
            continue
        stop = x - 0.5 * a[i]
        for name, e in (("1", k), ("3", k + 2 if k + 2 < len(D) and (cl[k:k + 3] > x).all() else None)):
            if e is None or cl[e] <= stop:
                continue
            tgt = cl[e] + 2 * (cl[e] - stop)
            res = next(((0 if lo[j] <= stop else 1) for j in range(e + 1, min(len(D), e + 120)) if lo[j] <= stop or hi[j] >= tgt), None)
            if res is not None:
                rows.append({"k": name, "win": float(res), "time": D.index[e]})
    X = pd.DataFrame(rows)
    return res_two(X[X.k == "3"], X[X.k == "1"], "win", d.SD.index[-1] - pd.Timedelta(days=365),
                   "BTC spot 1d: kırılımdan sonra 3 günlük kapanışla giriş vs ilk kapanış; 2R hedef")


def sfp_probes(d: Data) -> dict[str, Res]:
    """SFP of a pivot (5 / 5) on 1h / 4h / 1d perp: the first candle beyond it that closes back inside; entry at its close, stop beyond
    its wick + 0.1 %, 2R target; expectation 1/3. Fresh = no earlier touch; confirmed (M5-86) = the next candle closes beyond the SFP
    candle's other end, entry there."""
    out = {}
    rows = []
    for fname, F in (("1h", d.H), ("4h", d.H4), ("1d", d.D)):
        hi, lo, cl = F.high.to_numpy(), F.low.to_numpy(), F.close.to_numpy()
        for side, piv, arr in ((-1, pivots(hi, 5, False), hi), (1, pivots(lo, 5, True), lo)):          # SFP of a high -> short
            for i in np.flatnonzero(piv):
                x = arr[i]
                touched_before = False
                for t in range(i + 6, min(len(F) - 2, i + 6 + 200)):
                    beyond = hi[t] > x if side == -1 else lo[t] < x
                    if not beyond:
                        near = abs((hi[t] if side == -1 else lo[t]) - x) / x <= 0.002
                        touched_before = touched_before or near
                        continue
                    back = cl[t] < x if side == -1 else cl[t] > x
                    if not back:
                        break          # a close beyond: broken, no SFP
                    wick = hi[t] if side == -1 else lo[t]
                    stop = wick * (1 - side * 0.001)
                    for kind, e in (("sfp", t), ("conf", t + 1 if ((cl[t + 1] < lo[t]) if side == -1 else (cl[t + 1] > hi[t])) else None)):
                        if e is None or (cl[e] - stop) * side <= 0:
                            continue
                        tgt = cl[e] + side * 2 * abs(cl[e] - stop)
                        res = None
                        for j in range(e + 1, min(len(F), e + 200)):
                            if (lo[j] <= stop) if side == 1 else (hi[j] >= stop):
                                res = 0
                                break
                            if (hi[j] >= tgt) if side == 1 else (lo[j] <= tgt):
                                res = 1
                                break
                        if res is not None:
                            rows.append({"frame": fname, "side": side, "kind": kind, "fresh": not touched_before, "win": float(res), "p": 1 / 3,
                                         "time": F.index[e], "r": 2.0 * res - (1 - res) - 0.11 / (100 * abs(cl[e] - stop) / cl[e])})
                    break
    S = pd.DataFrame(rows)
    s0 = S[S.kind == "sfp"]
    out["sfp_all"] = res_exp(s0, "win", "p", d.last, "pivot SFP'si (1h, 4h, 1d), kapanışta giriş, fitil ötesi stop, 2R", r="r")
    out["sfp_htf_long"] = res_exp(s0[(s0.frame != "1h") & (s0.side == 1)], "win", "p", d.last, "4h / 1d dip SFP'si long", r="r")
    out["sfp_fresh"] = res_two(s0[s0.fresh], s0[~s0.fresh], "win", d.last, "daha önce test edilmemiş uçta SFP vs test edilmiş seviyede")
    c = S[S.kind == "conf"]
    out["sfp_conf"] = res_exp(c, "win", "p", d.last, "SFP + sonraki mum SFP mumunun öbür ucunun ötesinde kapanış (onaylı), girişi orada", r="r")
    out["sfp_conf_vs"] = res_two(c, s0, "win", d.last, "onaylı SFP girişi vs bütün SFP girişleri")
    return out


def va_probes(d: Data) -> dict[str, Res]:
    """Daily value area (70 % of volume around the POC, 0.1 % bins, 5m candles) and the next day on 1h candles."""
    b, H = d.b, d.H
    tp = ((b.high + b.low + b.close) / 3).to_numpy()
    vol = b.volume.to_numpy()
    keys = b.index.floor("D")
    rows = []
    for key, idx in pd.Series(np.arange(len(b)), index=keys).groupby(level=0):
        ii = idx.to_numpy()
        if len(ii) < 200:
            continue
        p0 = b.open.iloc[ii[0]]
        bins = np.round(np.log(tp[ii] / p0) / 0.001)
        vb = pd.Series(vol[ii]).groupby(bins).sum().sort_index()
        poc_k = vb.idxmax()
        ks = list(vb.index)
        lo_i = hi_i = ks.index(poc_k)
        tot, acc = vb.sum(), vb[poc_k]
        while acc < 0.7 * tot and (lo_i > 0 or hi_i < len(ks) - 1):
            up = vb.iloc[hi_i + 1] if hi_i < len(ks) - 1 else -1
            dn = vb.iloc[lo_i - 1] if lo_i > 0 else -1
            if up >= dn:
                hi_i += 1
                acc += up
            else:
                lo_i -= 1
                acc += dn
        f = lambda k: p0 * np.exp(k * 0.001)          # noqa: E731
        rows.append({"day": key, "poc": f(poc_k), "vah": f(ks[hi_i]), "val": f(ks[lo_i])})
    V = pd.DataFrame(rows).set_index("day")
    hi, lo, cl, op = (H[x].to_numpy() for x in ("high", "low", "close", "open"))
    r80, rpp, rpos, rval = [], [], [], []
    for day, v in V.iterrows():
        nxt = day + pd.Timedelta(days=1)
        i0, i1 = int(H.index.searchsorted(nxt)), int(H.index.searchsorted(nxt + pd.Timedelta(days=1)))
        if i1 - i0 < 20:
            continue
        o = op[i0]
        # M5-16 / M5-45 / M5-06 "80 %": opens outside, two 1h closes inside -> the other edge before a close 0.2 % back outside
        for side, outside, edge, far in ((1, o < v.val, v.val, v.vah), (-1, o > v.vah, v.vah, v.val)):
            if not outside:
                continue
            for t in range(i0 + 1, i1):
                if ((cl[t] > edge and cl[t - 1] > edge) if side == 1 else (cl[t] < edge and cl[t - 1] < edge)):
                    exitp = edge * (1 - side * 0.002)
                    res = None
                    for j in range(t + 1, min(len(H), t + 25)):
                        if (lo[j] <= exitp) if side == 1 else (hi[j] >= exitp):
                            res = 0
                            break
                        if (hi[j] >= far) if side == 1 else (lo[j] <= far):
                            res = 1
                            break
                    if res is not None:
                        rk = abs(cl[t] - exitp) / cl[t] * 100
                        r80.append({"win": float(res), "p": abs(cl[t] - exitp) / abs(far - exitp), "time": H.index[t],
                                    "r": res * abs(far - cl[t]) / abs(cl[t] - exitp) - (1 - res) - 0.11 / rk})
                    break
        # M5-11 ping-pong: opens inside, first touch of an edge -> the other edge before a close 0.2 % beyond the touched edge
        if v.val < o < v.vah:
            for t in range(i0, i1):
                for side, edge, far in ((-1, v.vah, v.val), (1, v.val, v.vah)):
                    if (hi[t] >= edge) if side == -1 else (lo[t] <= edge):
                        exitp = edge * (1 - side * 0.002)
                        res = None
                        for j in range(t + 1, min(len(H), t + 25)):
                            if (lo[j] <= exitp) if side == 1 else (hi[j] >= exitp):
                                res = 0
                                break
                            if (hi[j] >= far) if side == 1 else (lo[j] <= far):
                                res = 1
                                break
                        if res is not None:
                            rpp.append({"win": float(res), "p": abs(edge - exitp) / abs(far - exitp), "time": H.index[t],
                                        "r": res * abs(far - edge) / abs(edge - exitp) - (1 - res) - 0.11 / 0.2})
                        break
                else:
                    continue
                break
        # M5-42 / M4-71: POC in the top third of the value area -> the next day trades down to the VAL (vs POC in the bottom third)
        pos = (v.poc - v.val) / (v.vah - v.val) if v.vah > v.val else np.nan
        reach_val = float((lo[i0:i1] <= v.val).any())
        rpos.append({"pos": pos, "hit": reach_val, "time": H.index[i0]})
        # M5-05: VAL broken by a 1h close, back up to it from below -> rejected (falls 1 % before a close 0.5 % above)
        for t in range(i0 + 1, i1):
            if cl[t - 1] < v.val and hi[t] >= v.val and (cl[:t][i0:] < v.val * 0.998).any():
                res = None
                for j in range(t + 1, min(len(H), t + 25)):
                    if hi[j] >= v.val * 1.005:
                        res = 0
                        break
                    if lo[j] <= v.val * 0.99:
                        res = 1
                        break
                if res is not None:
                    rval.append({"win": float(res), "p": 0.005 / 0.015, "time": H.index[t], "r": 2.0 * res - (1 - res) - 0.11 / 0.5})
                break
    out = {}
    A, P_, Q, R = (pd.DataFrame(x) for x in (r80, rpp, rpos, rval))
    out["va80"] = res_exp(A, "win", "p", d.last, "önceki günün VA'sı dışında açılış, iki 1h kapanış içeride → öbür kenar, kenarın %0,2 dışına inmeden (24 saat)", r="r")
    out["va_pp"] = res_exp(P_, "win", "p", d.last, "VA içinde açılış, bir kenara ilk temas → öbür kenar, kenarın %0,2 dışına çıkmadan", r="r")
    out["va_shape"] = res_two(Q[Q.pos >= 2 / 3], Q[Q.pos <= 1 / 3], "hit", d.last, "POC VA'nın üst üçte birinde → ertesi gün VAL'e iniş vs POC alt üçte birde")
    out["va_reject"] = res_exp(R, "win", "p", d.last, "VAL kapanışla kırıldı, alttan geri test → %1 düşüş, %0,5 üstüne çıkmadan", r="r")
    return out


def period_level_probes(d: Data) -> dict[str, Res]:
    """M5-67 / M4-48 / M4-55 / M4-22: previous day / week / month high, low (and week open, month close) as levels: first 1h touch after the
    period, %1 reaction vs a control level shifted 0.5-1.5 % (random side) from it."""
    H, D = d.H, d.D
    rng = np.random.default_rng(11)
    rows = []
    for rule, days, names in (("D", 2, ("high", "low")), ("W-MON", 10, ("high", "low", "open")), ("MS", 30, ("high", "low", "close"))):
        P = D.resample(rule, label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        step = {"D": pd.Timedelta(days=1), "W-MON": pd.Timedelta(days=7)}.get(rule)
        for start, p in P.iterrows():
            end = start + step if step is not None else start + pd.offsets.MonthBegin(1)
            for nm in names:
                x = p[nm]
                xc = x * (1 + rng.choice([-1, 1]) * rng.uniform(0.005, 0.015))
                for kind, lv in (("lvl", x), ("ctl", xc)):
                    tt = m4.touches(H, lv, end, days, max_tests=1)
                    if tt:
                        rows.append({"per": rule, "name": nm, "kind": kind, **tt[0]})
    X = pd.DataFrame(rows)
    out = {}
    for rule, key, what in (("D", "pd", "önceki gün tepe / dip"), ("W-MON", "pw", "önceki hafta tepe / dip / açılış"),
                            ("MS", "pm", "önceki ay tepe / dip / kapanış")):
        a, c = X[(X.per == rule) & (X.kind == "lvl")], X[(X.per == rule) & (X.kind == "ctl")]
        out[f"lvl_{key}"] = res_two(a, c, "react", d.last, f"{what}: ilk temasta %1 tepki vs %0,5–1,5 kaydırılmış kontrol seviye")
    return out


def double_top(d: Data) -> Res:
    """M4-122: double top / bottom on 1h: two pivots (5 / 5) within 0.3 %, 10-100 candles apart; the neckline (extreme between them) broken by
    a close -> target = neckline - (top - neckline), stop = top + 0.1 %; expectation = stop distance / (target + stop distances)."""
    H = d.H
    hi, lo, cl = H.high.to_numpy(), H.low.to_numpy(), H.close.to_numpy()
    rows = []
    for side, piv, arr, opp in ((-1, pivots(hi, 5, False), hi, lo), (1, pivots(lo, 5, True), lo, hi)):
        idx = np.flatnonzero(piv)
        for a_, b_ in zip(idx[:-1], idx[1:]):
            if not (10 <= b_ - a_ <= 100) or abs(arr[a_] - arr[b_]) / arr[a_] > 0.003:
                continue
            neck = opp[a_:b_].min() if side == -1 else opp[a_:b_].max()
            top = max(arr[a_], arr[b_]) if side == -1 else min(arr[a_], arr[b_])
            k = next((t for t in range(b_ + 6, min(len(H), b_ + 100)) if ((cl[t] < neck) if side == -1 else (cl[t] > neck))), None)
            if k is None or ((hi[b_:k].max() > top) if side == -1 else (lo[b_:k].min() < top)):
                continue
            stop = top * (1 - side * 0.001)
            tgt = neck + side * abs(top - neck)
            if (tgt - cl[k]) * side <= 0:
                continue
            res = None
            for j in range(k + 1, min(len(H), k + 241)):
                if (hi[j] >= stop) if side == -1 else (lo[j] <= stop):
                    res = 0
                    break
                if (lo[j] <= tgt) if side == -1 else (hi[j] >= tgt):
                    res = 1
                    break
            if res is not None:
                rr = abs(tgt - cl[k]) / abs(cl[k] - stop)
                rows.append({"win": float(res), "p": abs(cl[k] - stop) / abs(tgt - stop), "time": H.index[k],
                             "r": rr * res - (1 - res) - 0.11 / (100 * abs(cl[k] - stop) / cl[k])})
    return res_exp(pd.DataFrame(rows), "win", "p", d.last, "1h ikili tepe / dip, boyun kırılımında giriş, ölçülü hedef", r="r")


# ------------------------------------------------------------------------------------------------ family 4: calendar, candles, VWAP, derivatives

def family4(d: Data) -> dict[str, Res]:
    out = {}
    H, D, last = d.H, d.D, d.last
    r = H.close.pct_change() * 100
    hr = H.index.hour
    day = H.index.floor("D")
    asia = r[hr < 8].groupby(day[hr < 8]).sum()
    rest = r[hr >= 8].groupby(day[hr >= 8]).sum()
    out["asia"] = res_mean(asia, rest, last, "Asya seansının (00–08 UTC) günlük getirisi vs günün geri kalanı", sign=-1)
    us = r[(hr >= 13) & (hr < 21)].groupby(day[(hr >= 13) & (hr < 21)]).sum()
    j = pd.concat([asia, us], axis=1, keys=["a", "u"]).dropna()
    cc = j.a.corr(j.u)
    out["sessions_opp"] = Res("Asya ile ABD seansının aynı gün getirileri arasındaki ilişki (çekişme = eksi)", len(j), 100 * cc, 0.0,
                              cc * np.sqrt(len(j) - 2) / np.sqrt(1 - cc ** 2), 0, sign=-1, extra="değer = korelasyon × 100")
    # weekend (M5-26 / M5-92) and its control, M5-29, M5-69
    dow = D.index.day_of_week
    wk, ct = [], []
    for i in range(2, len(D) - 3):
        a2 = D.close.iloc[i] / D.close.iloc[i - 2] - 1
        n3 = D.close.iloc[i + 3] / D.close.iloc[i] - 1
        (wk if dow[i] == 6 else ct).append({"time": D.index[i], "hit": float(np.sign(a2) != np.sign(n3))})
    out["weekend"] = res_two(pd.DataFrame(wk), pd.DataFrame(ct), "hit", last, "Cmt+Paz yönü Pzt–Çar'da tersine döndü vs diğer günlerde 2 gün → 3 gün")
    s_rows, o_rows = [], []
    for dd in D.index[dow == 6]:
        h = H[(H.index >= dd + pd.Timedelta(hours=20)) & (H.index < dd + pd.Timedelta(hours=24))]
        w = D[(D.index > dd) & (D.index <= dd + pd.Timedelta(days=5))]
        if len(h) == 4 and len(w) == 5:
            s_rows.append({"time": dd, "hit": float(np.sign(h.close.iloc[-1] / h.open.iloc[0] - 1) == np.sign(w.close.iloc[-1] / w.open.iloc[0] - 1)),
                           "p": 0.5})
    out["sunday_week"] = res_exp(pd.DataFrame(s_rows), "hit", "p", last, "Pazar 20–24 UTC yönü = haftanın yönü (yazı-tura %50)")
    for k in np.flatnonzero(H.index.hour == 22):
        if k + 27 >= len(H):
            continue
        o, c3 = H.open.iloc[k], H.close.iloc[k + 2]
        mv = c3 / o - 1
        if abs(mv) < 0.015:
            continue
        nxt = H.iloc[k + 3:k + 27]
        back = ((c3 - nxt.low.min()) if mv > 0 else (nxt.high.max() - c3)) / abs(c3 - o)
        o_rows.append({"time": H.index[k], "sun": H.index[k].day_of_week == 6, "hit": float(back >= 0.5)})
    O = pd.DataFrame(o_rows)
    out["sunday_open"] = res_two(O[O.sun], O[~O.sun], "hit", last, "Pazar 22:00 UTC sonrası ≥ %1,5 hareketin yarısı 24 saatte geri vs diğer günler")
    out.update(daily_candles(d))
    out.update(spot_probes(d))
    out.update(vwap_probes(d))
    out.update(derivative_probes(d))
    return out


def daily_candles(d: Data) -> dict[str, Res]:
    D, last = d.D, d.last
    out = {}
    m = D.resample("MS").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    rows = []
    for i in range(1, len(m)):
        pl, ph = m.low.iloc[i - 1], m.high.iloc[i - 1]
        x = D[(D.index >= m.index[i]) & (D.index < m.index[i] + pd.offsets.MonthBegin(1))]
        b, a = (x.low < pl).to_numpy(), (x.high > ph).to_numpy()
        fl = int(np.argmax(b)) if b.any() else 10 ** 6
        fh = int(np.argmax(a)) if a.any() else 10 ** 6
        rows.append({"time": m.index[i], "up": m.close.iloc[i] > ph, "hit": float(fl < fh)})
    M = pd.DataFrame(rows)
    out["month_low"] = res_two(M[M.up], M, "hit", last, "önceki ayın tepesinin üstünde kapanan ay önce önceki ayın dibini test etti mi vs bütün aylar")
    cl, lo = D.close, D.low
    f10 = (cl.shift(-10) / cl - 1) * 100
    cb, wk = [], []
    for i in range(1, len(D) - 10):
        for lvl in range(10_000, 200_001, 10_000):
            if cl.iloc[i - 1] > lvl:
                if cl.iloc[i] < lvl:
                    cb.append((D.index[i], f10.iloc[i]))
                elif lo.iloc[i] < lvl:
                    wk.append((D.index[i], f10.iloc[i]))
    s = lambda x: pd.Series([v for _, v in x], index=[t for t, _ in x])          # noqa: E731
    out["round"] = res_mean(s(cb), s(wk), last, "10.000 $ katının altında günlük kapanış → 10 gün getirisi vs yalnız fitil", sign=-1)
    body, rng_ = (D.close - D.open).abs(), D.high - D.low
    up5 = D.close / D.close.shift(5) - 1 >= 0.05
    f5 = (D.close.shift(-5) / D.close - 1) * 100
    out["doji"] = res_mean(f5[up5 & (body <= 0.1 * rng_)], f5[up5], last, "5 günde ≥ %5 yükselişten sonra doji → 5 gün getirisi vs bütün o günler", sign=-1)
    lo_ = D.low.to_numpy()
    rows = []
    for i in range(len(D) - 15):
        rows.append({"time": D.index[i], "big": (D.close.iloc[i] / D.open.iloc[i] - 1) <= -0.05,
                     "v": (D.close.iloc[i + 1:i + 4] > D.open.iloc[i]).any(), "hit": float((lo_[i + 1:i + 15] < lo_[i]).any())})
    X = pd.DataFrame(rows)
    out["no_v"] = res_two(X[X.big & ~X.v], X, "hit", last, "≤ −%5 gün, 3 günde V yoksa 14 günde yeni dip vs herhangi bir gün")
    for fname, F, n in (("1d", D, 20), ("4h", d.H4, 30)):
        low_n = F.low.rolling(n).min().shift(1)
        rows = []
        for i in range(n + 1, len(F) - 12):
            if F.low.iloc[i] < low_n.iloc[i] < F.close.iloc[i]:
                conf = F.close.iloc[i + 1] > F.high.iloc[i]
                base_i = i + 1 if conf else i
                rows.append({"time": F.index[i], "conf": conf, "hit": float(F.close.iloc[base_i + 10] > F.close.iloc[base_i])})
        S = pd.DataFrame(rows)
        out[f"sfp_close_{fname}"] = res_two(S[S.conf], S[~S.conf], "hit", last,
                                            f"{fname}: {n} mumluk dibin SFP'si, ertesi mum SFP tepesinin üstünde kapanırsa 10 mum sonra yukarıda vs onaysız")
    return out


def spot_probes(d: Data) -> dict[str, Res]:
    """Spot BTC 2017- (the long-history rules). The 'last year' column = the last 365 days of spot data."""
    SD, SW, SM = d.SD, d.SW, d.SM
    last = SD.index[-1] - pd.Timedelta(days=365)
    out = {}
    w_rsi = rsi(SW.close)
    dd8 = pd.Series([(SW.low.iloc[i + 1:i + 9].min() / SW.close.iloc[i] - 1) * 100 if i + 8 < len(SW) else np.nan for i in range(len(SW))],
                    index=SW.index)
    out["rsi_weekly"] = res_mean(dd8[w_rsi >= 75], dd8[w_rsi.notna()], last,
                                 "haftalık RSI ≥ 75 → sonraki 8 haftanın en derin düşüşü vs bütün haftalar", sign=-1)
    h_rsi = rsi(d.H.close)
    f24 = (d.H.close.shift(-24) / d.H.close - 1) * 100
    out["rsi_70"] = res_mean(f24[h_rsi >= 70], f24[h_rsi.notna()], d.last, "1h RSI ≥ 70 → 24 saat getirisi vs bütün saatler", sign=-1, overlap=24)
    out["rsi_30"] = res_mean(f24[h_rsi <= 30], f24[h_rsi.notna()], d.last, "1h RSI ≤ 30 → 24 saat getirisi vs bütün saatler", sign=1, overlap=24)
    out["rsi_50_70"] = res_mean(f24[(h_rsi > 50) & (h_rsi < 70)], f24[h_rsi.notna()], d.last, "1h RSI 50–70 → 24 saat getirisi vs bütün saatler",
                                sign=1, overlap=24)
    mret = (SM.close / SM.open - 1) * 100
    q4 = mret[mret.index.month.isin([10, 11, 12])]
    out["season"] = res_mean(q4, mret[~mret.index.month.isin([10, 11, 12])], last, "Ekim–Aralık aylarının getirisi vs diğer aylar (spot 2017–)")
    ath = SD.high.cummax()
    ddn = SD.close / ath - 1
    f90 = (SD.close.shift(-90) / SD.close - 1) * 100
    out["drawdown"] = res_mean(f90[ddn <= -0.25], f90, last, "ATH'den ≥ %25 aşağıdayken → 90 gün getirisi vs bütün günler")
    out["pullback_golden"] = pullback_depth(SD, last)
    out.update(dip_probes(SD, last))
    out["btc_es"] = btc_es(d)
    out["rally_start"] = matched(SD, last, "rally")
    out["breakdown_back"] = matched(SD, last, "back")
    out["m_low3"] = month_confluence(SD, last)
    out["top_sfp"] = top_sfp(SD, last)
    out["m_tests"] = monthly_tests(SD, last)
    return out


def pullback_depth(SD, last) -> Res:
    """M4-112 / M4-91: 1d zigzag (20 %) up-leg A -> B, pullback C; continuation = the next high beyond B. Pullback into 0.5-0.786 vs < 0.5."""
    pts = zigzag(SD, 0.20)
    rows = []
    for u in range(len(pts) - 3):
        (ia, A, ta), (ib, B, tb), (ic, C, tc), (idd, D_, td) = pts[u:u + 4]
        if (ta, tb, tc) != ("L", "H", "L"):
            continue
        depth = (B - C) / (B - A)
        rows.append({"time": SD.index[ic], "depth": depth, "hit": float(D_ > B)})
    X = pd.DataFrame(rows)
    return res_two(X[(X.depth >= 0.5) & (X.depth <= 0.786)], X[X.depth < 0.5], "hit", last,
                   "spot 1d %20 bacak: 0,5–0,786 geri çekilmeden sonra yeni tepe vs < 0,5 geri çekilmeden sonra")


def dip_probes(SD, last) -> dict[str, Res]:
    """M4-131 / M4-65: big lows (25 % zigzag) that were an SFP of an earlier low (within 30 days, < 3 % below, closed above) vs all 8 % lows;
    M4-134: the next high beyond the first bounce, big lows vs all 8 % lows."""
    lo, hi, cl = SD.low.to_numpy(), SD.high.to_numpy(), SD.close.to_numpy()
    small = zigzag(SD, 0.08)

    def facts(i0, L):
        prior = lo[max(0, i0 - 30):max(0, i0 - 3)]
        sfp = float(len(prior) > 0 and prior.min() > L and (prior.min() - L) / prior.min() < 0.03 and cl[i0] > prior.min())
        seq = [p for p in small if p[0] > i0][:3]
        nxt = float(seq[2][1] > seq[0][1]) if len(seq) == 3 and seq[0][2] == "H" and seq[1][2] == "L" else np.nan
        return sfp, nxt

    rows = []
    big = {p[0] for p in zigzag(SD, 0.25) if p[2] == "L"}
    for i0, L, k in small:
        if k != "L":
            continue
        sfp, nxt = facts(i0, L)
        rows.append({"time": SD.index[i0], "big": i0 in big, "sfp": sfp, "nxt": nxt})
    X = pd.DataFrame(rows)
    out = {"dip_sfp": res_two(X[X.big].assign(hit=X.sfp), X.assign(hit=X.sfp), "hit", last, "büyük dip (%25) önceki dibin SFP'si mi vs bütün %8 dipler")}
    Y = X.dropna(subset=["nxt"])
    out["dip_cycle"] = res_two(Y[Y.big].assign(hit=Y.nxt), Y.assign(hit=Y.nxt), "hit", last,
                               "büyük dipten sonra ikinci tepe ilk tepkiyi geçti vs bütün %8 dipler")
    return out


def btc_es(d: Data) -> Res:
    btc, es = d.SD, asset_frame("ES", "1d")
    piv = pd.DatetimeIndex(es.index[pivots(es.low.to_numpy(), 10, True)].normalize())
    near = lambda t: bool(len(piv) and np.min(np.abs((piv - t.normalize()).days)) <= 7)          # noqa: E731
    lows = [p for p in zigzag(btc, 0.20) if p[2] == "L" and btc.index[p[0]] >= es.index[0] + pd.Timedelta(days=30)]
    span = btc.index[(btc.index >= es.index[0] + pd.Timedelta(days=30)) & (btc.index <= es.index[-1] - pd.Timedelta(days=15))]
    base = float(np.mean([near(t) for t in span]))
    X = pd.DataFrame({"time": [btc.index[p[0]] for p in lows], "hit": [float(near(btc.index[p[0]])) for p in lows], "p": base})
    return res_exp(X, "hit", "p", btc.index[-1] - pd.Timedelta(days=365), "BTC büyük dibinin ±7 gün içinde S&P dibi vs rastgele gün")


def matched(SD, last, kind) -> Res:
    """M5-38 (rally start revisited) and M4-141 (bounce back to the broken support) against how often ANY day reaches the same % in 30 / 120 days."""
    hi, lo, cl = SD.high.to_numpy(), SD.low.to_numpy(), SD.close.to_numpy()
    n = len(SD)
    horizon = 30 if kind == "rally" else 120
    fut_min = np.array([lo[i + 1:i + 1 + horizon].min() / cl[i] - 1 if i + horizon < n else np.nan for i in range(n)])
    fut_max = np.array([hi[i + 1:i + 1 + horizon].max() / cl[i] - 1 if i + horizon < n else np.nan for i in range(n)])
    rows = []
    if kind == "rally":          # a >= 15 % rise within 10 days from a 10-day low; from the top close, back to the start?
        for i in range(10, n - horizon - 10):
            j = i + int(np.argmax(cl[i:i + 10]))
            if lo[i] == lo[max(0, i - 10):i + 1].min() and cl[j] / lo[i] - 1 >= 0.15 and j > i:
                x = lo[i] / cl[j] - 1
                rows.append({"time": SD.index[j], "hit": float(fut_min[j] <= x), "p": float(np.mean(fut_min[~np.isnan(fut_min)] <= x))})
    else:          # a 1d pivot low broken by a close, price then >= 15 % below it: back up to the level within 120 days?
        for i in np.flatnonzero(pivots(lo, 5, True)):
            k = next((t for t in range(i + 6, min(n, i + 200)) if cl[t] < lo[i]), None)
            if k is None:
                continue
            m = next((t for t in range(k, min(n - horizon, k + 120)) if cl[t] <= lo[i] * 0.85), None)
            if m is None:
                continue
            x = lo[i] / cl[m] - 1
            rows.append({"time": SD.index[m], "hit": float(fut_max[m] >= x), "p": float(np.mean(fut_max[~np.isnan(fut_max)] >= x))})
    X = pd.DataFrame(rows).drop_duplicates("time")
    what = ("≥ %15 kalkıştan sonra 30 günde kalkışın dibine dönüş" if kind == "rally"
            else "kırılan 1d desteğinin %15+ altından 120 günde seviyeye dönüş")
    return res_exp(X, "hit", "p", last, what + " vs aynı uzaklığa herhangi bir günden ulaşma")


def month_confluence(SD, last) -> Res:
    """M4-140: the previous month's low within 1 % of the previous 3 months' low: first touch, 5 % bounce before a 3 % close below, vs other
    previous-month lows (spot 1d)."""
    m = SD.resample("MS").agg({"low": "min"})
    lo, hi, cl = SD.low.to_numpy(), SD.high.to_numpy(), SD.close.to_numpy()
    rows = []
    for i in range(3, len(m) - 1):
        x = m.low.iloc[i - 1]
        conf = abs(m.low.iloc[i - 3:i].min() - x) / x <= 0.01 and m.low.iloc[i - 3:i - 1].min() < x * 1.01
        i0 = int(SD.index.searchsorted(m.index[i]))
        t = next((t for t in range(i0, min(len(SD), i0 + 90)) if lo[t] <= x), None)
        if t is None:
            continue
        res = next(((1 if hi[j] >= x * 1.05 else 0) for j in range(t, min(len(SD), t + 60)) if hi[j] >= x * 1.05 or cl[j] < x * 0.97), None)
        if res is not None:
            rows.append({"time": SD.index[t], "conf": conf, "hit": float(res)})
    X = pd.DataFrame(rows)
    return res_two(X[X.conf], X[~X.conf], "hit", last, "önceki ay dibi = son 3 ayın dibi (±%1) iken ilk temasta %5 tepki vs diğer aylık dipler")


def top_sfp(SD, last) -> Res:
    """M5-09 / M5-22: is the major top (20 % zigzag) a sweep of an earlier high (60 days, wick above, close below) vs all 8 % tops."""
    hi, cl = SD.high.to_numpy(), SD.close.to_numpy()
    big = {p[0] for p in zigzag(SD, 0.20) if p[2] == "H"}
    rows = []
    for i0, Hh, k in zigzag(SD, 0.08):
        if k != "H":
            continue
        prior = hi[max(0, i0 - 60):max(0, i0 - 3)]
        sfp = float(len(prior) > 0 and prior.max() < Hh and (Hh - prior.max()) / prior.max() < 0.03 and cl[i0] < prior.max())
        rows.append({"time": SD.index[i0], "big": i0 in big, "hit": sfp})
    X = pd.DataFrame(rows)
    return res_two(X[X.big], X, "hit", last, "büyük tepe (%20) önceki tepenin SFP'si mi vs bütün %8 tepeler")


def monthly_tests(SD, last) -> Res:
    """M5-97 / M5-04: previous-month high / low tested from either side; second test vs first (5 % move away before a 3 % close beyond)."""
    m = SD.resample("MS").agg({"high": "max", "low": "min"})
    lo, hi, cl = SD.low.to_numpy(), SD.high.to_numpy(), SD.close.to_numpy()
    rows = []
    for i in range(1, len(m)):
        i0 = int(SD.index.searchsorted(m.index[i]))
        for x in (m.high.iloc[i - 1], m.low.iloc[i - 1]):
            t, n = i0, 0
            while t < min(len(SD), i0 + 120) and n < 2:
                if not (lo[t] <= x <= hi[t]):
                    t += 1
                    continue
                above = cl[t - 1] > x
                res, j = None, t
                for j in range(t + 1, min(len(SD), t + 60)):
                    if (cl[j] < x * 0.97) if above else (cl[j] > x * 1.03):
                        res = 0
                        break
                    if (hi[j] >= x * 1.05) if above else (lo[j] <= x * 0.95):
                        res = 1
                        break
                if res is None:
                    break
                n += 1
                rows.append({"time": SD.index[t], "test": n, "hit": float(res)})
                if res == 0:
                    break
                t = j + 1
    X = pd.DataFrame(rows)
    return res_two(X[X.test == 2], X[X.test == 1], "hit", last, "önceki ay tepe / dibinin 2. testinde %5 tepki vs 1. testte (spot 1d)")


def vwap_probes(d: Data) -> dict[str, Res]:
    out = {}
    H4 = d.H4
    hi, lo, cl, vol = (H4[x].to_numpy() for x in ("high", "low", "close", "volume"))
    a = atr(H4)
    tp = (hi + lo + cl) / 3
    sma = pd.Series(cl).rolling(50).mean().to_numpy()
    for side, key, what in ((1, "vwap_low", "dipten başlatılan VWAP'a yukarıdan ilk temas"), (-1, "vwap_high", "tepeden başlatılan VWAP'a aşağıdan ilk temas")):
        rows = []
        piv = pivots(lo, 10, True) if side == 1 else pivots(hi, 10, False)
        for i in np.flatnonzero(piv):
            far = hi[i:min(len(H4), i + 60)].max() >= lo[i] * 1.10 if side == 1 else lo[i:min(len(H4), i + 60)].min() <= hi[i] * 0.90
            if not far:
                continue
            end = min(len(H4), i + 300)
            vw = np.cumsum(tp[i:end] * vol[i:end]) / np.cumsum(vol[i:end])
            for kind, line in (("vwap", lambda j: vw[j - i]), ("sma", lambda j: sma[j])):
                t = next((j for j in range(i + 11, end - 1) if (cl[j - 1] - line(j - 1)) * side > 0 and
                          ((lo[j] <= line(j)) if side == 1 else (hi[j] >= line(j)))), None)
                if t is None or np.isnan(line(t)):
                    continue
                x, m, res = line(t), a[t], None
                for j in range(t + 1, min(end, t + 49)):
                    if (cl[j] < x - m) if side == 1 else (cl[j] > x + m):
                        res = 0
                        break
                    if (hi[j] >= x + m) if side == 1 else (lo[j] <= x - m):
                        res = 1
                        break
                if res is not None:
                    rows.append({"kind": kind, "hit": float(res), "time": H4.index[t]})
        X = pd.DataFrame(rows)
        out[key] = res_two(X[X.kind == "vwap"], X[X.kind == "sma"], "hit", d.last, what + " (4h, 1 ATR tepki) vs 50'lik SMA'ya ilk temas")
    # M5-82: daily VWAP, 2 h+ under it, then two 15m closes above -> +1 % before -1 % (24 h); control: every 15m close of those days
    b = d.b
    tpb = (b.high + b.low + b.close) / 3
    g = b.index.floor("D")
    dvw = (tpb * b.volume).groupby(g).cumsum() / b.volume.groupby(g).cumsum()
    F = frame(b, "15m")
    vw15 = dvw.reindex(F.index + pd.Timedelta(minutes=10)).to_numpy()          # VWAP at the 15m close (last 5m of the candle)
    c15, h15, l15 = F.close.to_numpy(), F.high.to_numpy(), F.low.to_numpy()
    below = pd.Series(c15 < vw15).rolling(8).sum().to_numpy()
    rows = []
    for i in range(10, len(F) - 96):
        sig = below[i - 2] == 8 and c15[i - 1] > vw15[i - 1] and c15[i] > vw15[i]
        if not sig and i % 16:          # control: one in 16 ordinary closes
            continue
        up, dn = c15[i] * 1.01, c15[i] * 0.99
        res = next(((1 if h15[j] >= up else 0) for j in range(i + 1, i + 96) if h15[j] >= up or l15[j] <= dn), None)
        if res is not None:
            rows.append({"sig": sig, "hit": float(res), "time": F.index[i]})
    X = pd.DataFrame(rows)
    out["vwap_day"] = res_two(X[X.sig], X[~X.sig], "hit", d.last, "2 saat+ günlük VWAP altında, sonra iki 15m kapanış üstünde → +%1 önce vs sıradan 15m kapanış")
    # M5-72: weekly VWAP (anchored at the week's open): >= 2 % under it, then back up to it -> rejected (1 % down before 1 % above);
    # control: the same rule with the week's opening price instead of its VWAP
    wk = (b.index - pd.to_timedelta(b.index.day_of_week, unit="D")).floor("D")
    wvw = (tpb * b.volume).groupby(wk).cumsum() / b.volume.groupby(wk).cumsum()
    wop = b.open.groupby(wk).transform("first")
    H = d.H
    hh, ll, cc = H.high.to_numpy(), H.low.to_numpy(), H.close.to_numpy()
    rows = []
    for kind, series in (("vwap", wvw), ("open", wop)):
        wv = series.reindex(H.index + pd.Timedelta(minutes=55)).to_numpy()
        armed = False
        for i in range(1, len(H) - 48):
            if H.index[i].day_of_week == 0 and H.index[i].hour == 0:
                armed = False
            if cc[i] < wv[i] * 0.98:
                armed = True
            if armed and hh[i] >= wv[i] > cc[i - 1]:
                x = wv[i]
                res = next(((1 if ll[j] <= x * 0.99 else 0) for j in range(i + 1, i + 48) if ll[j] <= x * 0.99 or hh[j] >= x * 1.01), None)
                if res is not None:
                    rows.append({"kind": kind, "hit": float(res), "time": H.index[i]})
                armed = False
    X = pd.DataFrame(rows)
    out["vwap_week"] = res_two(X[X.kind == "vwap"], X[X.kind == "open"], "hit", d.last,
                               "hafta VWAP'ının %2 altına inip geri gelince red (%1 düşüş, %1 yukarıdan önce) vs aynısı haftanın açılışında")
    return out


def metrics() -> pd.DataFrame:
    """Binance futures metrics (5m): top-trader long / short ratio (positions, 'sum_toptrader'), all-account ratio, OI; from the local zips."""
    cache = RAW_DIR / "binance" / "BTCUSDT_metrics_5m.pkl"
    if cache.exists():
        return pd.read_pickle(cache)
    frames = []
    for z in sorted((RAW_DIR / "binance" / "_zips" / "um").glob("BTCUSDT-metrics-*.zip")):
        if z.name < "BTCUSDT-metrics-2023-11-20":
            continue
        with zipfile.ZipFile(z) as f:
            frames.append(pd.read_csv(f.open(f.namelist()[0])))
    M = pd.concat(frames)
    M["time"] = pd.to_datetime(M.create_time, utc=True)
    M = M.set_index("time").sort_index()[["sum_open_interest", "sum_toptrader_long_short_ratio", "count_long_short_ratio"]].astype(float)
    M = M[~M.index.duplicated()]
    M.to_pickle(cache)
    return M


def derivative_probes(d: Data) -> dict[str, Res]:
    out = {}
    H, last = d.H, d.last
    M = metrics().resample("1h").last()          # the last 5m snapshot inside the hour = known at that 1h candle's close
    X = H.join(M, how="left")
    f24 = (X.close.shift(-24) / X.close - 1) * 100
    f4 = (X.close.shift(-4) / X.close - 1) * 100
    whale_long = X.sum_toptrader_long_short_ratio / (1 + X.sum_toptrader_long_short_ratio)
    retail_long = X.count_long_short_ratio / (1 + X.count_long_short_ratio)
    cond = (whale_long >= 0.6) & (retail_long <= 0.45)
    out["whale"] = res_mean(f24[cond], f24[whale_long.notna()], last, "büyük hesaplar ≥ %60 long ve hesapların ≥ %55'i short → 24 saat getirisi vs bütün saatler",
                            overlap=24)
    delta = (whale_long - retail_long).abs()
    out["whale_delta"] = res_mean(f24.abs()[delta >= 0.20], f24.abs()[delta.notna()], last,
                                  "büyük hesap ile hesap long payı farkı ≥ 20 puan → 24 saatlik |hareket| vs bütün saatler", overlap=24)
    q = retail_long.quantile(0.9)
    out["crowd"] = res_mean(f24[retail_long >= q], f24[retail_long.notna()], last, "hesapların long payı en üst %10'da → 24 saat getirisi", sign=-1, overlap=24)
    doi = X.sum_open_interest.pct_change()
    top = doi >= doi.quantile(0.9)
    r1 = (X.close / X.open - 1).abs()
    big_move = r1 >= r1.quantile(0.9)
    out["oi_big"] = res_mean(f4.abs()[top & big_move], f4.abs()[~top & big_move], last,
                             "büyük mumda (|1h| en üst %10) OI artışı en üst %10'da → sonraki 4 saatin |hareketi| vs aynı büyüklükte OI artmayan mumlar",
                             overlap=4)
    share = X.buy_volume / X.volume
    out["taker60"] = res_mean(f4[share >= 0.6], f4[share.notna()], last, "1h alıcı payı ≥ %60 → 4 saat getirisi vs bütün saatler", overlap=4)
    fund = pd.DataFrame(m4_funding(), columns=["time", "rate"]).set_index("time").rate
    fr = fund.reindex(X.index, method="ffill")
    out["funding_hi"] = res_mean(f24[fr > 0.0001], f24[fr.notna()], last, "funding > %0,01 → 24 saat getirisi", sign=-1, overlap=24)
    out["funding_neg"] = res_mean(f24[fr < 0], f24[fr.notna()], last, "funding < 0 → 24 saat getirisi", sign=1, overlap=24)
    rsi_h = rsi(X.close)
    bull = cond & (doi > 0) & (rsi_h > 50) & (rsi_h < 70)
    out["whale_combo"] = res_mean(f24[bull], f24[whale_long.notna()], last, "M4'ün güçlü boğa birleşimi (büyük hesap long, hesaplar short, OI artıyor, RSI 50–70)",
                                  overlap=24)
    low20 = X.low.rolling(20).min().shift(1)
    sfp = (X.low < low20) & (X.close > low20)
    out["flush"] = res_mean(f24[sfp & (doi <= -0.005)], f24[sfp & (doi > -0.005)], last, "20 mumluk dip SFP'si + OI ≥ %0,5 düştü → 24 saat vs OI düşmeyen SFP'ler",
                            overlap=1)
    newlow = X.low < low20
    out["trap"] = res_mean(f24[newlow & (share <= 0.4)], f24[newlow & (share > 0.4)], last,
                           "20 mumluk yeni dip mumunda satıcı payı ≥ %60 → 24 saat vs diğer yeni dipler", overlap=1)
    D = d.D
    wkend = D.index.day_of_week >= 5
    drop = (D.close / D.open - 1) <= -0.03
    f3 = (D.close.shift(-3) / D.close - 1) * 100
    out["weekend_drop"] = res_mean(f3[drop & wkend], f3[drop & ~wkend], last, "hafta sonu ≥ %3 düşüş günü → 3 gün getirisi vs hafta içi düşüş günleri")
    r4 = H.close / H.close.shift(4) - 1
    fh = (H.close.shift(-24) / H.close - 1) * 100
    out["rally_short"] = res_mean(fh[r4 > 0.01], fh[r4 < -0.01], last, "short girişi: son 4 saat > +%1 (yükselişte) vs < −%1 (düşüşte); 24 saat getirisi",
                                  sign=-1, overlap=24)
    out["oi_spike"] = oi_spike(d, X, doi)
    return out


def m4_funding():
    from signals.data.derivatives import load
    return [(pd.Timestamp(t), v) for t, v in load("funding")]


def oi_spike(d: Data, X: pd.DataFrame, doi: pd.Series) -> Res:
    """M4-136: an hour whose OI rose >= 2 % marks a level (its close); first later return to it (after price left it by 1 %): 1 % reaction
    vs the same for random hours."""
    H = d.H
    rng = np.random.default_rng(5)
    ev = np.flatnonzero((doi >= 0.02).to_numpy())
    ctl = rng.choice(np.arange(200, len(H) - 200), size=len(ev) * 2, replace=False)
    rows = []
    for kind, idx in (("oi", ev), ("ctl", ctl)):
        for i in idx:
            x = H.close.iloc[i]
            hi, lo = H.high.to_numpy(), H.low.to_numpy()
            away = np.flatnonzero((hi[i + 1:i + 240] < x * 0.99) | (lo[i + 1:i + 240] > x * 1.01))
            if not len(away):
                continue
            tt = m4.touches(H, x, H.index[i + 1 + away[0]], 20, max_tests=1)
            if tt:
                rows.append({"kind": kind, **tt[0]})
    Y = pd.DataFrame(rows)
    return res_two(Y[Y.kind == "oi"], Y[Y.kind == "ctl"], "react", d.last, "OI'nin ≥ %2 arttığı saatin fiyatına ilk dönüşte %1 tepki vs rastgele saatler")


# ------------------------------------------------------------------------------------------------ the catalog: every rule -> a test or a reason

TESTS = {
    "A1_relong": "M4-14 M4-15 M4-16 M4-17 M4-23 M4-25 M4-47 M4-61 M4-81 M4-87 M4-09f M4-104 M4-39 M4-52",
    "A1_relong+sfp": "M4-24 M4-38 M4-42",
    "A1_confirm": "M4-27 M4-30 M4-K1 M4-46 M4-67 M4-13a",
    "A1_golden": "M5-28 M5-37",
    "A1_relong_vs_golden": "M5-18",
    "A1_limit_vs_confirm": "M4-37 M5-63 M4-29",
    "A1_aligned": "M4-51 M5-15 M4-K2 M4-10a M4-70 M4-142",
    "A1_trend_age": "M4-36 M4-10",
    "A1_range": "M4-59",
    "A1_conf": "M4-28 M4-62 M4-40 M4-82 M4-95 M4-96 M5-32 M5-10 M4-R11 M5-40 M4-11 M4-11a M4-64 M5-47",
    "A1_buy_at_reshort": "M5-55",
    "A1_min15": "M4-R7",
    "A1_min2": "M5-19",
    "A1_systems": "M4-R2 M4-R3 M4-R5 M4-R6 M4-R8 M4-R9",
    "P_M4-18": "M4-18", "P_M4-R13": "M4-R13", "P_M4-R17": "M4-R17", "P_M4-78": "M4-78 M4-83",
    "P_M5-23": "M5-23 M4-R15", "P_M4-44": "M4-44", "P_M4-R19": "M4-R19",
    "A2": "M4-26 M4-53 M4-97 M4-57 M4-130",
    "A2_up": "M4-79 M4-56 M4-60 M4-45 M4-94 M4-123 M4-101 M4-135",
    "A3": "M4-54",
    "A3_golden": "M4-88",
    "A3_relong": "M4-98",
    "nPOC_1": "M5-96 M4-22",
    "nPOC_2": "M5-76",
    "nPOC_age": "M4-72",
    "nPOC_taken": "M5-02 M5-20 M5-27 M4-86",
    "nPOC_overlap": "M4-124 M4-107",
    "prev_poc_dir": "M4-68 M4-05",
    "front_run": "M4-139 M4-77",
    "wick": "M4-63 M4-73",
    "wick_big": "M4-105",
    "test2": "M5-08 M4-74 M5-30",
    "test3": "M4-84 M5-98",
    "test3p": "M4-85 M4-109 M4-102 M4-11b",
    "test_red": "M5-33",
    "brk_1h": "M4-09 M4-09a M5-13 M5-25",
    "brk_vol": "M4-66",
    "brk_vol_vs": "M4-66",
    "brk_4h": "M4-121 M5-43 M5-71 M4-19",
    "brk_4h_vs": "M5-12",
    "brk_12h": "M4-121 M4-80",
    "brk_retest": "M5-91 M4-58 M4-76 M5-04",
    "brk_body": "M5-94",
    "brk_sell": "M4-120",
    "brk_quiet": "M5-81",
    "brk_1d3": "M4-99",
    "sfp_all": "M4-12 M4-09d M4-35a M4-103 M5-03 M5-36",
    "sfp_htf_long": "M4-35",
    "sfp_fresh": "M4-108",
    "sfp_conf": "M5-86",
    "sfp_conf_vs": "M5-86",
    "va80": "M5-16 M5-45 M5-06",
    "va_pp": "M5-11",
    "va_shape": "M5-42 M4-71",
    "va_reject": "M5-05",
    "lvl_pd": "M5-67",
    "lvl_pw": "M4-48",
    "lvl_pm": "M4-55 M5-78 M4-132",
    "double_top": "M4-122",
    "asia": "M5-46",
    "sessions_opp": "M5-77",
    "weekend": "M5-26 M5-92 M5-07",
    "sunday_week": "M5-29",
    "sunday_open": "M5-69",
    "month_low": "M5-52",
    "round": "M5-57",
    "doji": "M5-48",
    "no_v": "M5-84",
    "sfp_close_1d": "M5-86",
    "sfp_close_4h": "M5-86",
    "rsi_weekly": "M4-116",
    "rsi_70": "M4-06",
    "rsi_30": "M4-06",
    "rsi_50_70": "M4-06",
    "season": "M4-117",
    "drawdown": "M4-113 M4-127",
    "pullback_golden": "M4-112 M4-91",
    "dip_sfp": "M4-131 M4-65",
    "dip_cycle": "M4-134",
    "btc_es": "M4-128",
    "rally_start": "M5-38",
    "breakdown_back": "M4-141",
    "m_low3": "M4-140",
    "top_sfp": "M5-09 M5-22",
    "m_tests": "M5-97",
    "vwap_low": "M5-66",
    "vwap_high": "M5-50 M5-74",
    "vwap_day": "M5-82",
    "vwap_week": "M5-72",
    "whale": "M4-01",
    "whale_delta": "M4-02",
    "whale_combo": "M4-08",
    "crowd": "M4-89 M4-125 M5-61",
    "oi_big": "M4-03",
    "taker60": "M4-04",
    "funding_hi": "M4-07",
    "funding_neg": "M4-07",
    "flush": "M5-21",
    "trap": "M5-35 M5-65",
    "weekend_drop": "M5-70",
    "rally_short": "M5-64",
    "oi_spike": "M4-136 M5-58",
}

REASONS = {
    "işlem sinyali değil (risk / disiplin / pozisyon yönetimi ilkesi)":
        "M4-13 M4-R1 M4-R4 M4-R10 M4-R12 M4-R14 M4-R16 M4-R18 M5-01 M5-56 M5-62 M5-73 M5-75 M5-85 M5-87 M5-90 M5-99 M5-51 M5-68",
    "bağlam / yorum (mekanik iddiası yok)": "M4-09b M4-09c M4-31 M4-93 M5-14 M5-24 M5-34 M5-39 M5-93 M4-43",
    "ölçülmedi: Elliott dalga sayımı (sayım yargısı)": "M4-110",
    "ölçülmedi: 30m TPO tekli baskılar (ayrı çalışma)": "M5-54",
    "önceki ölçümümüz var (uyumsuzluk tek başına ayırt etmiyor; RSI + CVD 4h'te biraz; `reports/cvd-etki.md`, `tetik-v2.md`)":
        "M4-33 M4-34 M4-49",
    "önceki ölçümümüz var (SMC order block tek başına yazı-turadan ayrılmıyor; 24 Kas)": "M4-09e",
    "önceki ölçümümüz var (Elliott sinyallerin %80'inde var, ayırt etmiyor; 29 Kas)": "M5-17",
    "veri yok: opsiyon": "M4-20 M4-21",
    "veri yok: fiyat başına pozisyon / likidasyon haritası, emir defteri": "M4-32 M4-41 M4-50 M4-100 M4-106",
    "veri yok: ETH, ETH/BTC, TOTAL / TOTAL3, USDT.D, altcoin": "M4-69 M4-111 M4-114 M4-126 M4-137 M5-31 M5-60",
    "veri yok: zincir verisi (madenci maliyeti, kısa vadeli alıcı maliyeti, borsa girişleri)": "M4-75 M5-59 M5-80",
    "veri yok: makro takvim / haberler": "M5-49 M5-79 M5-83",
    "veri yok: CME BTC boşlukları / ABD endeks boşlukları için gün içi vadeli verisi": "M5-41 M5-53 M5-89",
    "indirme izni bekliyor: korku-açgözlülük endeksi": "M4-119 M4-143",
    "ayrı çalışma gerekir: borsalar arası birleşik CVD ile uyumsuzluk": "M4-133",
    "çizim yargısı (mekanikleştirilemedi): boğa trend çizgisi + eski ATH, FRVP + 200W EMA, iki çapa, gövde fibi": "M4-118 M4-129 M4-90 M5-44 M4-92",
    "az örnek (yıllık / aylık mumlar)": "M5-88 M5-95",
    "bilgi: düşüş uzantılarının dağılımı sayıldı (m4-visuals.html: 93 düşüşün 69'unda sonraki dip 1'e ulaşmadı), kontrolü yok": "M4-138",
    "A1 relong long'unun aynası: relong'da long rastgeleden biraz kötü (%45, beklenen %47); orada short açmamak için kanıt yok": "M4-115",
}


def rule_titles() -> dict[str, str]:
    out = {}
    for f in ("M4.md", "M5.md"):
        for line in (RULES / f).read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\| (M[45]-[0-9A-Za-z]+) \| (.*?) \|", line)
            if m:
                t = re.search(r"\*\*(.+?)\*\*", m.group(2))
                txt = (t.group(1) if t else m.group(2)).strip().rstrip(":")
                out[m.group(1)] = re.sub(r"[*|]", "", txt)[:90]
    return out


def build(results: dict[str, Res]) -> str:
    titles = rule_titles()
    by_rule: dict[str, list] = {}
    for key, ids in TESTS.items():
        for rid in ids.split():
            if key in results:
                by_rule.setdefault(rid, []).append(results[key])
    for reason, ids in REASONS.items():
        for rid in ids.split():
            by_rule.setdefault(rid, []).append(reason)
    for r in results.values():
        r.verdict = verdict(r)
    order = lambda k: (k[:2], int(re.sub(r"\D", "", k.split("-")[1]) or 0) if not k.split("-")[1].startswith(("R", "K")) else 999,
                       k)          # noqa: E731
    ids = sorted(titles, key=order)
    counts: dict[str, int] = {}
    lines = ["# M4 / M5: bütün kurallar, tek tek test", "",
             "Veri: Binance BTCUSDT perp 27.11.2023–27.11.2026 (OI, funding, long/short oranı arşivi dahil); uzun geçmiş isteyen kurallar için "
             "Binance BTCUSDT spot 2017–; M4-128 için S&P vadelisi. Kod `signals/sources/m45_all.py` (yöntem ve karar kuralı dosyanın başında). "
             "Her satır: ölçülen · son 3 yıl n · gözlenen (kontrol) · z · R | son 1 yıl.", "",
             "**Karar:** BAŞARILI = 3 yılda kuralın dediği yönde z ≥ 2, son yılda da aynı yön (işlem kuralıysa ort. R iki dönemde de > 0); "
             "UMUT = z ≥ 1,5; ŞANS = fark yok; TERS = kuralın tersi z ≥ 2; İSABET VAR, R EKSİ = oran iyi ama R eksi; AZ ÖRNEK = < 20 olay.", ""]
    body = ["| kural | ne | test | son 3 yıl | son 1 yıl | karar |", "|---|---|---|---|---|---|"]
    rank = {"BAŞARILI": 0, "UMUT": 1, "İSABET VAR, R EKSİ": 2, "ŞANS": 3, "AZ ÖRNEK": 4, "TERS": 5}
    best = {}
    for rid in ids:
        vals = by_rule.get(rid, ["eşlenmedi"])
        t = titles[rid]
        tests = [v for v in vals if isinstance(v, Res)]
        for n_, val in enumerate(vals):
            lab = rid if n_ == 0 else "″"
            tt = t if n_ == 0 else ""
            if isinstance(val, Res):
                body.append(f"| {lab} | {tt} | {val.what} | {cell(val)} | **{val.verdict}** |")
            else:
                body.append(f"| {lab} | {tt} | {val} | — | — | ölçülmedi |")
        v = min((x.verdict for x in tests), key=lambda k: rank.get(k, 9)) if tests else "ölçülmedi"
        best[rid] = v
        counts[v] = counts.get(v, 0) + 1
    good = [rid for rid in ids if best[rid] in ("BAŞARILI", "UMUT")]
    lines += ["## Özet", "", " · ".join(f"{k}: {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])), "",
              "**Başarılı ve umut veren (kuralın en iyi testi):** " + (", ".join(f"{rid} ({best[rid]})" for rid in good) or "yok"), "",
              "## Kural kural", ""] + body
    lines += ["", "## Testler (ham)", "", "| test | ne | son 3 yıl | son 1 yıl | karar | not |", "|---|---|---|---|---|---|"]
    for key, r in results.items():
        lines.append(f"| {key} | {r.what} | {cell(r)} | {r.verdict} | {r.extra} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    d = Data()
    results: dict[str, Res] = {}
    for fam in (family1, family2, family3, family4):
        part = OUT.with_name(f"m45-{fam.__name__}.pkl")          # finished families are kept, a later failure does not redo them
        if part.exists():
            results.update(pd.read_pickle(part))
        else:
            r = fam(d)
            pd.to_pickle(r, part)
            results.update(r)
        print(fam.__name__, "done", flush=True)
    pd.to_pickle(results, OUT.with_suffix(".pkl"))
    OUT.write_text(build(results), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
