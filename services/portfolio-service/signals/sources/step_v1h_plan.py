r"""Improvement step 3 (Aykut, 5 Dec 2026; target win rate ~65 %): v1 and H with a small early take-profit in front of the far plan.

The far plan (30 % at 1.5R, 30 % at 3R, 20 % at 5R, 20 % at 8R; stop to entry at 1.5R, then to the previous target) wins only when
1.5R comes before the stop (~54 %). Variants put 20 % in front at 0.5R / 0.75R / 1.0R and move the stop to entry there; the rest of the
ladder keeps its levels, shares (scaled to 80 %) and stop moves. Same signals, entries, stops and fees as the research trades
(`step11_third.trades`). Alone and inside the algorithm (step 18 + improvement 1 B + improvement 2 V2). Also the same plans on HL (step 4).

  .\venv\Scripts\python.exe -m signals.sources.step_v1h_plan      -> signals/reports/iyilestirme3-v1h.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.divergence import step11_third as s11
from signals.divergence.step10_cvd import current
from signals.divergence.step13_long import hl_signals
from signals.live import v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.step_m2_exit import account, stats

OUT = Path(__file__).resolve().parents[1] / "reports" / "iyilestirme3-v1h.md"
from signals.sources.plans import plan_with_front, trades  # noqa: E402

PLANS = {"S0 bugün (uzak plan)": None, "S3 %20 0,5R'de": 0.5, "S1 %20 0,75R'de": 0.75, "S2 %20 1,0R'de": 1.0}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars5, funding)
    hl_ids = set(X[X.src == "HL"].time)
    js_hl = [j for j in hl_signals(F, funding, lambda f: f <= 0) if F["1h"].index[j] in hl_ids]   # HL with its OI confirmation
    end = X.time.max()
    last = end - pd.Timedelta(days=365)
    lines = ["# İyileştirme 3–4: v1, H (ve HL) için öne küçük erken kâr", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| plan | v1 + H: 3 yıl | 1 yıl | HL: 3 yıl | 1 yıl | algoritma (v1 + H değişir) 3 yıl | kasa | 1 yıl | kasa | "
             "algoritma (v1 + H + HL değişir) 3 yıl | kasa | 1 yıl | kasa |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    keep = X[~X.src.isin(["v1", "H", "HL"])]
    hl_now = X[X.src == "HL"]
    for name, lev in PLANS.items():
        plan, stops = plan_with_front(lev)
        T = pd.concat([trades(F["15m"], js_v1, s11.V1_ROOM, plan, stops).assign(src="v1"),
                       trades(F["1h"], js_h, v1.H_ROOM, plan, stops).assign(src="H")])
        T = T.assign(long=False, size=1.0)
        HLt = trades(F["1h"], js_hl, 1.547, plan, stops, side=1).assign(src="HL", long=True, size=1.0)
        A1 = pd.concat([keep, hl_now, T]).sort_values("time")
        A2 = pd.concat([keep, HLt, T]).sort_values("time")
        cells = [stats(T), stats(T[T.time >= last]), stats(HLt), stats(HLt[HLt.time >= last])]
        for A in (A1, A2):
            cells += [stats(A), f"{account(A):,.0f} $", stats(A[A.time >= last]), f"{account(A[A.time >= last]):,.0f} $"]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
        print(lines[-1], flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
