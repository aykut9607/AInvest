r"""Why the account rehearsal shows a lower win rate than the research simulation (Aykut, 30 Nov 2026).

The same trades of the algorithm as accepted now (v1, H, HL), last DAYS: the research simulation (step2 / step13: the setup's own frame,
fee 0.11 % of the price, the trade ends after W candles) and the rehearsal (replay.play: 15m follow-up, live Position, no time limit).
Matched by the signal's close time; listed: trades that win in one and lose in the other, and research trades the rehearsal did not open
(with what its slot was doing then).

  .\venv\Scripts\python.exe -m signals.divergence.win_gap [days]     -> signals/reports/kazanma-farki.md
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence import step11_third as s11
from signals.divergence.measure import LONG
from signals.divergence.step13_long import hl_signals, long_trades
from signals.divergence.step9_confirm import extra
from signals.live import v1
from signals.live.replay import play

REPORT = Path(__file__).resolve().parents[1] / "reports" / "kazanma-farki.md"
SLOT = {"L4": "HL"}          # HL is played in the "L4" slot (v1.TEXTS has no HL)


def ts(x: int) -> str:
    return f"{pd.Timestamp(x, unit='s', tz='UTC'):%Y-%m-%d %H:%M}"


def main(days: int) -> None:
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
    first = int(D.index.searchsorted(D.index[-1] - pd.Timedelta(days=days)))
    start = D.index[first]
    research = []
    for name, t, step in (("v1", s11.trades(D, js_v1, s11.V1_ROOM), "15min"), ("H", s11.trades(H, js_h, v1.H_ROOM), "1h"),
                          ("HL", long_trades(H, js_hl, 1.547, 5.0), "1h")):
        t = t[t.time >= start]
        research += [{"setup": name, "close": int((tm + pd.Timedelta(step)).timestamp()), "r": float(r)} for tm, r in zip(t.time, t.r)]
    todo = ([p for p in (v1.plan(D, j, room=s11.V1_ROOM) for j in js_v1) if p]
            + [p for p in (v1.plan(H, j, room=v1.H_ROOM, frame="1h", setup="H") for j in js_h) if p]
            + [p for p in (v1.plan(H, j, room=1.547, frame="1h", setup="L4", side=LONG) for j in js_hl) if p])
    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:].astype(float)
    todo = [p for p in todo if p.time >= t[0] + 900]
    every = play(todo, {v1.ASSET: (t, *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))})
    rep = [x for x in every if x["status"] == "CLOSED"]
    R = {(x["setup"], x["close"]): x for x in research}
    P = {(SLOT.get(x["rule"], x["rule"]), int(x["time"])): x for x in every}
    closed = {k for k, x in P.items() if x["status"] == "CLOSED"}
    both = set(R) & closed
    flip_down = [k for k in both if R[k]["r"] > 0 >= P[k]["resultR"]]
    flip_up = [k for k in both if P[k]["resultR"] > 0 >= R[k]["r"]]
    lines = [f"# Kazanma oranı farkı: araştırma simülasyonu ve kasa provası (son {days} gün, şimdiki algoritma: v1 + H + HL)", "",
             f"Araştırma: {len(R)} işlem, %{100 * sum(x['r'] > 0 for x in research) / len(R):.1f} kazanan. "
             f"Prova (kapanmış): {len(rep)} işlem, %{100 * sum(x['resultR'] > 0 for x in rep) / len(rep):.1f} kazanan. Ortak: {len(both)}.", "",
             f"- Ortak işlemlerde araştırmada kazanıp provada kaybeden: {len(flip_down)} {dict(Counter(P[k]['exit'] for k in flip_down))}; tersi: {len(flip_up)}.",
             "", "## Araştırmada olup provada açılmayan (ya da hâlâ açık) işlemler", "",
             "| kurulum | sinyal kapanışı | araştırma R | provada | o sırada yuvadaki işlem |", "|---|---|---|---|---|"]
    for k in sorted(set(R) - closed, key=lambda k: k[1]):
        if k in P:
            what, slot = f"hâlâ açık ({P[k]['fills'][-1]['zone'] if P[k]['fills'] else 'dolum yok'})", ""
        else:
            busy = [x for x in every if SLOT.get(x["rule"], x["rule"]) == k[0] and x["time"] < k[1]
                    and (x["status"] == "OPEN" or x["fills"][-1]["time"] > k[1])]
            what = "açılmadı"
            slot = (f"{ts(busy[0]['time'])} işlemi ({busy[0]['status']}, {busy[0].get('exit')}, {busy[0].get('resultR')}R; "
                    f"araştırmada {'var, R ' + format(R[(k[0], busy[0]['time'])]['r'], '+.2f') if (k[0], busy[0]['time']) in R else 'yok'})") if busy else "yuva boş"
        lines.append(f"| {k[0]} | {ts(k[1])} | {R[k]['r']:+.2f} | {what} | {slot} |")
    lines += ["", "## Ortak işlemlerde sonucu ters olanlar", "", "| kurulum | sinyal kapanışı | araştırma R | prova R | prova çıkışı |", "|---|---|---|---|---|"]
    for k in sorted(flip_down + flip_up, key=lambda k: k[1]):
        lines.append(f"| {k[0]} | {ts(k[1])} | {R[k]['r']:+.2f} | {P[k]['resultR']:+.2f} | {P[k]['exit']} |")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3 * 365)
