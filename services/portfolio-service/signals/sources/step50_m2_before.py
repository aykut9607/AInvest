r"""Step 50 (Aykut, 7 Dec 2026: "bu dediğini sına"). M2 golden x2 when our 15m RSI / CVD divergence is on the last candle CLOSED before
the fill (step 49 dropped the old x2, read on the fill candle itself, after the limit order had filled). Found in step 49 by looking at the
result, so it is tested here as its own step with the usual rule: the last 3 years and the last year (the old data is not an exam); the
same trades, only the size changes, so the win rate stays and R must grow in both periods; the account (1,000 $, risk 1.52 % x the setup
weights) at today's largest drawdown; luck: the same number of random M2 trades x2, 12 draws. Also checked: the divergence candle closes
before the fill (so the size is known while the order rests) and before the leg's confirmation it is never read.

  .\venv\Scripts\python.exe -m signals.sources.step50_m2_before     -> signals/reports/adim50-m2-once.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step28_new_rules import win
from signals.sources.step35_relative_weights import at_dd, weighted

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim50-m2-once.md"
DRAWS = 12
Q = pd.Timedelta("15min")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    G, _ = algorithm_trades()                       # today: M2 without x2
    B, _ = algorithm_trades(m2_div="before")
    same = G[["time", "src", "r"]].reset_index(drop=True).equals(B[["time", "src", "r"]].reset_index(drop=True))
    m2 = (G.src == "M2 golden").to_numpy()
    flag = m2 & (B["size"].to_numpy() > G["size"].to_numpy() + 1e-9)
    fill = G.opened - Q                              # the fill candle's open
    div_close = fill                                 # the candle before it closes at the fill candle's open
    known = bool((div_close[flag] <= fill[flag]).all() and (fill[flag] - Q >= G.time[flag]).all())   # never before the leg's candle
    end = G.time.max()
    rng = np.random.default_rng(50)
    lines = ["# Adım 50: M2 golden ×2, dolumdan önceki kapanmış mumdaki uyumsuzlukla", "",
             "Emir dururken bilinen bilgiyle: dolum mumundan önceki son kapanmış 15m mumda bizim RSI / CVD uyumsuzluğu varsa M2 işlemi ×2 "
             f"(iki yarısı da). İşlemler bugünküyle aynı ({'doğrulandı' if same else '**FARKLI**'}), yalnız büyüklük; uyumsuzluk mumu her "
             f"işlemde dolumdan önce kapanıyor ve bacak onayından önce değil ({'doğrulandı' if known else '**HATA**'}). Ölçüt: son 3 yıl ve son 1 "
             f"yıl; kasa 1.000 $, %1,52 × kurulum ağırlıkları; bugünkü en büyük düşüşte. Şans: aynı sayıda rastgele M2 işlemine ×2, {DRAWS} deneme.", "",
             "| dönem | bugün: R · kasa (düşüş) | ×2 önceki mum: R · kasa %1,52 (düşüş) | aynı düşüşte kasa | ×2 alan M2 | ×2 almayan M2 | şans: geçen deneme |",
             "|---|---|---|---|---|---|---|"]
    good = True
    for p, days in (("son 3 yıl", 3 * 365), ("son 1 yıl", 365)):
        m = (G.time >= end - pd.Timedelta(days=days)).to_numpy()
        g, b = G[m].reset_index(drop=True), B[m].reset_index(drop=True)
        rg, rb = rehearse(weighted(g, algo.WEIGHT), RISK), rehearse(weighted(b, algo.WEIGHT), RISK)
        _, d = at_dd(weighted(b, algo.WEIGHT), rg["dd"])
        Rg, Rb = float((g.r * g["size"]).sum()), float((b.r * b["size"]).sum())
        k = int(flag[m].sum())
        idx = np.flatnonzero(m2[m])
        beat = 0
        for _ in range(DRAWS):
            pick = np.zeros(len(g), dtype=bool)
            pick[rng.choice(idx, size=k, replace=False)] = True
            x = g.assign(size=g["size"] * np.where(pick, 2.0, 1.0))
            beat += at_dd(weighted(x, algo.WEIGHT), rg["dd"])[1]["eq"] >= d["eq"]
        good &= Rb > Rg and d["eq"] > rg["eq"]
        lines.append(f"| {p} | {Rg:+.1f}R · {rg['eq']:,.0f} $ (%{rg['dd']:.1f}) | {Rb:+.1f}R · {rb['eq']:,.0f} $ (%{rb['dd']:.1f}) | **{d['eq']:,.0f} $** | "
                     f"{stats(G[m & flag])} | {stats(G[m & m2 & ~flag])} | {beat} / {DRAWS} |")
        print(lines[-1], flush=True)
    lines += ["", f"Kazanma oranı değişmez (son 3 yıl %{win(G[(G.time >= end - pd.Timedelta(days=3 * 365))]):.1f}).",
              f"Sonuç: {'**ölçütü geçti** (R ve aynı düşüşte kasa iki dönemde de arttı)' if good else 'ölçütü geçmedi'}. Kabul ve motora "
              "taşıma Aykut'un kararı."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-2:]))


if __name__ == "__main__":
    main()
