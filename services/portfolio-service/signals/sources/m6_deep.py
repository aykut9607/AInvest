r"""M6: the new rules M6-44 ... M6-47 and a robustness check of the promising ones (M6-04, M6-26, M6-42) -> signals/reports/m6-umut.md.

Robustness = the same rule on three markets (BTC spot 2017-, gold future 2012-, S&P future 2000-; daily / weekly), a few settings, both
halves of each market's history, and as a trade with R. Thresholds are scaled to each market (BTC moves ~2.5x gold / S&P).
A rule counts as robust only if its effect has the claimed sign on all three markets AND in both halves of the pooled sample.

  .\venv\Scripts\python.exe -m signals.sources.m6_deep         -> signals/reports/m6-umut.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from signals.sources.m45_all import _t_two, _z_exp
from signals.sources.m4_visuals import asset_frame, spot_frame, zigzag

OUT = Path(__file__).resolve().parents[1] / "reports" / "m6-umut.md"
SCALE = {"BTC": 1.0, "Altın": 0.4, "S&P": 0.4}          # move thresholds relative to BTC
FEE = 0.1


def markets() -> dict[str, pd.DataFrame]:
    out = {"BTC": spot_frame("1d"), "Altın": asset_frame("GC", "1d"), "S&P": asset_frame("ES", "1d")}
    for k, D in out.items():
        D.index = pd.DatetimeIndex(D.index.strftime("%Y-%m-%d"))
        out[k] = D[~D.index.duplicated()]
    return out


def weekly(D: pd.DataFrame) -> pd.DataFrame:
    return D.resample("W-FRI").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()


def fut_extreme(lo: np.ndarray, cl: np.ndarray, n: int) -> np.ndarray:
    return np.array([lo[i + 1:i + 1 + n].min() / cl[i] - 1 if i + n < len(cl) else np.nan for i in range(len(cl))])


def summarize(rows: pd.DataFrame, what: str, kind: str) -> list[str]:
    """rows: market, time, hit / p (kind 'rate') or ret / base (kind 'mean'), r (optional). Per market, pooled, the two halves."""
    out = []
    groups = [(m, rows[rows.market == m]) for m in SCALE] + [("hepsi", rows)]
    mid = rows.time.median() if len(rows) else None
    for name, g in groups:
        if len(g) < 5:
            out.append(f"| {what} | {name} | {len(g)} | — | — | — | — |")
            continue
        mid_g = g.time.median()          # each market split at its own middle
        h1, h2 = g[g.time < mid_g], g[g.time >= mid_g]
        if kind == "rate":
            z = _z_exp(g.hit, g.p)
            eff = lambda x: 100 * (x.hit.mean() - x.p.mean()) if len(x) else np.nan          # noqa: E731
            main = f"%{100 * g.hit.mean():.0f} (beklenen %{100 * g.p.mean():.0f})"
        else:
            z = _t_two(g.ret, g.base_ret.dropna()) if "base_ret" in g else np.nan
            eff = lambda x: x.ret.mean() - x.base_mean.mean() if len(x) else np.nan          # noqa: E731
            main = f"{g.ret.mean():+.2f} % (taban {g.base_mean.mean():+.2f} %)"
        r = f"{g.r.mean():+.2f}" if "r" in g and g.r.notna().any() else "—"
        out.append(f"| {what} | {name} | {len(g)} | {main} · z {z:+.1f} | {eff(h1):+.1f} · {eff(h2):+.1f} | {r} | |")
    return out


# ------------------------------------------------------------------------------------------------ promising rules

def fakeout(M: dict, k_back: int, drop_mult: float) -> pd.DataFrame:
    """M6-04: after a drop >= 10 % x scale x drop_mult from the 30-day high and a close under the 21-day mean, the first close above it;
    if it closes back under within k_back days -> a new low under the drop's low within 20 days (vs any day reaching the same distance).
    Trade: short at that close, stop = the highest high since the reclaim + 0.1 %, target = the drop's low."""
    rows = []
    for name, D in M.items():
        c, h, l = D.close.to_numpy(), D.high.to_numpy(), D.low.to_numpy()
        ma = D.close.rolling(21).mean().to_numpy()
        hi30 = D.high.rolling(30).max().to_numpy()
        f20 = fut_extreme(l, c, 20)
        valid = f20[~np.isnan(f20)]
        armed, low_i = False, None
        for i in range(30, len(D) - 21):
            if c[i] / hi30[i] - 1 <= -0.10 * SCALE[name] * drop_mult and c[i] < ma[i]:
                armed, low_i = True, l[i - 30:i + 1].min()
            if armed and c[i] > ma[i] >= 0 and c[i - 1] <= ma[i - 1]:
                armed = False
                bk = next((j for j in range(i + 1, i + 1 + k_back) if c[j] < ma[j]), None)
                if bk is None or bk + 20 >= len(D):
                    continue
                x = low_i / c[bk] - 1
                stop = h[i:bk + 1].max() * 1.001
                res = None
                for j in range(bk + 1, bk + 41):
                    if j >= len(D):
                        break
                    if h[j] >= stop:
                        res = 0
                        break
                    if l[j] <= low_i:
                        res = 1
                        break
                risk = (stop - c[bk]) / c[bk] * 100
                r = ((c[bk] - low_i) / (stop - c[bk]) if res == 1 else -1.0) - FEE / risk if res is not None and risk > 0 else np.nan
                rows.append({"market": name, "time": D.index[bk], "hit": float(f20[bk] < x), "p": float(np.mean(valid < x)), "r": r})
    return pd.DataFrame(rows)


def last_low(M: dict, bounce_mult: float) -> pd.DataFrame:
    """M6-26: after a 10 % x scale zigzag low L and a bounce of 5 % x scale x bounce_mult within 30 days: back within 1 % x scale of L
    within 30 days (vs any day reaching the same distance). Trade: short at the bounce close, target L + tolerance, stop one more bounce up."""
    rows = []
    for name, D in M.items():
        s = SCALE[name]
        c, h, l = D.close.to_numpy(), D.high.to_numpy(), D.low.to_numpy()
        f30 = fut_extreme(l, c, 30)
        valid = f30[~np.isnan(f30)]
        for i0, L, kind in zigzag(D, 0.10 * s):
            if kind != "L":
                continue
            b = 0.05 * s * bounce_mult
            j = next((j for j in range(i0 + 1, min(len(D) - 31, i0 + 30)) if h[j] >= L * (1 + b)), None)
            if j is None:
                continue
            tgt = L * (1 + 0.01 * s)
            x = tgt / c[j] - 1
            if x >= 0:
                continue
            stop = c[j] * (1 + b)
            res = None
            for k in range(j + 1, j + 31):
                if h[k] >= stop:
                    res = 0
                    break
                if l[k] <= tgt:
                    res = 1
                    break
            risk = (stop - c[j]) / c[j] * 100
            r = ((c[j] - tgt) / (stop - c[j]) if res == 1 else -1.0) - FEE / risk if res is not None else np.nan
            rows.append({"market": name, "time": D.index[j], "hit": float(f30[j] <= x), "p": float(np.mean(valid <= x)), "r": r})
    return pd.DataFrame(rows)


def weekly_break(M: dict, n: int, horizon: int) -> pd.DataFrame:
    """M6-42: a weekly close under the previous n weeks' low -> the return over the next `horizon` weeks (short: negative is good) vs all
    weeks of that market."""
    rows = []
    for name, D in M.items():
        W = weekly(D)
        low_n = W.low.rolling(n).min().shift(1)
        f = (W.close.shift(-horizon) / W.close - 1) * 100
        base = f.mean()
        ev = W.close < low_n
        for t in W.index[ev & f.notna()]:
            rows.append({"market": name, "time": t, "ret": f[t], "base_mean": base, "r": np.nan})
        rows += [{"market": name, "time": t, "ret": np.nan, "base_mean": base, "base_ret": f[t], "r": np.nan} for t in W.index[f.notna()]]
    X = pd.DataFrame(rows)
    return X


def weekly_summary(X: pd.DataFrame, what: str) -> list[str]:
    """Events vs all weeks, per market and pooled (returns standardised by each market's weekly sd for the pooled t)."""
    out = []
    ev, base = X[X.ret.notna()], X[X.base_ret.notna()] if "base_ret" in X else X.iloc[0:0]
    mid = ev.time.median() if len(ev) else None
    zs = []
    for name in list(SCALE) + ["hepsi"]:
        e = ev if name == "hepsi" else ev[ev.market == name]
        b = base if name == "hepsi" else base[base.market == name]
        if len(e) < 5:
            out.append(f"| {what} | {name} | {len(e)} | — | — | — | |")
            continue
        if name == "hepsi":
            sd = base.groupby("market").base_ret.std()
            es = e.ret / e.market.map(sd) - e.market.map(base.groupby("market").base_ret.mean()) / e.market.map(sd)
            z = es.mean() / (es.std() / np.sqrt(len(es)))
            h1, h2 = es[e.time < mid].mean(), es[e.time >= mid].mean()
            out.append(f"| {what} | hepsi | {len(e)} | standart sapma birimiyle {es.mean():+.2f} · z {z:+.1f} | {h1:+.2f} · {h2:+.2f} | — | |")
        else:
            z = _t_two(e.ret, b.base_ret)
            mid_e = e.time.median()
            h1, h2 = (e[e.time < mid_e].ret.mean() - b.base_ret.mean()), (e[e.time >= mid_e].ret.mean() - b.base_ret.mean())
            out.append(f"| {what} | {name} | {len(e)} | {e.ret.mean():+.2f} % (taban {b.base_ret.mean():+.2f} %) · z {z:+.1f} | {h1:+.1f} · {h2:+.1f} | — | |")
    return out


# ------------------------------------------------------------------------------------------------ new rules M6-44 ... M6-47

def ma_cross(M: dict, rule: str) -> pd.DataFrame:
    """M6-44: first weekly close above the 21-week mean after 8+ weeks under it -> next 8 weeks. M6-45: first weekly close above the
    100-week mean after 52+ weeks under it -> next 26 weeks. M6-47: first daily close above the 8-day mean after 5+ days under it -> 5 days."""
    rows = []
    for name, D in M.items():
        F = weekly(D) if rule in ("44", "45") else D
        n, under, h = {"44": (21, 8, 8), "45": (100, 52, 26), "47": (8, 5, 5)}[rule]
        ma = F.close.rolling(n).mean()
        u = (F.close < ma).astype(int)
        streak = u.groupby((u == 0).cumsum()).cumsum().shift(1)
        ev = (F.close > ma) & (streak >= under)
        f = (F.close.shift(-h) / F.close - 1) * 100
        for t in F.index[ev & f.notna()]:
            rows.append({"market": name, "time": t, "ret": f[t], "r": np.nan})
        rows += [{"market": name, "time": t, "ret": np.nan, "base_ret": f[t], "r": np.nan} for t in F.index[f.notna()]]
    return pd.DataFrame(rows)


def impulse_top(M: dict) -> pd.DataFrame:
    """M6-46: up-legs on a 10 % x scale zigzag: L0 -> H1 -> L1 -> H2 (H2 > H1); in the correction after H2, the first daily close under H1:
    does price reach L1 before H2 again? Expected: (H2 - close) / (H2 - L1)."""
    rows = []
    for name, D in M.items():
        c, h, l = D.close.to_numpy(), D.high.to_numpy(), D.low.to_numpy()
        pts = zigzag(D, 0.10 * SCALE[name])
        for u in range(len(pts) - 3):
            (_, _, a), (i1, H1, b), (j1, L1, c_), (i2, H2, d) = pts[u:u + 4]
            if (a, b, c_, d) != ("L", "H", "L", "H") or H2 <= H1 or L1 >= H1:
                continue
            k = next((k for k in range(i2 + 1, min(len(D), i2 + 120)) if c[k] < H1), None)
            if k is None:
                continue
            res = None
            for j in range(k + 1, min(len(D), k + 121)):
                if h[j] >= H2:
                    res = 0
                    break
                if l[j] <= L1:
                    res = 1
                    break
            if res is not None:
                rows.append({"market": name, "time": D.index[k], "hit": float(res), "p": (H2 - c[k]) / (H2 - L1), "r": np.nan})
    return pd.DataFrame(rows)


def main() -> None:
    M = markets()
    lines = ["# M6: yeni kurallar ve umut verenlerin sağlamlık testi", "",
             "Üç piyasa (BTC spot 2017–, altın vadelisi 2012–, S&P vadelisi 2000–), birkaç ayar, her piyasanın geçmişinin iki yarısı ve işlem olarak R. "
             "Eşikler piyasaya göre ölçeklendi (altın ve S&P için BTC eşiğinin 0,4'ü). Kod `signals/sources/m6_deep.py`.", "",
             "**Sağlam sayılma şartı:** etki üç piyasada da kuralın dediği yönde ve birleşik örneğin iki yarısında da aynı yönde.", "",
             "Sütunlar: kural / ayar · piyasa · n · sonuç (kontrol) · z · etki ilk yarı · ikinci yarı (puan ya da %) · ort. R (işlem olarak) · not", "",
             "| kural | piyasa | n | sonuç | iki yarı | R | |", "|---|---|---|---|---|---|---|"]
    for k in (3, 5, 8):
        for dm in (1.0, 1.5):
            lines += summarize(fakeout(M, k, dm), f"M6-04 sahte kırılım, {k} günde geri iniş, düşüş ×{dm}", "rate")
    for bm in (1.0, 1.5, 2.0):
        lines += summarize(last_low(M, bm), f"M6-26 son dibe dönüş, tepki ×{bm}", "rate")
    for n in (4, 8, 13):
        for hz in (1, 4):
            lines += weekly_summary(weekly_break(M, n, hz), f"M6-42 {n} haftalık dibin altında haftalık kapanış → {hz} hafta (eksi = kural doğru)")
    lines += weekly_summary(ma_cross(M, "44"), "M6-44 21 haftalık ortalamanın üstünde ilk kapanış → 8 hafta")
    lines += weekly_summary(ma_cross(M, "45"), "M6-45 100 haftalık ortalamanın üstünde ilk kapanış → 26 hafta")
    lines += weekly_summary(ma_cross(M, "47"), "M6-47 8 günlük ortalamanın üstünde ilk kapanış → 5 gün")
    lines += summarize(impulse_top(M), "M6-46 düzeltmede itki tepesinin altında kapanış → önceki dibe, tepeye dönmeden", "rate")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
