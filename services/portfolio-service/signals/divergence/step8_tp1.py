r"""Step 8 (Aykut, 30 Nov 2026): a closer first take-profit. Today (far plan): 30 % at 1.5 R, 30 % at 3 R, 20 % at 5 R, 20 % at 8 R.

The win rate is the chance that the price reaches the first take-profit before the stop. Variants: the first take-profit at 1 R or 1.25 R,
the rest of the plan unchanged; the stop goes to the entry at the first take-profit (as today). Base: v1 with the volume-profile veto and
stop room 0.911 % (steps 1, 4), H unchanged; entry at the close, one trade at a time, the real exit. Criterion (Aykut): BOTH the total R AND
the win rate rise over the last three years AND over the last year. Also shown: each of the three years.

  .\venv\Scripts\python.exe -m signals.divergence.step8_tp1     -> signals/reports/adim8-ilk-hedef.md
"""

from __future__ import annotations

import sys
from pathlib import Path

from signals.data.perp_frames import load_5m
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step2 import trades
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
FIRSTS = (1.0, 1.25)
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim8-ilk-hedef.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1 = v1.signals(F[v1.FRAME], F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1)
    setups = {"v1 (15m, vetolu, stop %0,911)": (F[v1.FRAME], [j for j in js_v1 if j not in hit], V1_ROOM),
              "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM)}
    end = F[v1.FRAME].index[-1]
    lines = ["# Adım 8: ilk kâr hedefi daha yakın", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).", ""]
    for name, (D, js, room) in setups.items():
        bp = periods(trades(D, js, room, lambda j: FAR), end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "",
                  "| ilk hedef | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|",
                  f"| bugün: 1,5R | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |"]
        best = None
        for first in FIRSTS:
            plan = [(first, FAR[0][1])] + FAR[1:]
            p = periods(trades(D, js, room, lambda j, plan=plan: plan), end)
            s = {k: stats(v) for k, v in p.items()}
            ok, ev = passes(s, b), every_year(s, b)
            lines.append(f"| {first:g}R | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | {'✓' if ok else '–'} | {'✓' if ev else '–'} |")
            if ok and (best is None or s["3y"][2] + s["1y"][2] > best[0]):
                best = (s["3y"][2] + s["1y"][2], first, p)
        lines += ["", (f"**Ölçütü geçen en iyi: ilk hedef {best[1]:g}R.** Son 3 yıl {cell(bp['3y'])} → {cell(best[2]['3y'])}; "
                       f"son 1 yıl {cell(bp['1y'])} → {cell(best[2]['1y'])}.") if best else "Ölçütü geçen seçenek yok.", ""]
        print(name, "en iyi:", best[1] if best else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
