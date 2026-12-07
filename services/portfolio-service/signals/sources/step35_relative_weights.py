r"""Step 35 (Aykut, 6 Dec 2026: "ikisini birden yap"), after step 34:

  1. the big accounts' filter made RELATIVE: no v1 / H trade when the ratio is at or under the lower tercile of its own last 30 days
     (`filters.ls_top_low`, variant D of `combine4.algorithm_trades`), instead of the fixed level 1.351 that removed 65-69 % of the old
     years' signals. Not tuned: the same "lower tercile" as the fixed cut, only measured against the recent past.
  2. the setup weights of the live engine (algo.WEIGHT: v1 / H / HL 1.5, M2 golden 0.81, M1 Monday 0.5) against two simple alternatives:
     all equal (1.0), and v1 / H lowered to 1.0 (the two setups that do not hold on the old years) with the others as now.
Both on the old data (2020-09 .. 2023-11, never used to choose anything before step 34) and on the research years (last 3 / last 1).
Account rehearsal of `prova_final` (1,000 $ at each period's start); every row at the drawdown of today's algorithm (C, today's weights,
risk 1.52 %) in that period, by bisection on the risk, so the money is comparable.

  .\venv\Scripts\python.exe -m signals.sources.step35_relative_weights     -> signals/reports/adim35-goreli-agirlik.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.live import algo
from signals.sources import combine4, m45_all
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step33_old_data import OOS, all_bars, all_metrics

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim35-goreli-agirlik.md"
WEIGHTS = {"bugünkü ağırlık": algo.WEIGHT,
           "hepsi eşit (1,0)": {k: 1.0 for k in algo.WEIGHT},
           "v1 / H 1,0, diğerleri bugünkü": algo.WEIGHT | {"v1": 1.0, "H": 1.0}}


def weighted(X: pd.DataFrame, w: dict) -> pd.DataFrame:
    return X.assign(size=X["size"] * X.src.map(w).fillna(1.0))


def at_dd(T: pd.DataFrame, target: float) -> tuple[float, dict]:
    lo, hi = 0.002, 0.04
    for _ in range(16):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if rehearse(T, mid)["dd"] <= target else (lo, mid)
    return lo, rehearse(T, lo)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars, M = all_bars(), all_metrics()
    combine4.load_5m = lambda pair: bars
    m45_all.metrics = lambda: M
    runs = {"C (sabit eşik)": combine4.algorithm_trades("C")[0], "D (göreli eşik)": combine4.algorithm_trades("D")[0]}
    end = runs["C (sabit eşik)"].time.max()
    periods = {"eski veri (09.2020 – 11.2023)": OOS, "araştırma son 3 yıl": (end - pd.Timedelta(days=3 * 365), end + pd.Timedelta("1s")),
               "araştırma son 1 yıl": (end - pd.Timedelta(days=365), end + pd.Timedelta("1s"))}

    def cut(X, p):
        a, b = periods[p]
        return X[(X.time >= a) & (X.time < b)].reset_index(drop=True)

    base = runs["C (sabit eşik)"]
    target = {p: rehearse(weighted(cut(base, p), algo.WEIGHT), RISK)["dd"] for p in periods}
    lines = ["# Adım 35: göreli büyük hesap süzgeci ve kurulum ağırlıkları", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "## Kurulum kurulum (süzgeç değişince)", "", "| kurulum | dönem | C (sabit eşik) | D (göreli eşik) |", "|---|---|---|---|"]
    for src in ("v1", "H", "HL", "M2 golden", "M1 Pazartesi"):
        for p in periods:
            cells = [stats(cut(X, p)[lambda d: d.src == src]) for X in runs.values()]
            lines.append(f"| {src} | {p} | {cells[0]} | {cells[1]} |")
    lines += ["", "## Toplam ve kasa (her dönemde bugünkü algoritmanın en büyük düşüşünde)", "",
              "| süzgeç · ağırlık | " + " | ".join(f"{p}: işlem · kazanma · R | risk · kasa" for p in periods) + " |",
              "|---|" + "---|---|" * len(periods)]
    for rn, X in runs.items():
        for wn, w in WEIGHTS.items():
            cells = []
            for p in periods:
                T = cut(X, p)
                r, res = at_dd(weighted(T, w), target[p])
                cells += [stats(T), f"%{100 * r:.2f} · **{res['eq']:,.0f} $**"]
            lines.append(f"| {rn} · {wn} | " + " | ".join(cells) + " |")
            print(lines[-1], flush=True)
    lines += ["", "Hedef düşüş: " + " · ".join(f"{p} %{target[p]:.1f}" for p in periods) + " (C, bugünkü ağırlık, risk %1,52).",
              "R sütunu ağırlıksız işlemlerin toplamı (ağırlık yalnız kasayı değiştirir)."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:30]))


if __name__ == "__main__":
    main()
