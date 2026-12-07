r"""M2 backtests (signals/rules/another_source/M2.md).

1. M2-10 / M2-11 golden + 0.786, two steps. The structure leg in use at each 15m close (signals/divergence: confirmed ATR zigzag of 1h
   or 4h, no look-ahead). Long after an up leg (price pulls back down), short after a down leg (pulls back up). Step 1: 0.5 unit filled at
   0.64 of the leg (inside golden 0.618–0.66); step 2: 0.5 unit at 0.786. Stop = the planned average (of the two prices) + 2.5 % (his
   "ortalamanın %2–2,5'i"); 1R = a full position stopped. TP1 = the day's VWAP when it is beyond the average, 25 % ("yumuşak"); the rest at
   "the next line": variant A 0.382 of the leg, variant B the leg's end (0). After the first take-profit the stop goes to the average. A
   setup lives until the leg in use changes or 7 days pass; one setup per leg. Fee 0.11 % round trip.
2. M2-12 funding read backwards: after each 8 h funding print (Binance BTCUSDT), the BTC move over the next 24 h and 72 h, by funding
   bucket. His reading: negative funding -> shorts get squeezed (price up); very high funding -> short.
3. M2-15 VWAP: price under the day's VWAP for 2 h+, then two 15m closes above it (his "30 dk kapanış") -> long; +1 % before -1 % within
   24 h. Mirror short shown too. Control: every 15m close of the same days, same outcome.

  .\venv\Scripts\python.exe -m signals.sources.m2_rules     -> signals/reports/m2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m
from signals.divergence.measure import LONG, SHORT
from signals.divergence.trigger_v2 import leg_arrays
from signals.sources.m1_levels import outcome
from signals.sources.m1_monday import day_vwap

FEE, STOP = 0.11, 2.5
LIFE_DAYS = {"1h": 7, "4h": 14, "1d": 45}          # how long a setup may live: a daily leg needs weeks to reach its targets
REPORT = Path(__file__).resolve().parents[1] / "reports" / "m2.md"


def fib_setups(D: pd.DataFrame, S: pd.DataFrame, s: str, vw: np.ndarray, rest_at: float, stop_mode: str = "avg2.5",
               min_leg: float = 0.0, strict: bool = True, hold: bool = False, tp1: bool = True, rest2_at: float | None = None,
               stop_pct: float = STOP, be_on_tp1: bool = True, be_frac: float | None = None) -> list[dict]:
    """stop_mode "avg2.5": his stop, the planned average +/- 2.5 %; "origin": just beyond the leg's start (1.0) + 0.3 %.
    min_leg: only legs at least this many % long (his examples are big daily / 4h legs; with a 2.5 % stop the stop stays inside the leg
    only when the leg is >= ~8.7 %).
    strict (audit 5 Dec 2026): the first 15m candle of a leg's window closes exactly when the leg is confirmed, so its high / low happened
    before the leg was known: no fill in it. On the candle of a fill only the stop is checked (a take-profit in the same candle may have
    come before the fill). strict=False is the old, optimistic version.
    Exit-plan variants (step 1 of the improvement, 5 Dec 2026): hold = keep managing a filled trade after the leg in use changes (until
    the stop, the target or the setup's life; before: closed at the close where the next turning point was confirmed); tp1 = the 25 %
    take-profit at the day's VWAP that also moves the stop to the average; rest2_at = a second target: half of what is left at rest_at
    (stop to the average), the rest at rest2_at; stop_pct = the stop distance from the average; be_on_tp1 = the VWAP take-profit moves
    the stop to the average; be_frac = move the stop to the average once price has covered this share of the way average -> target."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out = []
    for side in (LONG, SHORT):
        one, zero = leg_arrays(D, S, s, side)          # SHORT legs: zero = the bottom, one = the top (price pulls back up)
        k = 0
        n = len(D)
        while k < n:
            if np.isnan(one[k]):
                k += 1
                continue
            o, z = one[k], zero[k]
            lev = lambda r: z + r * (o - z)          # noqa: E731
            p1, p2 = lev(0.64), lev(0.786)
            avg = (p1 + p2) / 2
            sgn = 1 if side == LONG else -1          # long: profit when price rises
            if 100 * abs(o - z) / z < min_leg:
                while k < n and one[k] == o and zero[k] == z:
                    k += 1
                continue
            stop = avg * (1 - sgn * stop_pct / 100) if stop_mode == "avg2.5" else o * (1 - sgn * 0.3 / 100)
            unit_risk = abs(avg - stop)
            tp_rest = lev(rest_at)
            fills, realized, left, tp1_done, start = [], 0.0, 0.0, False, k
            fill_at, stop0 = [], stop
            rest_done, why = False, "life"
            end = min(n, k + LIFE_DAYS[s] * 96)
            j = k
            while j < end and ((hold and fills) or (one[j] == o and zero[j] == z)):
                if strict and j == start:
                    j += 1
                    continue
                reach = (lambda p: l[j] <= p) if side == LONG else (lambda p: h[j] >= p)       # noqa: E731
                filled_now = False
                same_leg = one[j] == o and zero[j] == z
                if not fills and same_leg and reach(p1):
                    fills.append(p1)
                    fill_at.append(j)
                    first_fill = j
                    left = 0.5
                    filled_now = True
                if len(fills) == 1 and not tp1_done and not rest_done and same_leg and reach(p2):
                    fills.append(p2)
                    fill_at.append(j)
                    left = 1.0
                    filled_now = True
                if fills:
                    adverse = l[j] <= stop if side == LONG else h[j] >= stop
                    if adverse:
                        realized += sum(sgn * (stop - f) for f in fills) / len(fills) * left / unit_risk
                        left = 0.0
                        why = "stop" if not (tp1_done or rest_done) else "stop after profit"
                        break
                    if strict and filled_now:
                        j += 1
                        continue
                    fav = h[j] if side == LONG else l[j]
                    v = vw[j]
                    avg_now = sum(fills) / len(fills)
                    if tp1 and not tp1_done and (v - avg_now) * sgn > 0 and (fav - v) * sgn >= 0:
                        realized += 0.25 * (v - avg_now) * sgn / unit_risk
                        left -= 0.25
                        tp1_done = True
                        if be_on_tp1:
                            stop = avg_now
                    if be_frac is not None and (fav - (avg_now + be_frac * (tp_rest - avg_now))) * sgn >= 0 and (stop - avg_now) * sgn < 0:
                        stop = avg_now
                    if not rest_done and (fav - tp_rest) * sgn >= 0:
                        if rest2_at is None:
                            realized += left * (tp_rest - avg_now) * sgn / unit_risk
                            left = 0.0
                            why = "target"
                            break
                        realized += left / 2 * (tp_rest - avg_now) * sgn / unit_risk
                        left /= 2
                        rest_done = True
                        stop = avg_now
                    if rest_done and rest2_at is not None and (fav - lev(rest2_at)) * sgn >= 0:
                        realized += left * (lev(rest2_at) - avg_now) * sgn / unit_risk
                        left = 0.0
                        why = "target 2"
                        break
                j += 1
            if fills:
                if left > 1e-9 and why == "life" and j < end and not hold:
                    why = "leg changed"
                if left > 1e-9:
                    jj = min(j, n - 1)
                    avg_now = sum(fills) / len(fills)
                    realized += left * (c[jj] - avg_now) * sgn / unit_risk
                size = 0.5 * len(fills)
                net = realized - size * FEE / (100 * unit_risk / avg)
                out.append({"time": D.index[start], "side": "LONG" if side == LONG else "SHORT", "fills": len(fills), "r": float(net),
                            "tp1": tp1_done, "p1": float(p1), "fillTime": D.index[first_fill], "leg": float(100 * abs(o - z) / z),
                            "exit": why, "exitTime": D.index[min(j, n - 1)] + (D.index[1] - D.index[0]),
                            # for the live engine (signals/live/algo.py): every fill, the stop, the target and the end of the setup's life
                            "fillIdx": fill_at, "fillPx": [float(x) for x in fills], "stopPx": float(stop0), "target": float(tp_rest),
                            "avg": float(avg), "endIdx": int(end), "legStart": int(start)})
            while k < n and one[k] == o and zero[k] == z:
                k += 1
    return out


def cell(T: pd.DataFrame) -> str:
    if T.empty:
        return "0"
    return (f"{len(T)} · kazanan %{100 * (T.r > 0).mean():.0f} · zararsız %{100 * (T.r > -0.25).mean():.0f} · {T.r.sum():+.1f}R "
            f"({T.r.mean():+.2f})")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    end = D.index[-1]
    vw = day_vwap(bars5, D.index).to_numpy()
    lines = ["# M2: backtestler", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    lines += ["## 1. Golden + 0,786 iki kademe (M2-10, M2-11)", "", "Hücre: kurulum · net kazanan · zararsız (> −0,25R) · toplam R (R/işlem).", "",
              "| yapı | kalan TP | stop | yön | **son 3 yıl** | **son 1 yıl** |", "|---|---|---|---|---|---|"]
    for s in ("1h", "4h", "1d"):
        S = frame(bars5, s)
        for rest_at, rname in ((0.382, "0,382"), (0.0, "bacak ucu (0)")):
            for stop_mode, min_leg, sname in (("avg2.5", 0.0, "ort. %2,5, her bacak"), ("avg2.5", 8.7, "ort. %2,5, bacak ≥ %8,7"),
                                              ("origin", 0.0, "bacak başı (1,0) + %0,3")):
                T = pd.DataFrame(fib_setups(D, S, s, vw, rest_at, stop_mode, min_leg))
                if T.empty:
                    lines.append(f"| {s} | {rname} | {sname} | ikisi | 0 | 0 |")
                    continue
                for side in ("LONG", "SHORT", "ikisi"):
                    X = T if side == "ikisi" else T[T.side == side]
                    lines.append(f"| {s} | {rname} | {sname} | {side} | {cell(X)} | {cell(X[X.time >= end - pd.Timedelta(days=365)])} |")
                print(s, rname, sname, cell(T), flush=True)
    rows = load_deriv("funding")
    f = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    f = f[f.index >= D.index[0]]
    close = D["close"]
    p0 = close.reindex(f.index, method="ffill").to_numpy()
    r24 = 100 * (close.reindex(f.index + pd.Timedelta("24h"), method="ffill").to_numpy() / p0 - 1)
    r72 = 100 * (close.reindex(f.index + pd.Timedelta("72h"), method="ffill").to_numpy() / p0 - 1)
    F = pd.DataFrame({"f": f.to_numpy() * 100, "r24": r24, "r72": r72}, index=f.index).dropna()
    std = 0.01                                              # Binance's default funding: most prints sit exactly here
    hi = F.f[F.f > std + 1e-9].quantile(0.75)
    lo = F.f[F.f < 0].quantile(0.25)
    lines += ["", "## 2. Funding ters okunur mu? (M2-12)", "",
              f"Funding (8 saatlik, %). Binance standardı %0,01 (kayıtların çoğu tam bu değer). Yüksek dilim eşiği (standart üstünün üst çeyreği): %{hi:.4f}; "
              f"çok negatif eşiği (negatiflerin alt çeyreği): %{lo:.4f}.", "",
              "| funding | adet | sonraki 24 sa ortalama | yükselen % | sonraki 72 sa ortalama | yükselen % |", "|---|---|---|---|---|---|"]
    for name, m in (("çok negatif", F.f <= lo), ("negatif", F.f < 0), ("0 ile standart arası", (F.f >= 0) & (F.f < std - 1e-9)),
                    ("tam standart (%0,01)", (F.f - std).abs() < 1e-9), ("standart üstü", F.f > std + 1e-9), ("çok yüksek", F.f >= hi),
                    ("hepsi", F.f == F.f)):
        X = F[m]
        lines.append(f"| {name} | {len(X)} | %{X.r24.mean():+.2f} | %{100 * (X.r24 > 0).mean():.0f} | %{X.r72.mean():+.2f} | %{100 * (X.r72 > 0).mean():.0f} |")
    c = close.to_numpy()
    below = c < vw
    events = []
    for k in range(10, len(c) - 1):
        if below[k - 9:k - 1].all() and not below[k - 1] and not below[k] and D.index[k].floor("1D") == D.index[k - 9].floor("1D"):
            events.append((k, 1))
        if (~below[k - 9:k - 1]).all() and below[k - 1] and below[k] and D.index[k].floor("1D") == D.index[k - 9].floor("1D"):
            events.append((k, -1))
    E = pd.DataFrame({"entry": [k for k, _ in events], "side": [s for _, s in events]})
    E["w"] = outcome(D, E, 1.0)
    E["time"] = D.index[E.entry]
    ctrl = pd.DataFrame({"entry": np.arange(100, len(c) - 100, 7), "side": 1})
    ctrl["w"] = outcome(D, ctrl, 1.0)
    ctrl_s = ctrl.assign(side=-1)
    ctrl_s["w"] = outcome(D, ctrl_s, 1.0)
    last = E.time >= end - pd.Timedelta(days=365)
    lines += ["", "## 3. VWAP'ı 30 dk kapanışla geri almak (M2-15)", "", "| olay | adet | +%1, −%1'den önce | son 1 yıl |", "|---|---|---|---|"]
    for name, m in (("2 sa+ VWAP altı → iki 15m kapanış üstünde → long", E.side == 1), ("2 sa+ VWAP üstü → iki 15m kapanış altında → short", E.side == -1)):
        X = E[m]
        lines.append(f"| {name} | {len(X)} | %{100 * X.w.mean():.1f} | %{100 * X[last].w.mean():.1f} |")
    lines.append(f"| kontrol: her 7. 15m kapanışta long / short | {len(ctrl)} | %{100 * ctrl.w.mean():.1f} / %{100 * ctrl_s.w.mean():.1f} | |")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[-30:]))


if __name__ == "__main__":
    main()
