r"""Step 15 (Aykut, 30 Nov 2026): the first take-profit closer, now that the slot frees at it (step 14).

Step 8 moved the first take-profit to 1 R / 1.25 R: the win rate rose but the total R fell, the slot then being busy until the trade's end.
Since step 14 a trade frees its slot once its stop is at the entry, i.e. at the first take-profit; a closer first take-profit frees it
sooner, so the next signals open. Variants: first take-profit 1 R or 1.25 R (30 %), the rest of the far plan unchanged (3 / 5 / 8 R).
Measured with the account rehearsal (step14_slot.play_free), the algorithm as accepted now (v1, H, HL), 1000 USD. Criterion (Aykut): BOTH
the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step15_tp1_slot     -> signals/reports/adim15-ilk-hedef-yuva.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.measure import LONG
from signals.divergence.step13_long import hl_signals
from signals.divergence.step14_slot import V1_ROOM, play_free
from signals.divergence.step9_confirm import extra
from signals.live import v1
from signals.live.replay import curve, stats

REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim15-ilk-hedef-yuva.md"
LADDERS = {"bugün: ilk hedef 1,5R": v1.FAR,
           "ilk hedef 1,25R": ((1.25, 30.0),) + v1.FAR[1:],
           "ilk hedef 1R": ((1.0, 30.0),) + v1.FAR[1:]}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    D, H = F[v1.FRAME], F[v1.H_FRAME]
    js = v1.signals(D, F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js)
    js_v1 = [j for j in js if j not in hit]
    js_h = extra(F, H, v1.h_signals(F, funding, 0), "30m", ("cvd",), "15m")
    js_hl = hl_signals(F, funding, lambda f: f <= 0)

    def plans(ladder):
        return ([p for p in (v1.plan(D, j, room=V1_ROOM, ladder=ladder) for j in js_v1) if p]
                + [p for p in (v1.plan(H, j, room=v1.H_ROOM, frame="1h", setup="H", ladder=ladder) for j in js_h) if p]
                + [p for p in (v1.plan(H, j, room=1.547, frame="1h", setup="L4", side=LONG, ladder=ladder) for j in js_hl) if p])

    lines = ["# Adım 15: ilk hedef daha yakın, yuva risksizken boşalırken", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "| dönem | plan | işlem | kazanan | ort. kazanan | ort. kaybeden | toplam R | kasa | en büyük düşüş |", "|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for span, label in ((365, "son 1 yıl"), (3 * 365, "son 3 yıl")):
        first = int(D.index.searchsorted(D.index[-1] - pd.Timedelta(days=span)))
        t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:].astype(float)
        series = {v1.ASSET: (t, *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))}
        for name, ladder in LADDERS.items():
            tr = play_free([p for p in plans(ladder) if p.time >= t[0] + 900], series)
            a, acc = stats(tr), curve(tr)
            total = sum(x["resultR"] for x in tr if x["status"] == "CLOSED")
            res[(label, name)] = (a.get("winRate") or 0, total)
            lines.append(f"| {label} | {name} | {a.get('n', 0)} | %{100 * (a.get('winRate') or 0):.1f} | {a.get('averageWinR')}R | {a.get('averageLossR')}R | "
                         f"{total:+.1f} | {acc['end']:,.0f} $ ({acc['percent']:+.1f} %) | %{acc['maxDrawdownPercent']} |")
            print(label, name, a.get("n"), a.get("winRate"), round(total, 1), acc["end"], flush=True)
    base = "bugün: ilk hedef 1,5R"
    lines.append("")
    for name in list(LADDERS)[1:]:
        ok = all(res[(lb, name)][0] > res[(lb, base)][0] and res[(lb, name)][1] > res[(lb, base)][1] for lb in ("son 1 yıl", "son 3 yıl"))
        lines.append(f"- {name}: ölçüt (son 3 yıl VE son 1 yıl, hem R hem kazanma) **{'geçti' if ok else 'geçmedi'}**.")
    lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
