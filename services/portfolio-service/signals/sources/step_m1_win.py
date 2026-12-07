r"""Improvement step 2 (Aykut, 5 Dec 2026): M1 Monday wins rarely (35 %) but earns (+17.7R in 3 years). Why, and can its win rate rise
without losing the profit?

Diagnosis of today's plan (range >= 3 %, first deviation 1.114-1.214, stop >= 1.5 %, entries Tuesday-Thursday): how every trade ended
(stop, break-even before TP1, stop after TP1, TP3, week end). Then a few variants, alone and inside the algorithm (step-18 algorithm with
improvement 1 = M2 golden plan B; the M1 Monday trades swapped, everything else unchanged). Accepted only if win rate AND total R rise in
the last 3 years AND in the last year.

  .\venv\Scripts\python.exe -m signals.sources.step_m1_win      -> signals/reports/iyilestirme2-m1.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import v1
from signals.sources.combine2 import div_at
from signals.sources.combine4 import algorithm_trades
from signals.sources.m1_monday import day_vwap, ranges, trades as monday_trades
from signals.sources.step_m2_exit import account, stats

OUT = Path(__file__).resolve().parents[1] / "reports" / "iyilestirme2-m1.md"
VARIANTS = {
    "V0 bugün": ({}, None, 3.0),
    "V1 aralığa dönünce stop girişe çekilmez (yalnız TP1'de)": ({"inside_be": False}, None, 3.0),
    "V2 stop girişe çekilince %0,15 kârda": ({"be_lock": 0.15}, None, 3.0),
    "V3 V1 + V2": ({"inside_be": False, "be_lock": 0.15}, None, 3.0),
    "V4 yalnız uyumsuzluklu işlemler": ({}, "div", 3.0),
    "V5 Pazartesi aralığı ≥ %4": ({}, None, 4.0),
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    D, L5 = F["15m"], F["5m"]
    vw = day_vwap(bars5, D.index)
    end = X.time.max()
    last = end - pd.Timedelta(days=365)
    rest = X[X.src != "M1 Pazartesi"]
    lines = ["# İyileştirme 2: M1 Pazartesi'nin kazanma oranı", "", " ".join(__doc__.strip().split("\n\n")[1].split()), ""]
    rows = []
    for name, (kw, flt, min_range) in VARIANTS.items():
        M = pd.DataFrame(monday_trades(D, vw, ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=min_range, **kw))
        M = M[M.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
        M["div"] = div_at(D, L5, M.wick, M.side)
        if flt == "div":
            M = M[M["div"]]
        M["size"] = np.where(M["div"], 2.0, 1.0)
        M["long"] = M.side == "LONG"
        if name == "V0 bugün":
            lines += ["## Teşhis: bugünkü plan nasıl bitiyor", "", "| çıkış | son 3 yıl: işlem · ort. R | son 1 yıl |", "|---|---|---|"]
            for why, g in M.groupby("exit"):
                g1 = g[g.time >= last]
                lines.append(f"| {why} | {len(g)} · {g.r.mean():+.2f}R | {len(g1)} · {g1.r.mean() if len(g1) else 0:+.2f}R |")
            lines += ["", f"Kazanan ortalama {M[M.r > 0].r.mean():+.2f}R, kaybeden ortalama {M[M.r <= 0].r.mean():+.2f}R; "
                      f"−0,25R ile 0 arası (başa baş, kayıp sayılan) {int(((M.r > -0.25) & (M.r <= 0)).sum())} işlem.", ""]
        A = pd.concat([rest, M[["time", "r", "long", "size"]].assign(src="M1 Pazartesi")]).sort_values("time")
        rows.append((name, stats(M), stats(M[M.time >= last]), stats(A), f"{account(A):,.0f} $", stats(A[A.time >= last]),
                     f"{account(A[A.time >= last]):,.0f} $"))
    lines += ["## Çeşitler", "", "| çeşit | M1 3 yıl | M1 1 yıl | algoritma 3 yıl | kasa | algoritma 1 yıl | kasa |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {' | '.join(r)} |" for r in rows]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
