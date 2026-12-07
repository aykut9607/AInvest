r"""What the 9.2 % "en büyük düşüş" of step 14 is (Aykut, 30 Nov 2026).

The rehearsal sizes every trade so that the stop costs RISK_PER_TRADE % of the account (signals/live/plan.size). The largest drop is
peak-to-trough of the account over the closed trades, so it is a run of losses, not one trade. This lists: the largest single loss as % of
the account before it, the peak-to-trough episode (dates, trades, wins/losses inside it), the longest losing streak, and what the same
trades would give at 1 % … 5 % risk per trade (the IQ range Aykut plans), by scaling each trade's result.

  .\venv\Scripts\python.exe -m signals.divergence.drawdown_explain     -> signals/reports/dusus-aciklama.md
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
from signals.live import plan as planning
from signals.live import v1

REPORT = Path(__file__).resolve().parents[1] / "reports" / "dusus-aciklama.md"


def ts(x: int) -> str:
    return f"{pd.Timestamp(x, unit='s', tz='UTC'):%d.%m.%Y}"


def account(closed: list[dict], risk: float) -> tuple[float, float, int, int]:
    """End balance and largest peak-to-trough % if every trade risked `risk` % (its result in R times risk %), in exit order."""
    value = peak = 1000.0
    worst, at_peak, at_low, start = 0.0, 0, 0, 0
    for n, x in enumerate(closed):
        value *= 1 + risk * x["resultR"] / 100
        if value > peak:
            peak, start = value, n + 1
        dd = 100 * (1 - value / peak)
        if dd > worst:
            worst, at_peak, at_low = dd, start, n
    return value, worst, at_peak, at_low


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    D, H = F[v1.FRAME], F[v1.H_FRAME]
    js = v1.signals(D, F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js)
    plans = ([p for p in (v1.plan(D, j, room=V1_ROOM) for j in js if j not in hit) if p]
             + [p for p in (v1.plan(H, j, room=v1.H_ROOM, frame="1h", setup="H") for j in extra(F, H, v1.h_signals(F, funding, 0), "30m", ("cvd",), "15m")) if p]
             + [p for p in (v1.plan(H, j, room=1.547, frame="1h", setup="L4", side=LONG) for j in hl_signals(F, funding, lambda f: f <= 0)) if p])
    lines = ["# En büyük düşüş ne demek (Adım 14, v1 + H + HL, yuva risksizken boşalır)", "",
             f"Provada her işlemin büyüklüğü, stop olursa kasanın **%{planning.RISK_PER_TRADE:g}**'i kaybedilecek şekilde (komisyonla ~%1,06). "
             "En büyük düşüş tek işlem değil: kasanın zirvesinden sonraki en derin noktaya kadar art arda gelen kayıpların toplamı.", ""]
    for span, label in ((365, "son 1 yıl"), (3 * 365, "son 3 yıl")):
        first = int(D.index.searchsorted(D.index[-1] - pd.Timedelta(days=span)))
        t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:].astype(float)
        tr = play_free([p for p in plans if p.time >= t[0] + 900], {v1.ASSET: (t, *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))})
        closed = sorted((x for x in tr if x["status"] == "CLOSED"), key=lambda x: x["fills"][-1]["time"])
        single = max(closed, key=lambda x: -x["pnlUsd"] / x["balanceBefore"])
        streak = best = 0
        for x in closed:
            streak = streak + 1 if x["resultR"] <= 0 else 0
            best = max(best, streak)
        end, worst, a, b = account(closed, planning.RISK_PER_TRADE)
        ep = closed[a:b + 1]
        lines += [f"## {label}", "",
                  f"- Tek işlemde en büyük kayıp: kasanın **%{-100 * single['pnlUsd'] / single['balanceBefore']:.2f}**'i "
                  f"({ts(single['time'])}, {single['rule']}, {single['resultR']:+.2f}R).",
                  f"- En büyük düşüş: **%{worst:.1f}**, {ts(ep[0]['fills'][-1]['time'])} – {ts(ep[-1]['fills'][-1]['time'])} arası "
                  f"{len(ep)} işlem: {sum(x['resultR'] > 0 for x in ep)} kazanan, {sum(x['resultR'] <= 0 for x in ep)} kaybeden, toplam {sum(x['resultR'] for x in ep):+.1f}R.",
                  f"- En uzun kayıp serisi: {best} işlem art arda.", "",
                  "| işlem başı risk (stopta kasanın %'si) | kasa (1.000 $'dan) | en büyük düşüş |", "|---|---|---|"]
        for risk in (1, 2, 3, 4, 5):
            e, w, _, _ = account(closed, risk)
            lines.append(f"| %{risk} | {e:,.0f} $ | %{w:.1f} |")
        lines.append("")
        print(label, worst, best, flush=True)
    lines += ["Not: risk ölçeklemesi her işlemin R sonucunu risk yüzdesiyle çarpar (kaldıraç ve teminat sınırı hesaba katılmaz); sıra ve sonuçlar provadaki gibidir.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
