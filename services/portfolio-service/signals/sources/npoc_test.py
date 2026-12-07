r"""Naked POC test on BTC (Aykut, 5 Dec 2026): monthly, weekly and daily nPOCs, and their confluences.

Levels: the POC of every calendar month, Monday week and UTC day (Binance BTCUSDT spot 15m from 2020; volume spread over each
candle's range in 0.1 % log bins). Event: the FIRST touch of the POC after its period ended (naked until then).
Side: price arriving from above = support (long), from below = resistance (short).
Worked: a 4h close at least 3 % away from the nPOC in the reaction direction (resistance at 90k: a 4h close <= 87,300) BEFORE
price trades 3 % beyond the nPOC (a wick to 92,700). Distances are measured from the nPOC, not from the extreme. Same candle:
fail first. Unresolved after 90 days: left out (counted separately).
Control: random levels inside the same periods' ranges (>= 0.5 % from the POC), first touch after the period, same rule.
Confluence: at the touch, a naked POC of another timeframe within 3 % of the touched one.
Periods: touches in the last 3 years and in the last year.

  .\venv\Scripts\python.exe -m signals.sources.npoc_test     -> signals/reports/npoc-test.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.sources.m45_all import _z_two
from signals.sources.m4_visuals import spot_frame

OUT = Path(__file__).resolve().parents[1] / "reports" / "npoc-test.md"
PCT = 0.03
CAP = 90 * 96
RNG = np.random.default_rng(7)
TF = {"M": "aylık", "W": "haftalık", "D": "günlük"}


def profile_poc(lo, hi, vol) -> float:
    step = 0.001
    base = np.log(lo.min())
    a, b = np.floor((np.log(lo) - base) / step).astype(int), np.floor((np.log(hi) - base) / step).astype(int)
    prof = np.zeros(b.max() + 1)
    for i, j, v in zip(a, b, vol):
        prof[i:j + 1] += v / (j - i + 1)
    return float(np.exp(base + (prof.argmax() + 0.5) * step))


def levels(F: pd.DataFrame, kind: str, n_random: int) -> pd.DataFrame:
    idx = F.index.tz_localize(None)
    key = idx.to_period("M") if kind == "M" else idx.to_period("W-SUN") if kind == "W" else idx.to_period("D")
    pos = pd.Series(np.arange(len(F)), index=key)
    lo, hi, vol = F.low.to_numpy(), F.high.to_numpy(), F.volume.to_numpy()
    rows = []
    for _, ii in pos.groupby(level=0):
        ii = ii.to_numpy()
        if len(ii) < {"M": 2500, "W": 600, "D": 90}[kind]:
            continue
        s, e = ii[0], ii[-1] + 1
        poc = profile_poc(lo[s:e], hi[s:e], vol[s:e])
        rows.append({"tf": kind, "end": e, "x": poc, "real": True})
        pl, ph = lo[s:e].min(), hi[s:e].max()
        k = tries = 0
        while k < n_random and tries < 200:          # a very narrow period may have no level 0.5 % away from its POC
            tries += 1
            x = float(np.exp(RNG.uniform(np.log(pl), np.log(ph))))
            if abs(x / poc - 1) >= 0.005:
                rows.append({"tf": kind, "end": e, "x": x, "real": False})
                k += 1
    return pd.DataFrame(rows)


def first_touch(lo, hi, x, start) -> int:
    """First bar from `start` whose range contains x; searched in growing windows (most touches come soon)."""
    a, step = start, 2000
    while a < len(lo):
        b = min(len(lo), a + step)
        hit = np.flatnonzero((lo[a:b] <= x) & (hi[a:b] >= x))
        if len(hit):
            return int(a + hit[0])
        a, step = b, step * 4
    return -1


def outcome(lo, hi, cl, is4h, x, t, support) -> float:
    end = min(len(cl), t + CAP)
    L, H, C, Q = lo[t:end], hi[t:end], cl[t:end], is4h[t:end]
    if support:
        fail = np.flatnonzero(L <= x * (1 - PCT))
        win = np.flatnonzero(Q & (C >= x * (1 + PCT)))
    else:
        fail = np.flatnonzero(H >= x * (1 + PCT))
        win = np.flatnonzero(Q & (C <= x * (1 - PCT)))
    f, w = (fail[0] if len(fail) else np.inf), (win[0] if len(win) else np.inf)
    if f == np.inf and w == np.inf:
        return np.nan
    return 1.0 if w < f else 0.0


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    F = spot_frame("15m")
    F = F[F.index >= "2020-01-01"]
    lo, hi, cl = F.low.to_numpy(), F.high.to_numpy(), F.close.to_numpy()
    t_end = F.index + pd.Timedelta(minutes=15)
    is4h = np.asarray((t_end.hour % 4 == 0) & (t_end.minute == 0))
    end = F.index[-1]
    since3, since1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    start3 = int(F.index.searchsorted(since3))

    lv = pd.concat([levels(F, k, 3) for k in ("M", "W", "D")], ignore_index=True)
    lv["touch"] = [first_touch(lo, hi, x, e) if e < len(F) else -1 for x, e in zip(lv.x, lv.end)]
    lv = lv[lv.touch >= 0].reset_index(drop=True)
    lv["time"] = F.index[lv.touch]
    lv["support"] = [cl[t - 1] > x for x, t in zip(lv.x, lv.touch)]
    lv = lv[lv.touch >= start3].reset_index(drop=True)
    lv["win"] = [outcome(lo, hi, cl, is4h, x, t, s) for x, t, s in zip(lv.x, lv.touch, lv.support)]

    # confluence: naked real POCs of the other timeframes at the touch time, within 3 %
    real = pd.concat([levels(F, k, 0) for k in ("M", "W", "D")], ignore_index=True)
    real["touch"] = [first_touch(lo, hi, x, e) if e < len(F) else len(F) for x, e in zip(real.x, real.end)]
    for k in ("M", "W", "D"):
        R = real[real.tf == k]
        ends, touches, xs = R.end.to_numpy(), R.touch.to_numpy(), R.x.to_numpy()
        lv[f"near_{k}"] = [bool(((ends <= t) & (touches >= t) & (np.abs(xs / x - 1) <= PCT)).any()) if tf != k else False
                           for x, t, tf in zip(lv.x, lv.touch, lv.tf)]

    def row(X: pd.DataFrame, C: pd.DataFrame, label: str) -> str:
        Xr, Cr = X.dropna(subset=["win"]), C.dropna(subset=["win"])
        if len(Xr) < 5:
            return f"| {label} | {len(Xr)} | — | — | — |"
        z = _z_two(Xr.win, Cr.win)
        sides = f"destek %{100 * Xr[Xr.support].win.mean():.0f} ({int(Xr.support.sum())}) · direnç %{100 * Xr[~Xr.support].win.mean():.0f} ({int((~Xr.support).sum())})"
        return (f"| {label} | {len(Xr)} | **%{100 * Xr.win.mean():.0f}** | %{100 * Cr.win.mean():.0f} (n {len(Cr)}) · z {z:+.1f} | {sides} |")

    lines = ["# Naked POC testi: BTC aylık / haftalık / günlük ve kesişimleri", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Veri: Binance BTCUSDT spot 15m, {F.index[0].date()} – {end.date()}. 90 günde sonuçlanmayan dokunuş: "
             f"{int(lv[lv.real].win.isna().sum())} (dışarıda).", ""]
    for name, since in (("Son 3 yıl", since3), ("Son 1 yıl", since1)):
        P = lv[lv.time >= since]
        lines += [f"## {name}", "", "| seviye | n | çalıştı | rastgele seviye (kontrol) · z | yön |", "|---|---|---|---|---|"]
        for k in ("M", "W", "D"):
            lines.append(row(P[P.real & (P.tf == k)], P[~P.real & (P.tf == k)], f"{TF[k]} nPOC"))
        for k in ("M", "W", "D"):
            others = [o for o in ("M", "W", "D") if o != k]
            for o in others:
                m = P[f"near_{o}"]
                lines.append(row(P[P.real & (P.tf == k) & m], P[~P.real & (P.tf == k) & m], f"{TF[k]} nPOC + %3 içinde {TF[o]} nPOC"))
        allc = P.near_M.astype(int) + P.near_W.astype(int) + P.near_D.astype(int) >= 2
        lines.append(row(P[P.real & allc], P[~P.real & allc], "üç zaman dilimi birlikte (dokunulan + diğer ikisi)"))
        alone = ~(P.near_M | P.near_W | P.near_D)
        lines.append(row(P[P.real & alone], P[~P.real & alone], "kesişimi olmayan nPOC'lar (hepsi)"))
        lines.append("")
    lines += ["Kontrol sütunu: aynı dönemlerin içinden rastgele seçilen ve POC olmayan seviyeler, aynı ilk dokunuş ve aynı kural; "
              "kesişim satırlarında kontrol de aynı kesişim şartını taşıyor. z = iki oran farkı.", ""]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
