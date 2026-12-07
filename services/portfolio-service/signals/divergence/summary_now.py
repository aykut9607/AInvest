r"""Where the algorithm stands (Aykut, 30 Nov 2026): the account of 1000 USD with the same rehearsal as reports/v1-h-prova.md (signals/live/
replay.play: 15m follow-up, one compounding account, each setup its own slot), for the start (step 0), after step 1, the algorithm as
accepted now (steps 1, 4, 9), and two measured variants: the highest win rate (v1 with 5m RSI and CVD, step 9) and the most R (+ the long
HL with funding <= 0, step 13). Research only: signals/live/v1.py is not changed; its plan() and the replay are called from here.

  .\venv\Scripts\python.exe -m signals.divergence.summary_now     -> signals/reports/ozet-simdi.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.measure import LONG
from signals.divergence.step9_confirm import extra
from signals.divergence.step13_long import hl_signals
from signals.live import v1
from signals.live.replay import curve, play, stats

REPORT = Path(__file__).resolve().parents[1] / "reports" / "ozet-simdi.md"
V1_ROOM = v1.ROOM_PERCENT * 1.25


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    D, H = F[v1.FRAME], F[v1.H_FRAME]
    js_v1_raw = v1.signals(D, F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1_raw)
    js_v1 = [j for j in js_v1_raw if j not in hit]
    js_h_raw = v1.h_signals(F, funding, 0)
    js_h = extra(F, H, js_h_raw, "30m", ("cvd",), "15m")
    js_v1_strict = extra(F, D, js_v1, "5m", ("rsi", "cvd"), None)
    js_hl = hl_signals(F, funding, lambda f: f <= 0)

    def v1p(js, room):
        return [p for p in (v1.plan(D, j, room=room) for j in js) if p]

    def hp(js):
        return [p for p in (v1.plan(H, j, room=v1.H_ROOM, frame="1h", setup="H") for j in js) if p]

    hl = [p for p in (v1.plan(H, j, room=1.547, frame="1h", setup="L4", side=LONG) for j in js_hl) if p]          # slot "L4" = HL here
    variants = {
        "Başlangıç (Adım 0): v1 + H": v1p(js_v1_raw, v1.ROOM_PERCENT) + hp(js_h_raw),
        "Adım 1 sonrası (önceki prova)": v1p(js_v1, v1.ROOM_PERCENT) + hp(js_h_raw),
        "**Şimdiki algoritma** (Adım 1 + 4 + 9)": v1p(js_v1, V1_ROOM) + hp(js_h),
        "En yüksek kazanma: v1 sıkı onaylı (5m RSI + CVD) + H": v1p(js_v1_strict, V1_ROOM) + hp(js_h),
        "**Şimdiki algoritma + HL** (kabul, 30 Kas)": v1p(js_v1, V1_ROOM) + hp(js_h) + hl,
    }
    lines = ["# Algoritma nerede: 1.000 $ kasa provası", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[0].split("\n")), "",
             "| dönem | algoritma | işlem | kazanan | ort. kazanan | ort. kaybeden | toplam R | kasa | en büyük düşüş |", "|---|---|---|---|---|---|---|---|---|"]
    for span, label in ((365, "son 1 yıl"), (3 * 365, "son 3 yıl")):
        first_t = D.index[-1] - pd.Timedelta(days=span)
        first = int(D.index.searchsorted(first_t))
        t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:].astype(float)
        series = {v1.ASSET: (t, *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))}
        for name, todo in variants.items():
            todo = [p for p in todo if p.time >= t[0] + 900]
            tr = play(todo, series)
            a, acc = stats(tr), curve(tr)
            total = sum(x["resultR"] for x in tr if x["status"] == "CLOSED")
            lines.append(f"| {label} | {name} | {a.get('n', 0)} | %{100 * (a.get('winRate') or 0):.1f} | {a.get('averageWinR')}R | {a.get('averageLossR')}R | {total:+.1f} | "
                         f"{acc['end']:,.0f} $ ({acc['percent']:+.1f} %) | %{acc['maxDrawdownPercent']} |")
            print(label, name, a.get("n"), round(total, 1), acc["end"], flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
