r"""Step 44 (6 Dec 2026). N-54 "the signal candle's body is at most 25 % of its range" passed the three exams of step 43. As step 40: on
top of today's research algorithm (E: C's trades, N-36 x 1.5), the N-54 trades are sized x 1.5 (x 2.25 when N-36 is also on), and the
account rehearsal (`prova_final`, weights `algo.WEIGHT`) is compared at the SAME largest drawdown as E, by bisection on the risk, in each
period: the last 3 years, the last year and the old data. Accepted if the money grows in all three. Luck: the same number of random trades
x 1.5, 12 draws.

  .\venv\Scripts\python.exe -m signals.sources.step44_small_body     -> signals/reports/adim44-kucuk-govde.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo, v1
from signals.sources import filters
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step33_old_data import OOS, all_bars, all_metrics
from signals.sources.step35_relative_weights import at_dd, weighted
from signals.sources.step39_new_rules3 import trades
from signals.sources.step43_new_rules5 import features5

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim44-kucuk-govde.md"
DRAWS = 12
BOOST = 1.5


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars = all_bars()
    X = trades("C", bars, all_metrics())
    opp = filters.opposite_recent(X)                    # N-36 on the whole history, as combine4 E does
    end = X.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    keep = (X.time >= OOS[0]).to_numpy()
    X, opp = X[keep].reset_index(drop=True), opp[keep]
    disc = ((X.time >= s3) & (X.time < s1)).to_numpy()
    flag = features5(X, bars, v1.frames_of(bars), disc)["N54"].fillna(False).to_numpy().astype(bool)
    base = weighted(X, algo.WEIGHT)
    base = base.assign(size=base["size"] * np.where(opp, filters.OPP_BOOST, 1.0))   # E
    periods = {"son 3 yıl": (s3, end + pd.Timedelta("1s")), "son 1 yıl": (s1, end + pd.Timedelta("1s")), "eski veri (2020–2023)": OOS}
    cut = lambda T, p: T[(T.time >= periods[p][0]) & (T.time < periods[p][1])].reset_index(drop=True)

    def boosted(mask: np.ndarray) -> pd.DataFrame:
        return base.assign(size=base["size"] * np.where(mask, BOOST, 1.0))

    rng = np.random.default_rng(44)
    lines = ["# Adım 44: N-54 (küçük gövde) × 1,5, kasa provası", "",
             "N-54 Adım 43'ün üç sınavını geçti. Bugünkü algoritmanın (E: N-36 × 1,5 dahil) üstüne N-54 işlemleri × 1,5 büyüklükle açılır "
             "(ikisi birden × 2,25); kasa (1.000 $) her dönemde E'nin en büyük düşüşünde karşılaştırılır (risk ikiye bölmeyle ayarlanır). "
             f"Şans: aynı sayıda ({int(flag.sum())}) rastgele işlem × 1,5, {DRAWS} deneme.", "",
             "| dönem | E: işlem · kazanma · R | E: kasa · düşüş | E + N-54 × 1,5: kasa (aynı düşüş) · risk | N-54 işlemleri | şans: N-54'ü geçen deneme |",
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
    F = X.assign(f=flag, o=opp)
    lines += ["", "N-54 işlemleri kurulum kurulum (2020'den bugüne): " + " · ".join(f"{s} {stats(g)}" for s, g in F[F.f].groupby("src")),
              "", f"N-54 ile N-36 birlikte: {int((flag & opp).sum())} işlem ({stats(F[F.f & F.o])})."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-3:]))


if __name__ == "__main__":
    main()
