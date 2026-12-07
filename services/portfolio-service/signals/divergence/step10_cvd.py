r"""Step 10 (Aykut, 30 Nov 2026): one more CVD confirmation, the idea that worked in step 9.

At the moment of the signal candle's high (as in step 9: the lower-frame candle holding the 5m bar of the high, closed by the signal's
close), rules 1 and 2:
  v1  + 5m CVD alone (step 9 also asked 5m RSI, which halved the trades)
  H   + 1h CVD (rule 2 confirmed on 30m)
Base: v1 with the volume-profile veto and stop room 0.911 % (steps 1, 4); H with the 30m CVD (step 9); far plan, entry at the close, one
trade at a time, the real exit. Criterion (Aykut): BOTH the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step10_cvd     -> signals/reports/adim10-cvd.md
"""

from __future__ import annotations

import sys
from pathlib import Path

from signals.data.perp_frames import load_5m
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step2 import trades
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.divergence.step9_confirm import extra
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim10-cvd.md"


def current(F: dict, bars5, funding) -> tuple[list[int], list[int]]:
    """The signals of the algorithm as accepted so far: v1 with the veto (step 1), H with the 30m CVD (step 9)."""
    js_v1 = v1.signals(F[v1.FRAME], F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1)
    js_h = v1.h_signals(F, funding, 0)
    return [j for j in js_v1 if j not in hit], extra(F, F[v1.H_FRAME], js_h, "30m", ("cvd",), "15m")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars5, funding)
    D15, DH = F[v1.FRAME], F[v1.H_FRAME]
    setups = {
        "v1 (15m, vetolu, stop %0,911)": (D15, js_v1, V1_ROOM, [("+ 5m CVD", extra(F, D15, js_v1, "5m", ("cvd",), None))]),
        "H (1h, + 30m CVD)": (DH, js_h, v1.H_ROOM, [("+ 1h CVD", extra(F, DH, js_h, "1h", ("cvd",), "30m"))]),
    }
    end = D15.index[-1]
    lines = ["# Adım 10: bir CVD onayı daha", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).", ""]
    for name, (D, js, room, variants) in setups.items():
        bp = periods(trades(D, js, room, lambda j: FAR), end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "",
                  "| onay | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|---|",
                  f"| bugün | {len(js)} | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |"]
        for label, keep in variants:
            p = periods(trades(D, keep, room, lambda j: FAR), end)
            s = {k: stats(v) for k, v in p.items()}
            lines.append(f"| {label} | {len(keep)} | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | "
                         f"{'✓' if passes(s, b) else '–'} | {'✓' if every_year(s, b) else '–'} |")
            for k in ("3y", "1y"):
                lines.append(f"|  {k}: kesin | | {b[k][0]} → {s[k][0]} işlem | kazanma %{b[k][1]:.1f} → %{s[k][1]:.1f} | R {b[k][2]:+.2f} → {s[k][2]:+.2f} | | | |")
            print(name, label, "geçti" if passes(s, b) else "geçmedi", flush=True)
        lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
