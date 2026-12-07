r"""Step 40 (6 Dec 2026). N-36 "an opposite-direction decision of the algorithm within the last 24 h" passed the three exams of step 39
(discovery, last year, old data). As steps 29 / 31 / 35: the good group is sized x 1.5 and the account rehearsal (`prova_final`, weights
`algo.WEIGHT`) is compared at the SAME largest drawdown as today's algorithm, by bisection on the risk, in each period: the last 3 years,
the last year and the old data (2020-09 .. 2023-11). Accepted if the money grows in all three. Luck: the same number of random trades
x 1.5, 12 draws; how many draws beat N-36.

  .\venv\Scripts\python.exe -m signals.sources.step40_opposite_signal     -> signals/reports/adim40-ters-sinyal.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import v1
from signals.live import algo
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step33_old_data import OOS, all_bars, all_metrics
from signals.sources.step35_relative_weights import at_dd, weighted
from signals.sources.step39_new_rules3 import features3, trades

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim40-ters-sinyal.md"
DRAWS = 12
BOOST = 1.5


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars = all_bars()
    X = trades("C", bars, all_metrics())
    end = X.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    X = X[X.time >= OOS[0]].reset_index(drop=True)
    disc = ((X.time >= s3) & (X.time < s1)).to_numpy()
    flag = features3(X, bars, v1.frames_of(bars), disc)["N36"].to_numpy()
    base = weighted(X, algo.WEIGHT)
    periods = {"son 3 yıl": (s3, end + pd.Timedelta("1s")), "son 1 yıl": (s1, end + pd.Timedelta("1s")), "eski veri (2020–2023)": OOS}
    cut = lambda T, p: T[(T.time >= periods[p][0]) & (T.time < periods[p][1])].reset_index(drop=True)

    def boosted(mask: np.ndarray) -> pd.DataFrame:
        return base.assign(size=base["size"] * np.where(mask, BOOST, 1.0))

    rng = np.random.default_rng(40)
    lines = ["# Adım 40: N-36 (ters yönde yakın sinyal) × 1,5, kasa provası", "",
             "N-36 Adım 39'un üç sınavını geçti. İyi grup × 1,5 büyüklükle açılır; kasa (1.000 $) her dönemde bugünkü algoritmanın en büyük "
             f"düşüşünde karşılaştırılır (risk ikiye bölmeyle ayarlanır). Şans: aynı sayıda ({int(flag.sum())}) rastgele işlem × 1,5, {DRAWS} deneme.", "",
             "| dönem | bugün: işlem · kazanma · R | bugün: kasa · düşüş | N-36 × 1,5: kasa (aynı düşüş) · risk | N-36 işlemleri | şans: N-36'yı geçen deneme |",
             "|---|---|---|---|---|---|"]
    draws = [rng.permutation(flag) for _ in range(DRAWS)]
    for p in periods:
        b = rehearse(cut(base, p), RISK)
        risk, r = at_dd(cut(boosted(flag), p), b["dd"])
        beat = sum(at_dd(cut(boosted(m), p), b["dd"])[1]["eq"] >= r["eq"] for m in draws)
        F = cut(X.assign(f=flag), p)
        lines.append(f"| {p} | {stats(cut(X, p))} | {b['eq']:,.0f} $ · %{b['dd']:.1f} | **{r['eq']:,.0f} $** · %{100 * risk:.2f} | "
                     f"{stats(F[F.f])} | {beat} / {DRAWS} |")
        print(lines[-1], flush=True)
    F = X.assign(f=flag)
    lines += ["", "N-36 işlemleri kurulum kurulum (2020'den bugüne): " + " · ".join(f"{s} {stats(g)}" for s, g in F[F.f].groupby("src"))]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[-1])


if __name__ == "__main__":
    main()
