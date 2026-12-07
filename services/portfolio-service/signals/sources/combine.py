r"""The source rules that worked, on OUR algorithm (research only; the engine is not touched).

A. As confirmations on our divergence setups (v1 15m short, H 1h short + 30m CVD, HL 1h long; research trades, far plan, one at a time).
   Tags at the signal candle:
     kesişim     1+ other level within 1 ATR(15m) of the signal's extreme (M3-13, shared levels)
     seans       the signal sweeps the day's Asia (00–08 UTC) high (short) / low (long) during London–NY (08–20 UTC) (M1-02)
     pazartesi   the extreme sits in the Monday range's 1.114–1.3 extension, range >= 3 %, Tuesday–Sunday (M1-32)
     golden      the signal is in the 0.618–0.886 pullback of an active 4h leg >= 8.7 % in the trade's direction (M2-10)
     oi          short: price up over the last 4 h with OI not up; long: price down with OI down (M1-35)
   Each: trades with / without the tag, and the setup's total if the tag were REQUIRED (Aykut's criterion: total R AND win rate up in the
   last 3 years AND the last year).
B. As separate setups next to v1 + H + HL: M2 golden + 0.786 (4h, legs >= 8.7 %) and M1 Monday range (range >= 3 %, stop >= 1.5 %);
   R-unit trade lists added together (each its own slot).

  .\venv\Scripts\python.exe -m signals.sources.combine     -> signals/reports/kaynak-birlesim.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m
from signals.divergence import step11_third as s11
from signals.divergence.measure import LONG, SHORT
from signals.divergence.step10_cvd import current
from signals.divergence.step13_long import hl_signals, long_trades
from signals.divergence.trigger_v2 import leg_arrays
from signals.live import v1
from signals.sources import m1_monday_filters as mf
from signals.sources.m1_monday import day_vwap, ranges, trades as monday_trades
from signals.sources.m2_rules import fib_setups

REPORT = Path(__file__).resolve().parents[1] / "reports" / "kaynak-birlesim.md"


def stats(T: pd.DataFrame) -> tuple[int, float, float]:
    return (len(T), 100 * (T.r > 0).mean() if len(T) else 0.0, T.r.sum() if len(T) else 0.0)


def cell(T: pd.DataFrame) -> str:
    n, w, r = stats(T)
    return f"{n} · %{w:.0f} · {r:+.1f}R" if n else "0"


def tags(bars5, F, frame_name: str, js: list[int], side: int, oi: pd.Series) -> pd.DataFrame:
    T = F[frame_name]
    D15 = F["15m"]
    step = pd.Timedelta(frame_name.replace("m", "min"))
    rows = pd.DataFrame({"j": js})
    rows["time"] = T.index[rows.j]
    rows["close_t"] = rows.time + step
    rows["ext"] = np.where(side == SHORT, T["high"].to_numpy()[rows.j], T["low"].to_numpy()[rows.j])
    rows["side"] = "SHORT" if side == SHORT else "LONG"
    # kesişim
    mf.CONF_ATR = 1.0
    conf = mf.confluence(bars5, rows.assign(wick=rows.time))
    rows["kesişim"] = [len(c) >= 1 for c in conf]
    # seans
    day = D15.index.floor("1D")
    asia = D15[D15.index.hour < 8].groupby(day[D15.index.hour < 8]).agg(hi=("high", "max"), lo=("low", "min"))
    a = asia.reindex(rows.time.dt.floor("1D"))
    hour = rows.close_t.dt.hour
    rows["seans"] = ((hour >= 8) & (hour <= 20)).to_numpy() & (rows.ext.to_numpy() > a.hi.to_numpy() if side == SHORT else rows.ext.to_numpy() < a.lo.to_numpy())
    # pazartesi
    R = ranges(D15, 0)
    R["pct"] = 100 * (R.H - R.L) / R.L
    wk = rows.time.dt.floor("1D") - pd.to_timedelta(rows.time.dt.day_of_week, unit="D")
    r = R.set_index("day").reindex(wk)
    s = (r.H - r.L).to_numpy()
    in_week = (rows.time.dt.day_of_week >= 1).to_numpy()
    if side == SHORT:
        z = (rows.ext.to_numpy() >= r.H.to_numpy() + 0.114 * s) & (rows.ext.to_numpy() <= r.H.to_numpy() + 0.3 * s)
    else:
        z = (rows.ext.to_numpy() <= r.L.to_numpy() - 0.114 * s) & (rows.ext.to_numpy() >= r.L.to_numpy() - 0.3 * s)
    rows["pazartesi"] = z & (r.pct.to_numpy() >= 3) & in_week
    # golden (pullback of a big 4h leg in the trade's direction: a short sells a pullback UP in a down leg)
    one, zero = leg_arrays(T, F["4h"], "4h", side)
    o, zz = one[rows.j], zero[rows.j]
    px = T["close"].to_numpy()[rows.j]
    with np.errstate(invalid="ignore", divide="ignore"):
        ret = (px - zz) / (o - zz)
        leg = 100 * np.abs(o - zz) / zz
    rows["golden"] = ~np.isnan(o) & (ret >= 0.618) & (ret <= 0.886) & (leg >= 8.7)
    # oi
    t = rows.close_t
    oi_now = oi.reindex(t, method="ffill").to_numpy()
    oi_b = oi.reindex(t - pd.Timedelta("4h"), method="ffill").to_numpy()
    c = T["close"]
    p_now = c.reindex(rows.time, method="ffill").to_numpy()
    p_b = c.reindex(rows.time - pd.Timedelta("4h"), method="ffill").to_numpy()
    rows["oi"] = ((p_now > p_b) & (oi_now <= oi_b)) if side == SHORT else ((p_now < p_b) & (oi_now < oi_b))
    return rows


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    funding = v1.funding_series()
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    D, H = F[v1.FRAME], F[v1.H_FRAME]
    end = D.index[-1]
    js_v1, js_h = current(F, bars5, funding)
    js_hl = hl_signals(F, funding, lambda f: f <= 0)
    setups = {"v1 (15m short)": ("15m", js_v1, SHORT, s11.trades(D, js_v1, s11.V1_ROOM)),
              "H (1h short)": ("1h", js_h, SHORT, s11.trades(H, js_h, v1.H_ROOM)),
              "HL (1h long)": ("1h", js_hl, LONG, long_trades(H, js_hl, 1.547, 5.0))}
    lines = ["# Kaynak kuralları bizim algoritmada", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · net kazanan · toplam R. Ölçüt: şart koşulunca son 3 yıl VE son 1 yıl, hem R hem kazanma artmalı.", ""]
    all_trades = []
    for name, (fr, js, side, Tr) in setups.items():
        tg = tags(bars5, F, fr, js, side, oi)
        Tr = Tr.merge(tg.drop(columns=["j"]), on="time", how="left")
        all_trades.append(Tr.assign(setup=name))
        last = Tr.time >= end - pd.Timedelta(days=365)
        b3, b1 = stats(Tr), stats(Tr[last])
        lines += [f"## {name}", "", f"Bugün: son 3 yıl {cell(Tr)} · son 1 yıl {cell(Tr[last])}", "",
                  "| onay | etiketli (3 yıl) | etiketsiz (3 yıl) | etiketli (son 1 yıl) | şart koşulursa ölçüt |", "|---|---|---|---|---|"]
        for tag in ("kesişim", "seans", "pazartesi", "golden", "oi"):
            m = Tr[tag].fillna(False).astype(bool)
            s3, s1 = stats(Tr[m]), stats(Tr[m & last])
            ok = s3[2] > b3[2] and s3[1] > b3[1] and s1[2] > b1[2] and s1[1] > b1[1]
            lines.append(f"| {tag} | {cell(Tr[m])} | {cell(Tr[~m])} | {cell(Tr[m & last])} | {'✓' if ok else '–'} |")
        any_tag = Tr[["kesişim", "seans", "pazartesi", "golden", "oi"]].fillna(False).astype(bool)
        n_tags = any_tag.sum(axis=1)
        for k in (1, 2):
            m = n_tags >= k
            lines.append(f"| en az {k} onay | {cell(Tr[m])} | {cell(Tr[~m])} | {cell(Tr[m & last])} | – |")
        lines.append("")
        print(name, "done", flush=True)
    base = pd.concat(all_trades, ignore_index=True)
    vw = day_vwap(bars5, D.index).to_numpy()
    G = pd.DataFrame(fib_setups(D, F["4h"], "4h", vw, 0.382, "avg2.5", 8.7))[["time", "r"]].assign(setup="M2 golden")
    M = pd.DataFrame(monday_trades(D, day_vwap(bars5, D.index), ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=3.0))
    M = M[M.time.dt.day_of_week.isin({1, 2, 3})][["time", "r"]].assign(setup="M1 Pazartesi")
    lines += ["## B. Ayrı kurulum olarak (kendi yuvaları, R toplamı)", "", "| algoritma | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    for name, X in (("bugün: v1 + H + HL", base[["time", "r"]]), ("+ M2 golden", pd.concat([base[["time", "r"]], G[["time", "r"]]])),
                    ("+ M1 Pazartesi", pd.concat([base[["time", "r"]], M[["time", "r"]]])),
                    ("+ ikisi", pd.concat([base[["time", "r"]], G[["time", "r"]], M[["time", "r"]]]))):
        lines.append(f"| {name} | {cell(X)} | {cell(X[X.time >= end - pd.Timedelta(days=365)])} |")
    lines += ["", f"Kendi başlarına: M2 golden {cell(G)} (son yıl {cell(G[G.time >= end - pd.Timedelta(days=365)])}); "
              f"M1 Pazartesi {cell(M)} (son yıl {cell(M[M.time >= end - pd.Timedelta(days=365)])}).", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
