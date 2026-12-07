r"""Step 46 (Aykut, 7 Dec 2026: "N-54 kabul, araştırma toplamına ekle"). The research algorithm with N-54 (variant F of
`combine4.algorithm_trades`, now the default: E + a trade whose signal candle's body is at most 25 % of its range is sized x 1.5, on top of
N-36) against E, in the last 3 years and the last year (the old data is not an exam, 7 Dec 2026). Checks: the trades are those of E, and
`filters.small_body` flags exactly the trades of N-54 in step 43. Account rehearsal of `prova_final` (1,000 $, weights `algo.WEIGHT`): at
the live risk 1.52 %, and F at E's largest drawdown (risk by bisection).

  .\venv\Scripts\python.exe -m signals.sources.step46_small_body_accept     -> signals/reports/adim46-kucuk-govde-kabul.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo, v1
from signals.sources import filters
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step35_relative_weights import at_dd, weighted
from signals.sources.step43_new_rules5 import features5

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim46-kucuk-govde-kabul.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    E, bars = algorithm_trades("E")
    Fx, _ = algorithm_trades()
    same = Fx[["time", "src", "r"]].reset_index(drop=True).equals(E[["time", "src", "r"]].reset_index(drop=True))
    fr = v1.frames_of(bars)
    flag = filters.small_body(E, fr["15m"], fr["1h"])
    ref = features5(E, bars, fr, np.zeros(len(E), dtype=bool) | True)["N54"].fillna(False).to_numpy().astype(bool)
    end = E.time.max()
    lines = ["# Adım 46: N-54 (küçük gövde × 1,5) araştırma toplamında", "",
             "Araştırma algoritması artık F = E + N-54: sinyal mumunun gövdesi aralığının en çok %25'iyse işlem 1,5 kat büyük (N-36 ile birlikte "
             f"× 2,25). İşlemler E ile aynı ({'doğrulandı' if same else '**FARKLI**'}); `filters.small_body` Adım 43'ün N-54 işaretleriyle "
             f"{'aynı' if (flag == ref).all() else '**FARKLI**'} ({int(flag.sum())} işlem). Kasa 1.000 $, bugünkü risk %1,52 × kurulum ağırlıkları; "
             "ayrıca F, E'nin en büyük düşüşünde (risk ikiye bölmeyle). Eski veri sınav değil (Aykut, 7 Ara).", "",
             "| dönem | işlem · kazanma | R: E → F | kasa %1,52 risk: E → F (düşüş) | F, E'nin düşüşünde: kasa · risk | büyütülen işlem |",
             "|---|---|---|---|---|---|"]
    for name, days in (("son 3 yıl", 3 * 365), ("son 1 yıl", 365)):
        s = end - pd.Timedelta(days=days)
        e, f = E[E.time >= s].reset_index(drop=True), Fx[Fx.time >= s].reset_index(drop=True)
        re_, rf = rehearse(weighted(e, algo.WEIGHT), RISK), rehearse(weighted(f, algo.WEIGHT), RISK)
        risk, rd = at_dd(weighted(f, algo.WEIGHT), re_["dd"])
        boosted = e[flag[(E.time >= s).to_numpy()]]
        lines.append(f"| {name} | {len(e)} · %{stats(e).split('%')[1].split(' ')[0]} | {(e.r * e['size']).sum():+.1f}R → **{(f.r * f['size']).sum():+.1f}R** | "
                     f"{re_['eq']:,.0f} $ (%{re_['dd']:.1f}) → **{rf['eq']:,.0f} $** (%{rf['dd']:.1f}) | **{rd['eq']:,.0f} $** · %{100 * risk:.2f} | "
                     f"{stats(boosted)} |")
        print(lines[-1], flush=True)
    s3 = (E.time >= end - pd.Timedelta(days=3 * 365)).to_numpy()
    lines += ["", "Büyütülen işlemler kurulum kurulum (son 3 yıl): "
              + " · ".join(f"{k} {stats(g)}" for k, g in E[flag & s3].groupby("src")), "",
              "Motor değişmedi (yalnız istenince). `algo_check` artık F ile karşılaştırır: büyüklük farkları N-36 ve N-54'ten gelir."]
    print(lines[2])
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
