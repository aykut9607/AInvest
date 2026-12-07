r"""Step 4 (Aykut, 30 Nov 2026): where the stop goes. Today: the signal's high + the frame's SFP room (v1 0.729 %, H 1.747 %).

The room is multiplied by 0.5 / 0.75 / 1.25 / 1.5 / 2 (the far plan, entry at the close, one trade at a time, the real exit; v1 with the
volume-profile veto). Criterion (Aykut: "son 3 yılı ayrı, son yılı ayrı check et, 2-1 değil"): a change is taken only if it raises BOTH
the total R AND the win rate over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step4_stop     -> signals/reports/adim4-stop.md
"""

from __future__ import annotations

import sys
from pathlib import Path

from signals.data.perp_frames import load_5m
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step2 import trades
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
FACTORS = (0.5, 0.75, 1.25, 1.5, 2.0)
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim4-stop.md"


def passes(s: dict, b: dict) -> bool:
    return all(s[p][2] > b[p][2] and s[p][1] > b[p][1] for p in ("3y", "1y"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1 = v1.signals(F[v1.FRAME], F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1)
    setups = {"v1 (15m, vetolu)": (F[v1.FRAME], [j for j in js_v1 if j not in hit], v1.ROOM_PERCENT),
              "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM)}
    end = F[v1.FRAME].index[-1]
    lines = ["# Adım 4: stopun yeri (SFP payı)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R. Ölçüt: son 3 yılda VE son 1 yılda hem toplam R hem kazanma oranı artmalı.", ""]
    for name, (D, js, room) in setups.items():
        bp = periods(trades(D, js, room, lambda j: FAR), end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "", "| stop payı | **son 3 yıl** | **son 1 yıl** | ölçüt |", "|---|---|---|---|",
                  f"| bugün: %{room:.3f} | {cell(bp['3y'])} | {cell(bp['1y'])} | – |"]
        best = None
        for m in FACTORS:
            p = periods(trades(D, js, room * m, lambda j: FAR), end)
            s = {k: stats(v) for k, v in p.items()}
            ok = passes(s, b)
            lines.append(f"| %{room * m:.3f} ({m:g} kat) | {cell(p['3y'])} | {cell(p['1y'])} | {'✓' if ok else '–'} |")
            if ok and (best is None or s["3y"][2] + s["1y"][2] > best[0]):
                best = (s["3y"][2] + s["1y"][2], m, p)
        lines += ["", (f"**Ölçütü geçen en iyi: {best[1]:g} kat (%{room * best[1]:.3f}).** Son 3 yıl {cell(bp['3y'])} → {cell(best[2]['3y'])}; "
                       f"son 1 yıl {cell(bp['1y'])} → {cell(best[2]['1y'])}.") if best else "Ölçütü geçen stop payı yok.", ""]
        print(name, "en iyi:", best[1] if best else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
