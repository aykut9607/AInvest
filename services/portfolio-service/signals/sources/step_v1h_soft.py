r"""Keep ~65 % win rate WITHOUT losing profit (Aykut, 5 Dec 2026).

Step 3's S2 (20 % at 1R, stop to entry) reached 65 % but cost a third of the account: winners that came back to entry after 1R and then
ran to 3-8R were stopped at entry. Here the stop after the front part goes only to a small loss on what is left (`after` R), and the
front part is big enough that such an exit is still a net win: share x level - (1 - share) x after >= 0.12R (the fee is ~0.06-0.10R).
From 1.5R on the far plan as before. Grid: share 25 / 33 / 50 %, level 0.75 / 1.0R, after 0 / 0.2 / 0.35R (only the combinations that
keep the exit a win). v1 and H change; M2 golden (plan B), M1 Monday (V2) and HL as today. Goal: win rate ~63-65 % in both periods AND
the account at least as high as before step 3 (3,230 $ / 1,516 $). The number of variants tried is printed: picking the best of many
favours luck.

  .\venv\Scripts\python.exe -m signals.sources.step_v1h_soft      -> signals/reports/iyilestirme6-yumusak.md
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import pandas as pd

from signals.divergence import step11_third as s11
from signals.divergence.step10_cvd import current
from signals.live import v1
from signals.sources.combine4 import algorithm_trades
from signals.sources.plans import plan_with_front, trades
from signals.sources.prova_final import rehearse

OUT = Path(__file__).resolve().parents[1] / "reports" / "iyilestirme6-yumusak.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    F = v1.frames_of(bars5)
    js_v1, js_h = current(F, bars5, v1.funding_series())
    keep = X[~X.src.isin(["v1", "H"])]
    end = X.time.max()
    combos = [(None, 0.0, 0.0)] + [(lv, sh, af) for sh, lv, af in itertools.product((0.25, 1 / 3, 0.5), (0.75, 1.0), (0.0, 0.2, 0.35))
                                   if sh * lv - (1 - sh) * af >= 0.12]
    lines = ["# Kârı düşürmeden %65: erken kârdan sonra yumuşak stop", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Denenen çeşit: {len(combos) - 1} (+ bugünkü uzak plan).", "",
             "| ilk parça | seviye | sonra stop | algoritma 3 yıl: işlem · kazanma · R · kasa | 1 yıl | hedefe uyuyor mu |", "|---|---|---|---|---|---|"]
    best = []
    for lv, sh, af in combos:
        plan, stops = plan_with_front(lv, sh, af)
        T = pd.concat([trades(F["15m"], js_v1, s11.V1_ROOM, plan, stops).assign(src="v1"),
                       trades(F["1h"], js_h, v1.H_ROOM, plan, stops).assign(src="H")]).assign(long=False, size=1.0)
        A = pd.concat([keep, T]).sort_values("time").reset_index(drop=True)
        r3 = rehearse(A[A.time >= end - pd.Timedelta(days=3 * 365)].reset_index(drop=True))
        r1 = rehearse(A[A.time >= end - pd.Timedelta(days=365)].reset_index(drop=True))
        ok = r3["win"] >= 63 and r1["win"] >= 63 and r3["eq"] >= 3230 and r1["eq"] >= 1516
        name = ("uzak plan (3. adımdan önce)", "—", "—") if lv is None else (f"%{100 * sh:.0f}", f"{lv}R", f"−{af}R" if af else "giriş")
        lines.append(f"| {name[0]} | {name[1]} | {name[2]} | {r3['n']} · %{r3['win']:.1f} · {r3['R']:+.1f}R · {r3['eq']:,.0f} $ | "
                     f"{r1['n']} · %{r1['win']:.1f} · {r1['R']:+.1f}R · {r1['eq']:,.0f} $ | {'✓' if ok else ''} |")
        print(lines[-1], flush=True)
        best.append((ok, r3["eq"] + r1["eq"], lines[-1]))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
