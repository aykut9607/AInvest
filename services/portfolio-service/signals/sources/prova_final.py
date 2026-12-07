r"""Improvement step 5 (Aykut, 5 Dec 2026): the account rehearsal of the algorithm after steps 1-4, with real timing.

1,000 USD. Each trade risks RISK (1.25 %, decided 5 Dec 2026 within Aykut's 1-3 % rule; the higher win rate makes the account smoother, so
1.25 % keeps the drawdown under the unfiltered algorithm's at 1 %) of the account realised at its ENTRY (2 % for a source trade with our divergence, step 18; at most 3 %);
its result is booked at its EXIT, so trades open at the same time do not compound on each other. Every setup keeps its own one-at-a-time
rule from the research trades. Drawdown on the realised account. Last 3 years and last year, each from 1,000 USD. For comparison the
algorithm of this morning (step 18, before the audit and the improvements) and after each step.

  .\venv\Scripts\python.exe -m signals.sources.prova_final     -> signals/reports/prova-son.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.sources.combine4 import algorithm_trades

OUT = Path(__file__).resolve().parents[1] / "reports" / "prova-son.md"
RISK = 0.0152          # the live engine's plan.ALGO_RISK (step 24); the setup weights (algo.WEIGHT) are applied to the trades' size by the caller


def rehearse(T: pd.DataFrame, risk: float = 0.01) -> dict:
    ev = []
    for i, t in enumerate(T.itertuples()):
        ev.append((t.time, 1, i))
        ev.append((t.exitTime, 0, i))                     # on the same timestamp, exits are booked before new entries
    ev.sort(key=lambda e: (e[0], e[1]))
    eq, peak, dd, risk_of, open_n, most = 1000.0, 1000.0, 0.0, {}, 0, 0
    for _, kind, i in ev:
        t = T.iloc[i]
        if kind == 1:
            risk_of[i] = eq * min(risk * float(t["size"]), 0.03)
            open_n += 1
            most = max(most, open_n)
        else:
            eq += risk_of.pop(i) * float(t.r)
            open_n -= 1
            peak = max(peak, eq)
            dd = max(dd, 1 - eq / peak)
    return {"n": len(T), "win": 100 * (T.r > 0).mean(), "R": float((T.r * T["size"]).sum()), "eq": eq, "dd": 100 * dd, "most": most}


def row(name: str, T: pd.DataFrame, end: pd.Timestamp, risk: float = RISK) -> str:
    cells = []
    for days in (3 * 365, 365):
        P = T[T.time >= end - pd.Timedelta(days=days)].reset_index(drop=True)
        r = rehearse(P, risk)
        cells.append(f"{r['n']} · %{r['win']:.1f} · {r['R']:+.1f}R · **{r['eq']:,.0f} $** · düşüş %{r['dd']:.1f} · aynı anda ≤ {r['most']}")
    return f"| {name} | " + " | ".join(cells) + " |"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, _ = algorithm_trades()
    end = X.time.max()
    lines = ["# Algoritmanın son hâli: 1.000 $ kasa provası (gerçek zamanlama)", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| algoritma | son 3 yıl: işlem · kazanma · R · kasa · en büyük düşüş · aynı anda açık | son 1 yıl |", "|---|---|---|",
             row("**son hâl** (B: uzak plan + nPOC + büyük hesap süzgeci), risk %1,25", X, end),
             row("aynı algoritma, risk %1", X, end, 0.01)]
    X0, _ = algorithm_trades("")
    lines.append(row("karşılaştırma: süzgeçsiz (kâr öncelikli taban), risk %1", X0, end, 0.01))
    for src in X.src.unique():
        lines.append(row(f"— yalnız {src}", X[X.src == src], end))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
