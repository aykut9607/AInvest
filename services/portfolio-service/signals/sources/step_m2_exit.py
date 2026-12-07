r"""Improvement step 1 (Aykut, 5 Dec 2026): M2 golden wins often (71 %) but earns almost nothing. Why, and can the exit plan fix it?

Diagnosis of today's plan (4h legs >= 8.7 %, fills 0.64 / 0.786, stop the average +/- 2.5 %, 25 % at the day's VWAP then stop to the average,
the rest at 0.382): how every trade ended (stop, stop after a profit, target, the leg changed, the setup's life) and the average R of each.
Then a small set of exit-plan variants (`m2_rules.fib_setups` options), alone and inside the algorithm (the M2 golden trades swapped,
everything else unchanged). Accepted only if win rate AND total R rise in the last 3 years AND in the last year.

  .\venv\Scripts\python.exe -m signals.sources.step_m2_exit      -> signals/reports/iyilestirme1-m2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.live import v1
from signals.sources.combine2 import div_at
from signals.sources.combine4 import algorithm_trades
from signals.sources.m1_monday import day_vwap
from signals.sources.m2_rules import fib_setups

OUT = Path(__file__).resolve().parents[1] / "reports" / "iyilestirme1-m2.md"
VARIANTS = {
    "bugün": {},
    "A: bacak değişince kapatma (taşı)": {"hold": True},
    "B: A + VWAP'ta erken kâr / stop ortalamaya yok": {"hold": True, "tp1": False},
    "C: A + ikinci hedef bacak ucu (0)": {"hold": True, "rest2_at": 0.0},
    "D: A + B + C": {"hold": True, "tp1": False, "rest2_at": 0.0},
    "E: A + stop %2": {"hold": True, "stop_pct": 2.0},
    "F: A + VWAP kârı var, stop ortalamaya çekilmez": {"hold": True, "be_on_tp1": False},
    "G: A + stop ortalamaya yolun yarısında": {"hold": True, "be_on_tp1": False, "be_frac": 0.5},
}


def stats(T: pd.DataFrame) -> str:
    if not len(T):
        return "0"
    return f"{len(T)} · %{100 * (T.r > 0).mean():.1f} · {(T.r * T['size']).sum():+.1f}R"


def account(T: pd.DataFrame) -> float:
    e = 1000.0
    for r, s in zip(T.sort_values("time").r, T.sort_values("time")["size"]):
        e *= 1 + 0.01 * min(s, 3.0) * r
    return e


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    D, L5 = F["15m"], F["5m"]
    H4 = frame(bars5, "4h")
    vw = day_vwap(bars5, D.index).to_numpy()
    end = X.time.max()
    last = end - pd.Timedelta(days=365)
    rest = X[X.src != "M2 golden"]
    lines = ["# İyileştirme 1: M2 golden'ın çıkış planı", "", " ".join(__doc__.strip().split("\n\n")[1].split()), ""]
    rows = []
    for name, kw in VARIANTS.items():
        G = pd.DataFrame(fib_setups(D, H4, "4h", vw, 0.382, "avg2.5", 8.7, **kw))
        G["div"] = div_at(D, L5, G.fillTime, G.side)
        G["size"] = np.where(G["div"], 2.0, 1.0)
        G["long"] = G.side == "LONG"
        if name == "bugün":
            lines += ["## Teşhis: bugünkü plan nasıl bitiyor", "", "| çıkış | son 3 yıl: işlem · ort. R | son 1 yıl |", "|---|---|---|"]
            for why, g in G.groupby("exit"):
                g1 = g[g.time >= last]
                lines.append(f"| {why} | {len(g)} · {g.r.mean():+.2f}R | {len(g1)} · {g1.r.mean() if len(g1) else 0:+.2f}R |")
            w, lo = G[G.r > 0], G[G.r <= 0]
            lines += ["", f"Kazanan ortalama {w.r.mean():+.2f}R, kaybeden ortalama {lo.r.mean():+.2f}R (son 3 yıl, büyüklük hariç).", ""]
        A = pd.concat([rest, G[["time", "r", "long", "size"]].assign(src="M2 golden")]).sort_values("time")
        rows.append((name, stats(G), stats(G[G.time >= last]), stats(A), f"{account(A):,.0f} $", stats(A[A.time >= last]),
                     f"{account(A[A.time >= last]):,.0f} $"))
    lines += ["## Çeşitler", "", "| çeşit | M2 golden 3 yıl | M2 golden 1 yıl | algoritma 3 yıl | kasa | algoritma 1 yıl | kasa |",
              "|---|---|---|---|---|---|---|"]
    lines += [f"| {' | '.join(r)} |" for r in rows]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
