r"""Step 34 (Aykut, 6 Dec 2026: "v1 ve H neden eski veride çalışmıyor, ona bak"). Step 33 found v1 (37.5 %, -0.7R) and H (46 %, +1.2R)
flat on the unseen 2020-09 .. 2023-11 data, while they are the strongest setups of the research years (72 % / 60 %). This looks for why,
with the joined data of step 33 and the algorithm unchanged (variant C):

  1. year by year, 2020-09 .. 2026-11 (is it one bad regime or the whole old period?);
  2. how many signals per month and how many survive the entry filters (did a fixed threshold behave differently in the old years?);
  3. the trades split by the market around them, old vs research: the daily trend (close vs 50-day EMA), the last 30 days' return, the
     24h volatility, the stop width (and the fee's share of R), the funding, the big accounts' ratio, the hour;
  4. how the trades end: full stops, small results, first target reached.
Every split uses only what is known at the signal's close. Thresholds of the splits: terciles of all the trades together.

  .\venv\Scripts\python.exe -m signals.sources.step34_v1h_why     -> signals/reports/adim34-v1-h-neden.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence import step11_third as s11
from signals.divergence.plan_per_setup import FEE
from signals.divergence.step10_cvd import current
from signals.live import v1
from signals.sources import combine4, filters, m45_all
from signals.sources.plans import CHOSEN_FRONT, plan_with_front, trades as plan_trades
from signals.sources.step28_new_rules import win
from signals.sources.step33_old_data import OOS, all_bars, all_metrics

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim34-v1-h-neden.md"


def cell(T: pd.DataFrame) -> str:
    if not len(T):
        return "—"
    return f"{len(T)} · %{win(T):.0f} · {T.r.sum():+.1f}R"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars = all_bars()
    M = all_metrics()
    m45_all.metrics = lambda: M
    F = v1.frames_of(bars)
    F["4h"] = combine4.frame(bars, "4h")
    D, H = F["15m"], F["1h"]
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars, funding)
    pk = filters.naked_pocs(bars)

    def kept(Dx, js, is_v1):
        t, px = Dx.index[js], Dx["close"].to_numpy()[js]
        npoc = filters.npoc_distance(t, px, pk) <= filters.NPOC_CUT if is_v1 else np.zeros(len(js), dtype=bool)
        ls = filters.ls_top_at(t) <= filters.LSTOP_CUT
        wick = filters.wick_drop(Dx, t, np.ones(len(js), dtype=bool))
        return pd.DataFrame({"time": t, "npoc": npoc, "ls": ls, "wick": wick, "j": js})

    S = {"v1": kept(D, js_v1, True), "H": kept(H, js_h, False)}
    T = {"v1": plan_trades(D, [j for j, d in zip(S["v1"].j, S["v1"][["npoc", "ls", "wick"]].any(axis=1)) if not d], s11.V1_ROOM,
                           *plan_with_front(CHOSEN_FRONT)),
         "H": plan_trades(H, [j for j, d in zip(S["H"].j, S["H"][["ls", "wick"]].any(axis=1)) if not d], v1.H_ROOM, *plan_with_front(CHOSEN_FRONT))}
    U = {"v1": plan_trades(D, list(S["v1"].j), s11.V1_ROOM, *plan_with_front(CHOSEN_FRONT)),
         "H": plan_trades(H, list(S["H"].j), v1.H_ROOM, *plan_with_front(CHOSEN_FRONT))}
    end = D.index[-1]
    research = end - pd.Timedelta(days=3 * 365)

    def era(t):
        t = pd.DatetimeIndex(t)
        return np.where((t >= OOS[0]) & (t < OOS[1]), "eski", np.where(t >= research, "araştırma", "—"))

    lines = ["# Adım 34: v1 ve H eski veride neden çalışmıyor", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "Hücre: işlem · kazanma (|R| > 0,1) · toplam R. 'eski' = 01.09.2020 – 26.11.2023 (hiç görülmemiş), 'araştırma' = son 3 yıl.", ""]

    # 1. year by year
    lines += ["## 1. Yıl yıl", "", "| yıl | v1 (süzgeçli) | v1 (süzgeçsiz) | H (süzgeçli) | H (süzgeçsiz) |", "|---|---|---|---|---|"]
    for y in range(2020, 2027):
        row = []
        for k in ("v1", "H"):
            for X in (T[k], U[k]):
                Y = X[(X.time.dt.year == y) & (X.time >= OOS[0])]
                row.append(cell(Y))
        lines.append(f"| {y} | " + " | ".join(row) + " |")

    # 2. signals per month and the filters
    lines += ["", "## 2. Sinyal sayısı ve süzgeçler", "",
              "| kurulum · dönem | ay başına sinyal | nPOC atar | büyük hesap atar | fitil atar | işlem (süzgeçli) | işlem (süzgeçsiz) |", "|---|---|---|---|---|---|---|"]
    for k in ("v1", "H"):
        for e in ("eski", "araştırma"):
            s = S[k][era(S[k].time) == e]
            months = (39 if e == "eski" else 36)
            lines.append(f"| {k} · {e} | {len(s) / months:.1f} | %{100 * s.npoc.mean():.0f} | %{100 * s.ls.mean():.0f} | %{100 * s.wick.mean():.0f} | "
                         f"{cell(T[k][era(T[k].time) == e])} | {cell(U[k][era(U[k].time) == e])} |")

    # 3. the market around the trades
    Dd = bars.close.resample("1D").last()
    ema = Dd.ewm(span=50, adjust=False).mean()
    up = (Dd > ema).shift()
    ret30 = (Dd / Dd.shift(30) - 1).shift()
    rv = np.log(D.close).diff().rolling(96).std()
    ls = M.sum_toptrader_long_short_ratio

    def at(s, t):
        pos = s.index.searchsorted(t, side="right") - 1
        return np.where(pos >= 0, s.to_numpy()[np.maximum(pos, 0)], np.nan)

    lines += ["", "## 3. Piyasa koşuluna göre (süzgeçli işlemler)", ""]
    for k in ("v1", "H"):
        X = T[k].copy()
        step = pd.Timedelta("15min") if k == "v1" else pd.Timedelta("1h")
        dec = pd.DatetimeIndex(X.time) + step
        X["era"] = era(X.time)
        X = X[X.era != "—"]
        dec = pd.DatetimeIndex(X.time) + step
        X["trend"] = np.where(at(up.astype(float), dec.floor("1D") - pd.Timedelta("1ns") + pd.Timedelta("1ns")) == 1, "1d yükselişte (short trende karşı)", "1d düşüşte")
        X["r30"] = at(ret30, dec.floor("1D"))
        X["vol"] = at(rv, X.time)
        X["fund"] = at(funding, dec)
        X["lsv"] = at(ls, dec)
        X["fee"] = FEE / X.riskPct
        X["hour"] = dec.hour
        lines += [f"### {k}", "", "| koşul | eski | araştırma |", "|---|---|---|"]
        lines.append(f"| hepsi | {cell(X[X.era == 'eski'])} | {cell(X[X.era == 'araştırma'])} |")
        for g, sub in X.groupby("trend"):
            lines.append(f"| {g} | {cell(sub[sub.era == 'eski'])} | {cell(sub[sub.era == 'araştırma'])} |")
        for col, name, fmt in (("r30", "son 30 gün getiri", "{:+.0%}"), ("vol", "24 saat oynaklık (15m)", "{:.2%}"),
                               ("riskPct", "stop genişliği %", "{:.2f}"), ("fee", "komisyonun R'deki payı", "{:.2f}"),
                               ("fund", "funding", "{:.4%}"), ("lsv", "büyük hesap oranı", "{:.2f}")):
            q = X[col].quantile([1 / 3, 2 / 3]).to_numpy()
            parts = [X[col] <= q[0], (X[col] > q[0]) & (X[col] <= q[1]), X[col] > q[1]]
            labels = [f"≤ {fmt.format(q[0])}", f"{fmt.format(q[0])} – {fmt.format(q[1])}", f"> {fmt.format(q[1])}"]
            for lab, m in zip(labels, parts):
                sub = X[m]
                lines.append(f"| {name} {lab} | {cell(sub[sub.era == 'eski'])} | {cell(sub[sub.era == 'araştırma'])} |")
        for lab, m in (("saat 00–07 UTC", X.hour < 8), ("saat 08–15", (X.hour >= 8) & (X.hour < 16)), ("saat 16–23", X.hour >= 16)):
            sub = X[m]
            lines.append(f"| {lab} | {cell(sub[sub.era == 'eski'])} | {cell(sub[sub.era == 'araştırma'])} |")
        mean = X.groupby("era")[["r30", "vol", "riskPct", "fee", "fund", "lsv"]].median()
        lines += ["", "Ortanca: " + " · ".join(f"{e}: 30g {mean.loc[e, 'r30']:+.0%}, oynaklık %{100 * mean.loc[e, 'vol']:.2f}, stop %{mean.loc[e, 'riskPct']:.2f}, "
                                               f"komisyon {mean.loc[e, 'fee']:.2f}R, funding %{100 * mean.loc[e, 'fund']:.4f}, büyük hesap {mean.loc[e, 'lsv']:.2f}"
                                               for e in mean.index), ""]

        # 4. how they end
        lines += ["| sonuç | eski | araştırma |", "|---|---|---|"]
        for lab, lo, hi in (("tam stop (R ≤ −0,9)", -99, -0.9), ("küçük kayıp (−0,9 … −0,1)", -0.9, -0.1), ("başa baş (±0,1)", -0.1, 0.1),
                            ("küçük kâr (0,1 … 1,5)", 0.1, 1.5), ("büyük kâr (> 1,5)", 1.5, 99)):
            row = []
            for e in ("eski", "araştırma"):
                s = X[X.era == e]
                m = (s.r > lo) & (s.r <= hi)
                row.append(f"%{100 * m.mean():.0f} ({int(m.sum())})")
            lines.append(f"| {lab} | {row[0]} | {row[1]} |")
        lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
