r"""Step 12 (Aykut, 30 Nov 2026): the third setup one frame DOWN. H's recipe on 30m, fixed before measuring:

  H30 (30m)  30m new high; at the 5m moment of the high: 30m RSI, 15m RSI and CVD, 5m RSI and CVD divergence (5m rule 2 unconfirmed); no
             active 2h leg; 0 <= funding <= 0.01 %; stop = high + 1.078 % (the 30m SFP room of backtest 2), at most 5 %
Every lower candle must have closed by the signal's close. Far plan, entry at the close, one trade at a time, its own slot. Criterion
(Aykut), on the whole algorithm (v1 + H + H30): BOTH the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step12_30m     -> signals/reports/adim12-30m.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.divergence import step11_third as s11
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step10_cvd import current
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.live import v1

RECIPE = {"frame": "30m", "checks": (("30m", ("rsi",)), ("15m", ("rsi", "cvd")), ("5m", ("rsi", "cvd"))), "leg": "2h",
          "room": 1.078, "max_stop": 5.0}
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim12-30m.md"


class _Frames(dict):
    """F with no lower frame for 5m (its rule 2 is unconfirmed, as everywhere)."""
    def __getitem__(self, key):
        return None if key is None else super().__getitem__(key)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = _Frames(v1.frames_of(bars5))
    F["2h"] = frame(bars5, "2h")
    s11.LOWER.setdefault("5m", None)
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars5, funding)
    end = F[v1.FRAME].index[-1]
    t_v1 = s11.trades(F[v1.FRAME], js_v1, s11.V1_ROOM)
    t_h = s11.trades(F[v1.H_FRAME], js_h, v1.H_ROOM)
    base = pd.concat([t_v1, t_h], ignore_index=True)
    bp = periods(base, end)
    b = {k: stats(v) for k, v in bp.items()}
    js = s11.recipe_signals(F, funding, RECIPE)
    t = s11.trades(F["30m"], js, RECIPE["room"], RECIPE["max_stop"])
    p1 = periods(t, end)
    p = periods(pd.concat([base, t], ignore_index=True), end)
    s = {k: stats(v) for k, v in p.items()}
    lines = ["# Adım 12: üçüncü kurulum, H'nin tarifi 30m'de", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).", "",
             "| | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|---|",
             f"| H30 tek başına | {len(js)} | {cell(p1['3y'])} | {cell(p1['1y'])} | {cell(p1['y1'])} | {cell(p1['y2'])} | | |",
             f"| v1 + H (bugün) | | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |",
             f"| v1 + H + H30 | | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | "
             f"{'✓' if passes(s, b) else '–'} | {'✓' if every_year(s, b) else '–'} |"]
    for k in ("3y", "1y"):
        lines.append(f"|  {k}: kesin | | {b[k][0]} → {s[k][0]} işlem | kazanma %{b[k][1]:.1f} → %{s[k][1]:.1f} | R {b[k][2]:+.2f} → {s[k][2]:+.2f} | | | |")
    lines.append("")
    print("H30 sinyal", len(js), "işlem", len(t), "toplamda", "geçti" if passes(s, b) else "geçmedi", flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
