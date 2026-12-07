r"""Luck control for step 29's two single rules that raised the money: N-05 skip (122 plans) and N-09 x 1.5 (111 plans). The same number
of plans skipped / weighted at random (12 draws), scaled to today's largest drawdown; how often does chance end with at least as much
money, in the last 3 years and in the last year?

  .\venv\Scripts\python.exe -m signals.sources.step29_luck     -> signals/reports/adim29-sans.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.live import algo
from signals.sources.audit_algo import _inputs
from signals.sources.step25_elliott_weight import BASE_RISK
from signals.sources.step27_elliott_both import at_drawdown, replay, variant

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim29-sans.md"
GOAL = {("N05", 1095): 9751, ("N05", 365): 2782, ("N09", 1095): 8527, ("N09", 365): 2226}
COUNT = {"N05": (122, 0), "N09": (0, 111)}
DRAWS = 12


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    rng = np.random.default_rng(291)
    lines = ["# Adım 29 şans kontrolü", "", " ".join(__doc__.strip().split("\n\n")[0].split()), "",
             "| kural | son 3 yıl: rastgele en az bu kadar | son 1 yıl |", "|---|---|---|"]
    for k, (kd, kw) in COUNT.items():
        cells = []
        for days in (1095, 365):
            target = replay(plans, D, days, BASE_RISK)[0]["maxDrawdownPercent"]
            begin = (D.index[-1] - pd.Timedelta(days=days)).timestamp()
            inn = np.flatnonzero([p.time >= begin for p in plans])
            # the rule's plans in the window, scaled to the window's share (the counts are for the whole history)
            share = len(inn) / len(plans)
            nd, nw = int(round(kd * share)), int(round(kw * share))
            hits = 0
            for _ in range(DRAWS):
                pick = rng.permutation(inn)
                drop, w = np.zeros(len(plans), dtype=bool), np.zeros(len(plans), dtype=bool)
                drop[pick[:nd]] = True
                w[pick[nd:nd + nw]] = True
                hits += at_drawdown(variant(plans, drop, w), D, days, target, steps=7)[1]["end"] >= GOAL[(k, days)]
            cells.append(f"**{hits} / {DRAWS}**")
            print(k, days, hits, flush=True)
        lines.append(f"| {k} | {cells[0]} | {cells[1]} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-2:]))


if __name__ == "__main__":
    main()
