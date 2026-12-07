r"""Step 41 (Aykut, 6 Dec 2026: "N-36 kabul, araştırma toplamına ekle"). The research algorithm with N-36 (variant E of
`combine4.algorithm_trades`, now the default: C + a trade decided within 24 h after an opposite-direction decision of the algorithm is sized
x 1.5) against C. Research data: the last 3 years and the last year; old data (2020-09 .. 2023-11) from the run on the joined bars of step 39
(N-36 is sizing only, so E there = C's trades with `filters.opposite_recent`). Account rehearsal of `prova_final` (1,000 $, weights
`algo.WEIGHT`): at the live risk 1.52 %, and E at C's largest drawdown (risk by bisection).

  .\venv\Scripts\python.exe -m signals.sources.step41_opposite_accept     -> signals/reports/adim41-ters-sinyal-kabul.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo
from signals.sources import filters
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step33_old_data import OOS
from signals.sources.step35_relative_weights import at_dd, weighted

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim41-ters-sinyal-kabul.md"
OLD_C = Path(__file__).resolve().parents[2] / "data" / "work" / "algo-trades-C-2020.pkl"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    C, _ = algorithm_trades("C")
    E, _ = algorithm_trades("E")
    same = (E[["time", "src", "r"]].reset_index(drop=True).equals(C[["time", "src", "r"]].reset_index(drop=True)))
    end = C.time.max()
    A = pd.read_pickle(OLD_C)
    A = A.assign(boost=filters.opposite_recent(A))           # on the whole history, so a decision just before 2020-09 still counts
    A = A[(A.time >= OOS[0]) & (A.time < OOS[1])].reset_index(drop=True)
    O = A.drop(columns="boost")
    OE = O.assign(size=O["size"] * np.where(A.boost, filters.OPP_BOOST, 1.0))
    sets = {"son 3 yıl": (C[C.time >= end - pd.Timedelta(days=3 * 365)], E[E.time >= end - pd.Timedelta(days=3 * 365)]),
            "son 1 yıl": (C[C.time >= end - pd.Timedelta(days=365)], E[E.time >= end - pd.Timedelta(days=365)]),
            "eski veri (09.2020 – 11.2023)": (O, OE)}
    lines = ["# Adım 41: N-36 (ters yönde yakın sinyal × 1,5) araştırma toplamında", "",
             "Araştırma algoritması artık E = C + N-36: algoritma son 24 saatte ters yönde bir işleme karar verdiyse yeni işlem 1,5 kat büyük. "
             f"İşlemlerin kendisi C ile aynı ({'doğrulandı' if same else '**FARKLI**'}). Kasa 1.000 $, bugünkü risk %1,52 × kurulum ağırlıkları; "
             "ayrıca E, C'nin en büyük düşüşünde (risk ikiye bölmeyle).", "",
             "| dönem | işlem · kazanma | R: C → E | kasa %1,52 risk: C → E (düşüş) | E, C'nin düşüşünde: kasa · risk | büyütülen işlem |",
             "|---|---|---|---|---|---|"]
    for name, (c, e) in sets.items():
        c, e = c.reset_index(drop=True), e.reset_index(drop=True)
        rc, re_ = rehearse(weighted(c, algo.WEIGHT), RISK), rehearse(weighted(e, algo.WEIGHT), RISK)
        risk, rd = at_dd(weighted(e, algo.WEIGHT), rc["dd"])
        boosted = e[e["size"].to_numpy() > c["size"].to_numpy() + 1e-9] if len(c) == len(e) else e.iloc[:0]
        print(name, len(c), len(e), flush=True)
        lines.append(f"| {name} | {len(c)} · %{stats(c).split('%')[1].split(' ')[0]} | {(c.r * c['size']).sum():+.1f}R → **{(e.r * e['size']).sum():+.1f}R** | "
                     f"{rc['eq']:,.0f} $ (%{rc['dd']:.1f}) → **{re_['eq']:,.0f} $** (%{re_['dd']:.1f}) | **{rd['eq']:,.0f} $** · %{100 * risk:.2f} | "
                     f"{stats(boosted)} |")
        print(lines[-1], flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
