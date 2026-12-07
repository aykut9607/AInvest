r"""The kaynak rules not measured in the first round (signals/rules/another_source/M1.md, M2.md, M3.md).

A. M3-11 control: "got into the value band -> reaches the POC" (56.7 %). Control: 15m closes already just inside an edge (within 0.15 %),
   without the "came from outside" step; same target (POC) and failure (a close 0.3 % beyond the edge), 24 h.
B. SFP entries (M2-13 "alarm, wait for the rejection, then enter", M3-14 "short only after an SFP", M1-30): a wick beyond the previous
   day's / week's high (low) by at least 0.1 %, then within that bar or the next 2 a 15m close back inside -> short (long). Outcome
   +1 % before -1 %; by how far the wick went beyond the level.
C. M2-16 weekend session profiles: reactions (m1_levels rules: touch + close back on the same side within 30 min, +1 % before -1 %) at the
   previous day's VAH / VAL / POC, Saturday-Sunday vs weekdays (Friday's value area on Saturday, etc.).
D. M3-01 bullish continuation fractal: 4h uptrend (the last two confirmed swing lows and highs both rising, ATR zigzag 5 %); price wicks
   under the latest swing low and the 4h bar closes back above it (a fake dip that keeps the structure) -> long at that close; stop the
   wick - 0.1 %; target the latest swing high. Win = target before stop; R = reward / risk on a win, -1 on a loss. Bearish mirror too.

  .\venv\Scripts\python.exe -m signals.sources.m_extra     -> signals/reports/m-ek.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.divergence.swings import TURN, zigzag_confirmed
from signals.sources.m1_levels import outcome, touches
from signals.sources.m3_rules import value_areas

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m-ek.md"


def pct(x) -> str:
    x = pd.Series(x).dropna()
    return f"{len(x)} · %{100 * x.mean():.1f}" if len(x) else "0"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    end = D.index[-1]
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    VA = value_areas(bars5)
    lines = ["# Kaynak kurallarının ikinci turu", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]

    # A. value area control
    ctrl = []
    for d0, va in VA.iterrows():
        a, b = D.index.searchsorted(d0), D.index.searchsorted(d0 + pd.Timedelta("1D"))
        for side, edge in ((1, va.VAL), (-1, va.VAH)):
            for k in range(a + 1, b, 4):
                near = 0 <= (c[k] - edge) * side <= edge * 0.0015 and (c[k - 1] - edge) * side > 0
                if not near:
                    continue
                res = np.nan
                for q in range(k + 1, min(k + 97, len(c))):
                    if (h[q] >= va.POC) if side == 1 else (l[q] <= va.POC):
                        res = 1.0
                        break
                    if (c[q] - edge * (1 - side * 0.003)) * side < 0:
                        res = 0.0
                        break
                ctrl.append(res)
                break
    lines += ["## A. Hacim bandı → POC, kontrol (M3-11)", "", f"- kontrol (zaten bandın kenarında içeride, dışarıdan gelmeden): {pct(ctrl)}",
              "- karşılaştırma: dışarıdan banda giren → POC %56,7 (m3.md)", ""]

    # B. SFP of previous day / week high-low
    day = D.index.floor("1D")
    daily = D.groupby(day).agg(high=("high", "max"), low=("low", "min"))
    week_key = day - pd.to_timedelta(D.index.day_of_week, unit="D")
    weekly = D.groupby(week_key).agg(high=("high", "max"), low=("low", "min"))
    rows = []
    for name, table, key in (("önceki gün", daily, day), ("önceki hafta", weekly, week_key)):
        starts = list(table.index)
        for n in range(1, len(starts)):
            prev = table.iloc[n - 1]
            a = D.index.searchsorted(starts[n])
            b = D.index.searchsorted(starts[n + 1]) if n + 1 < len(starts) else len(D)
            for side, lvl in ((-1, prev.high), (1, prev.low)):          # -1: SFP of the high -> short
                for k in range(a, b):
                    beyond = (h[k] - lvl) / lvl * 100 if side == -1 else (lvl - l[k]) / lvl * 100
                    if beyond < 0.1:
                        continue
                    ext = h[k] if side == -1 else l[k]
                    for q in range(k, min(k + 3, b)):
                        ext = max(ext, h[q]) if side == -1 else min(ext, l[q])
                        if (c[q] - lvl) * side > 0:                     # closed back inside
                            rows.append({"name": name, "entry": q, "side": side, "beyond": 100 * abs(ext - lvl) / lvl, "time": D.index[q]})
                            break
                    break                                               # first excursion of the period only
    S = pd.DataFrame(rows)
    S["w"] = outcome(D, S, 1.0)
    last = S.time >= end - pd.Timedelta(days=365)
    lines += ["## B. SFP sonrası giriş (M2-13, M3-14, M1-30)", "", "| seviye | yön | iğne ötesi | 3 yıl (+%1, −%1'den önce) | son 1 yıl |", "|---|---|---|---|---|"]
    for name in ("önceki gün", "önceki hafta"):
        for side, sname in ((-1, "short (tepe SFP)"), (1, "long (dip SFP)")):
            for lo_, hi_ in ((0.1, 0.3), (0.3, 1.0), (1.0, 99)):
                m = (S.name == name) & (S.side == side) & (S.beyond >= lo_) & (S.beyond < hi_)
                lines.append(f"| {name} | {sname} | %{lo_:g}–{'' if hi_ == 99 else hi_} | {pct(S[m].w)} | {pct(S[m & last].w)} |")
    lines.append("")

    # C. weekend: previous day's value area levels
    levels = []
    for d0, va in VA.iterrows():
        for nm in ("VAH", "VAL", "POC"):
            levels.append((nm, d0, d0 + pd.Timedelta("1D"), float(va[nm])))
    T = touches(D, levels)
    T = T[T.entry.notna()].reset_index(drop=True)
    T["entry"] = T["entry"].astype(int)
    T["time"] = D.index[T.entry]
    T["w"] = outcome(D, T, 1.0)
    wk = T.time.dt.day_of_week
    lines += ["## C. Hafta sonu seans profili (M2-16): önceki günün VAH / VAL / POC'unda tepki", "", "| seviye | Cumartesi–Pazar | hafta içi |", "|---|---|---|"]
    for nm in ("VAH", "VAL", "POC"):
        m = T.level == nm
        lines.append(f"| {nm} | {pct(T[m & wk.isin([5, 6])].w)} | {pct(T[m & ~wk.isin([5, 6])].w)} |")
    lines.append(f"| hepsi | {pct(T[wk.isin([5, 6])].w)} | {pct(T[~wk.isin([5, 6])].w)} |")
    lines.append("")

    # D. continuation fractal on 4h
    H4 = frame(bars5, "4h")
    hh, ll, cc = H4["high"].to_numpy(), H4["low"].to_numpy(), H4["close"].to_numpy()
    pts = zigzag_confirmed(hh, ll, TURN["4h"])
    ev = []
    for k in range(1, len(H4) - 1):
        known = [(i, kind) for i, kind, conf in pts if conf < k]
        if len(known) < 4:
            continue
        lows = [i for i, kind in known if kind == -1][-2:]
        highs = [i for i, kind in known if kind == 1][-2:]
        if len(lows) < 2 or len(highs) < 2:
            continue
        for side in (1, -1):
            if side == 1:
                trend = ll[lows[1]] > ll[lows[0]] and hh[highs[1]] > hh[highs[0]]
                lvl, target = ll[lows[1]], hh[highs[1]]
                sfp = ll[k] < lvl and cc[k] > lvl and ll[k - 1] >= lvl
            else:
                trend = hh[highs[1]] < hh[highs[0]] and ll[lows[1]] < ll[lows[0]]
                lvl, target = hh[highs[1]], ll[lows[1]]
                sfp = hh[k] > lvl and cc[k] < lvl and hh[k - 1] <= lvl
            if not (trend and sfp):
                continue
            px = cc[k]
            stop = ll[k] * 0.999 if side == 1 else hh[k] * 1.001
            risk, reward = (px - stop) * side, (target - px) * side
            if risk <= 0 or reward <= 0:
                continue
            res = 0.0
            for q in range(k + 1, min(k + 1 + 90, len(H4))):
                if (ll[q] <= stop) if side == 1 else (hh[q] >= stop):
                    res = 0.0
                    break
                if (hh[q] >= target) if side == 1 else (ll[q] <= target):
                    res = 1.0
                    break
            fee = 0.11 / (100 * risk / px)
            ev.append({"time": H4.index[k], "side": side, "w": res, "r": (reward / risk if res else -1.0) - fee, "rr": reward / risk})
    E = pd.DataFrame(ev)
    lines += ["## D. Devam fraktalı (M3-01), 4h", "", "| yön | olay | hedefe stopsuz | ortalama ödül/risk | toplam R (R/olay) | son 1 yıl |", "|---|---|---|---|---|---|"]
    for side, sname in ((1, "bullish (yükselen trendde dip SFP'si)"), (-1, "bearish (düşen trendde tepe SFP'si)")):
        X = E[E.side == side] if not E.empty else E
        Y = X[X.time >= end - pd.Timedelta(days=365)] if not X.empty else X
        if X.empty:
            lines.append(f"| {sname} | 0 | | | | |")
            continue
        lines.append(f"| {sname} | {len(X)} | %{100 * X.w.mean():.0f} | {X.rr.mean():.2f} | {X.r.sum():+.1f}R ({X.r.mean():+.2f}) | "
                     f"{len(Y)} · %{100 * Y.w.mean():.0f} · {Y.r.sum():+.1f}R |" if len(Y) else f"| {sname} | {len(X)} | %{100 * X.w.mean():.0f} | "
                     f"{X.rr.mean():.2f} | {X.r.sum():+.1f}R ({X.r.mean():+.2f}) | 0 |")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
