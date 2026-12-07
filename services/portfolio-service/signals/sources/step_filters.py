r"""Can the three context filters found in deep_trades (new data: positioning, basis, naked daily POC) lift the win rate without
cutting the profit? (Aykut, 5 Dec 2026)

Filters (cuts = terciles of the discovery years, i.e. the first two years of the 3-year window; v1 and H only, the source setups keep
their trades):
  npoc   no v1 trade when a naked daily POC is closer than the lower tercile of npoc_dist
  basis  no v1 trade when the perp-spot basis is in its lower tercile
  lstop  no v1 / H trade when the big accounts' long / short ratio is in its lower tercile
Every combination, on the far plan (profit first) and on step 3's S2 plan (20 % at 1R). Account rehearsal with real timing.

  .\venv\Scripts\python.exe -m signals.sources.step_filters     -> signals/reports/iyilestirme7-suzgec.md
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence import step11_third as s11
from signals.divergence.step10_cvd import current
from signals.live import v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.deep_trades import context
from signals.sources.plans import FAR, FAR_STOPS, plan_with_front, trades as plan_trades
from signals.sources.prova_final import rehearse

OUT = Path(__file__).resolve().parents[1] / "reports" / "iyilestirme7-suzgec.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    js_v1, js_h = current(F, bars5, v1.funding_series())
    src_trades = X[~X.src.isin(["v1", "H"])]
    end = X.time.max()
    start3, last = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    lines = ["# Yeni verilerle süzgeç: kazanma oranı kâr düşmeden artar mı?", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| plan | süzgeç | son 3 yıl: işlem · kazanma · R · kasa · düşüş | son 1 yıl |", "|---|---|---|---|"]
    for pname, (plan, stops) in (("uzak plan", (FAR, FAR_STOPS)), ("S2 (%20 1R'de)", plan_with_front(1.0))):
        vh = pd.concat([plan_trades(F["15m"], js_v1, s11.V1_ROOM, plan, stops).assign(src="v1"),
                        plan_trades(F["1h"], js_h, v1.H_ROOM, plan, stops).assign(src="H")]).assign(long=False, size=1.0).reset_index(drop=True)
        vh = vh.join(context(vh, bars5)[["npoc_dist", "basis", "ls_top"]])
        disc = vh[(vh.time >= start3) & (vh.time < start3 + pd.Timedelta(days=730))]
        cut = {"npoc": disc[disc.src == "v1"].npoc_dist.quantile(1 / 3), "basis": disc[disc.src == "v1"].basis.quantile(1 / 3),
               "lstop": disc.ls_top.quantile(1 / 3)}
        veto = {"npoc": (vh.src == "v1") & (vh.npoc_dist <= cut["npoc"]),
                "basis": (vh.src == "v1") & (vh.basis <= cut["basis"]),
                "lstop": vh.ls_top <= cut["lstop"]}
        for k in range(0, 4):
            for combo in itertools.combinations(("npoc", "basis", "lstop"), k):
                drop = np.zeros(len(vh), dtype=bool)
                for c in combo:
                    drop |= veto[c].fillna(False).to_numpy()
                A = pd.concat([src_trades, vh[~drop][X.columns.intersection(vh.columns)]]).sort_values("time").reset_index(drop=True)
                r3 = rehearse(A[A.time >= start3].reset_index(drop=True))
                r1 = rehearse(A[A.time >= last].reset_index(drop=True))
                lines.append(f"| {pname} | {' + '.join(combo) or 'yok'} | {r3['n']} · %{r3['win']:.1f} · {r3['R']:+.1f}R · {r3['eq']:,.0f} $ · "
                             f"%{r3['dd']:.1f} | {r1['n']} · %{r1['win']:.1f} · {r1['R']:+.1f}R · {r1['eq']:,.0f} $ · %{r1['dd']:.1f} |")
                print(lines[-1], flush=True)
    lines += ["", f"Eşikler (keşif yıllarının alt üçte biri): npoc_dist ≤ %{100 * cut['npoc']:.2f}, basis ≤ %{100 * cut['basis']:.3f}, "
              f"ls_top ≤ {cut['lstop']:.3f} (S2 satırları)."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
