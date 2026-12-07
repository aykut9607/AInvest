r"""Step 45 (Aykut, 7 Dec 2026: "şuana kadar elediğin kuralları gözden geçir, sırf eskide başarısız diye; sonra başarı oranına ve R oranına
etkisi pozitifse bakarız"). The old data (2020-2023) is not a valid exam (Aykut: the market's volume then was not like today's). The
decisions that rested on it are measured again on the research data only, against today's algorithm (E):

  1. D + N-36: the big accounts' ratio against its own last 30 days instead of the fixed level (step 35, rejected on the old data only).
  2. N-25 only on v1 and M1 Pazartesi (step 39; the restriction was rejected on the old data only).
  3. N-54 small body x 1.5 (steps 43-44; failed the old-data exam only).

For each: trades, win rate (decisive, |r| > 0.1R), R (size-weighted) and the account (1,000 $, `prova_final`, weights `algo.WEIGHT`) at the
live risk and at E's largest drawdown, in the last 3 years and the last year. Positive = win rate AND R both up in both periods.

  .\venv\Scripts\python.exe -m signals.sources.step45_recheck     -> signals/reports/adim45-yeniden-bakis.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo, v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse
from signals.sources.step28_new_rules import win
from signals.sources.step35_relative_weights import at_dd, weighted
from signals.sources.step43_new_rules5 import features5

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim45-yeniden-bakis.md"
BOOST = 1.5


def row(T: pd.DataFrame) -> tuple[int, float, float]:
    return len(T), win(T), float((T.r * T["size"]).sum())


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    E, bars = algorithm_trades("E")
    end = E.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    disc = ((E.time >= s3) & (E.time < s1)).to_numpy()
    small = features5(E, bars, v1.frames_of(bars), disc)["N54"].fillna(False).to_numpy().astype(bool)
    cands = {
        "1. D + N-36 (göreli büyük hesap eşiği)": algorithm_trades("D", opposite=True)[0],
        "2. N-25 yalnız v1 ve M1 Pazartesi'de": algorithm_trades("E", wick_on=frozenset({"v1", "M1 Pazartesi"}))[0],
        "3. N-54 küçük gövde × 1,5": E.assign(size=E["size"] * np.where(small, BOOST, 1.0)),
    }
    periods = {"son 3 yıl": s3, "son 1 yıl": s1}
    lines = ["# Adım 45: eski veri yüzünden elenenlere yeniden bakış (yalnız son 3 yıl ve son 1 yıl)", "",
             "Aykut (7 Ara): eski veri (2020–2023) sağlıklı değil, o dönemde hacim bugünkü gibi değildi. Yalnız eski veri yüzünden elenen "
             "kararlar bugünkü algoritmayla (E) karşılaştırılır. Kazanma = sonuçlanan işlemler (|R| > 0,1); R = büyüklükle ağırlıklı toplam; "
             "kasa 1.000 $, risk %1,52 × kurulum ağırlıkları; ayrıca E'nin en büyük düşüşünde (risk ikiye bölmeyle). Olumlu = kazanma VE R iki "
             "dönemde de artıyor.", "",
             "| aday | dönem | işlem | kazanma | R | kasa %1,52 (düşüş) | kasa, E'nin düşüşünde |", "|---|---|---|---|---|---|---|"]
    base = {}
    for p, s in periods.items():
        T = E[E.time >= s].reset_index(drop=True)
        b = rehearse(weighted(T, algo.WEIGHT), RISK)
        base[p] = (*row(T), b)
        n, w, r = base[p][:3]
        lines.append(f"| E (bugün) | {p} | {n} | %{w:.1f} | {r:+.1f}R | {b['eq']:,.0f} $ (%{b['dd']:.1f}) | — |")
    verdicts = []
    for name, X in cands.items():
        good = True
        for p, s in periods.items():
            T = X[X.time >= s].reset_index(drop=True)
            n, w, r = row(T)
            bn, bw, br, b = base[p]
            a = rehearse(weighted(T, algo.WEIGHT), RISK)
            _, d = at_dd(weighted(T, algo.WEIGHT), b["dd"])
            sizing_only = n == bn and abs(w - bw) < 1e-9          # the same trades, only the size changes: the win rate cannot move
            good &= (sizing_only or w > bw + 1e-9) and r > br + 1e-9
            lines.append(f"| {name} | {p} | {n} ({n - bn:+d}) | %{w:.1f} ({w - bw:+.1f}) | {r:+.1f}R ({r - br:+.1f}) | "
                         f"{a['eq']:,.0f} $ (%{a['dd']:.1f}) | {d['eq']:,.0f} $ |")
            print(lines[-1], flush=True)
        note = 'işlemler aynı, yalnız büyüklük: kazanma değişmez, R iki dönemde de arttı' if sizing_only else 'kazanma ve R iki dönemde de arttı'
        verdicts.append(f"- {name}: {'**olumlu** (' + note + ')' if good else 'olumlu değil'}")
    lines += ["", *verdicts]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(verdicts))


if __name__ == "__main__":
    main()
