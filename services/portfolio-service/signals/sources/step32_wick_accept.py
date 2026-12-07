r"""Step 32 (Aykut, 6 Dec 2026: "N-25 kabul, araştırma toplamına ekle"). The research algorithm with the wick filter N-25 (variant C of
`combine4.algorithm_trades`, now the default) against the one before it (variant B). The filter acts on the SIGNALS of every setup, before
the one-trade-at-a-time choice (v1 / H / HL), and on the M2 golden / M1 Monday trade lists. Research trades (win rate on decisive trades,
|r| > 0.1R) and the account rehearsal of `prova_final` (1,000 $, the live risk 1.52 % times the setup weights of `algo.WEIGHT`), and C again with its risk raised to B's largest drawdown.

  .\venv\Scripts\python.exe -m signals.sources.step32_wick_accept     -> signals/reports/adim32-fitil-kabul.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.live import algo
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim32-fitil-kabul.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    runs = {"önce (B)": algorithm_trades("B")[0], "N-25 ile (C)": algorithm_trades("C")[0]}
    end = runs["önce (B)"].time.max()
    lines = ["# Adım 32: N-25 (ret fitili) araştırma toplamında", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| algoritma | son 3 yıl: işlem · kazanma · R | kasa · düşüş | son 1 yıl: işlem · kazanma · R | kasa · düşüş |", "|---|---|---|---|---|"]
    for name, X in runs.items():
        W = X.assign(size=X["size"] * X.src.map(algo.WEIGHT).fillna(1.0))
        cells = []
        for days in (3 * 365, 365):
            T = X[X.time >= end - pd.Timedelta(days=days)].reset_index(drop=True)
            r = rehearse(W[W.time >= end - pd.Timedelta(days=days)].reset_index(drop=True), RISK)
            cells += [stats(T), f"**{r['eq']:,.0f} $** · %{r['dd']:.1f}"]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
        print(lines[-1], flush=True)
    # C at B's drawdown (risk found by bisection per period), as step 31 compared the variants
    Bw = runs["önce (B)"].assign(size=lambda d: d["size"] * d.src.map(algo.WEIGHT).fillna(1.0))
    Cw = runs["N-25 ile (C)"].assign(size=lambda d: d["size"] * d.src.map(algo.WEIGHT).fillna(1.0))
    cells = []
    for days in (3 * 365, 365):
        cut = end - pd.Timedelta(days=days)
        target = rehearse(Bw[Bw.time >= cut].reset_index(drop=True), RISK)["dd"]
        Tc = Cw[Cw.time >= cut].reset_index(drop=True)
        lo, hi = 0.004, 0.035
        for _ in range(14):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if rehearse(Tc, mid)["dd"] <= target else (lo, mid)
        r = rehearse(Tc, lo)
        cells += [f"risk %{100 * lo:.2f}", f"**{r['eq']:,.0f} $** · %{r['dd']:.1f}"]
    lines.append("| N-25 ile (C), B'nin düşüşünde | " + " | ".join(cells) + " |")
    print(lines[-1], flush=True)
    lines += ["", "Kurulum kurulum (son 3 yıl / son yıl):", "", "| kurulum | önce (B) | N-25 ile (C) |", "|---|---|---|"]
    B, C = runs["önce (B)"], runs["N-25 ile (C)"]
    s1 = end - pd.Timedelta(days=365)
    for src in B.src.unique():
        b, c = B[(B.src == src) & (B.time >= end - pd.Timedelta(days=3 * 365))], C[(C.src == src) & (C.time >= end - pd.Timedelta(days=3 * 365))]
        lines.append(f"| {src} | {stats(b)} / {stats(b[b.time >= s1])} | {stats(c)} / {stats(c[c.time >= s1])} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-7:]))


if __name__ == "__main__":
    main()
