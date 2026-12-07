r"""Step 14 (Aykut, 30 Nov 2026): the slot frees once the open trade can no longer lose.

Today a setup has one open trade at a time: while the last 20 % runs to 8 R the slot stays busy for days and the setup's next signals are
not opened (win_gap.py: last year 8 such signals, 5 of them winners). Change: a trade whose stop is at the entry or in profit (after the
first take-profit) no longer blocks its slot; the next signal of the same setup opens beside it (the running one keeps its own steps).
Measured with the account rehearsal (signals/live/replay.play, copied here with that one change; the live code is not touched): the
algorithm as accepted now (v1, H, HL), 1000 USD. Criterion (Aykut): BOTH the total R AND the win rate rise over the last three years AND
over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step14_slot     -> signals/reports/adim14-yuva.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.measure import LONG
from signals.divergence.step13_long import hl_signals
from signals.divergence.step9_confirm import extra
from signals.live import plan as planning
from signals.live import v1
from signals.live.manage import FEE_SIDE, Position
from signals.live.replay import IQ, START, close, curve, play, stats
from signals.live.scan import BASE

V1_ROOM = v1.ROOM_PERCENT * 1.25
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim14-yuva.md"


def safe(pos: Position) -> bool:
    """The stop is at the entry or in profit: the trade can no longer lose (fees aside)."""
    return pos.side * (pos.stop_now - pos.entry) >= 0


def play_free(todo: list, series: dict[str, tuple], iq: int = IQ, start: float = START) -> list[dict]:
    """replay.play with one change: an open trade blocks its slot only while it can still lose."""
    todo = sorted(todo, key=lambda p: p.time)
    times = np.unique(np.concatenate([s[0] for s in series.values()]))
    balance, live, done, k, i = start, [], [], 0, 0
    while i < len(times):
        if not live:
            if k >= len(todo):
                break
            i = max(i, int(np.searchsorted(times, todo[k].time - BASE)))
            if i >= len(times):
                break
        for rec, pos in list(live):
            t, o, h, lo, c = series[rec["asset"]]
            b = int(np.searchsorted(t, times[i]))
            if b >= len(t) or t[b] != times[i]:
                continue
            for x in pos.candle(o[b], h[b], lo[b], c[b]):
                pnl = rec["notionalUsd"] * x.percent / 100
                balance += pnl
                rec["fills"].append({"time": int(times[i] + BASE), "zone": x.kind, "price": round(float(x.price), 2), "units": x.units, "left": x.units_left, "pnlUsd": round(float(pnl), 2)})
            if pos.closed:
                close(rec, pos, balance)
                live.remove((rec, pos))
                done.append(rec)
        now = times[i] + BASE
        while k < len(todo) and todo[k].time <= now:
            p = todo[k]
            k += 1
            rule = (p.evidence or {}).get("rule")
            if p.time < now or any(r["asset"] == p.asset and r["direction"] == p.direction and r.get("rule") == rule and not safe(q) for r, q in live):
                continue
            s = planning.size(iq, p.stop_percent, p.kind)
            notional = balance * s.notional_percent / 100
            rec = {"asset": p.asset, "direction": p.direction, "kind": p.kind, "time": int(p.time), "entry": p.entry, "stop": p.stop, "stopPercent": p.stop_percent, "leverage": s.leverage,
                   "marginUsd": round(float(balance * s.margin_percent / 100), 2), "notionalUsd": float(notional), "balanceBefore": round(float(balance), 2), "score": p.score, "frame": p.trigger_frame,
                   "categories": p.categories, "confirmations": p.confirmations, "steps": p.steps, "redrawn": p.fib["redrawn"], "fills": [], "rule": rule}
            balance -= notional * FEE_SIDE / 100
            live.append((rec, Position(1 if p.direction == "LONG" else -1, p.entry, p.stop, p.steps)))
        i += 1
    for rec, pos in live:
        close(rec, pos, balance, float(series[rec["asset"]][4][-1]))
        done.append(rec)
    return sorted(done, key=lambda r: r["time"])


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
    plans = ([p for p in (v1.plan(D, j, room=V1_ROOM) for j in js_v1) if p]
             + [p for p in (v1.plan(H, j, room=v1.H_ROOM, frame="1h", setup="H") for j in js_h) if p]
             + [p for p in (v1.plan(H, j, room=1.547, frame="1h", setup="L4", side=LONG) for j in js_hl) if p])          # slot "L4" = HL
    lines = ["# Adım 14: risksiz işlem yuvayı tutmasın", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "| dönem | yuva | işlem | kazanan | ort. kazanan | ort. kaybeden | toplam R | kasa | en büyük düşüş | aynı anda en çok açık |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for span, label in ((365, "son 1 yıl"), (3 * 365, "son 3 yıl")):
        first = int(D.index.searchsorted(D.index[-1] - pd.Timedelta(days=span)))
        t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()[first:].astype(float)
        series = {v1.ASSET: (t, *(D[c].to_numpy()[first:] for c in ("open", "high", "low", "close")))}
        todo = [p for p in plans if p.time >= t[0] + 900]
        for name, fn in (("bugün: işlem bitene kadar dolu", play), ("risksizken boşalır", play_free)):
            tr = fn(todo, series)
            a, acc = stats(tr), curve(tr)
            total = sum(x["resultR"] for x in tr if x["status"] == "CLOSED")
            spans = [(x["time"], x["fills"][-1]["time"] if x["fills"] else x["time"]) for x in tr if x["status"] == "CLOSED"]
            ev = sorted([(s, 1) for s, _ in spans] + [(e, -1) for _, e in spans], key=lambda z: (z[0], z[1]))
            cur = peak = 0
            for _, d in ev:
                cur += d
                peak = max(peak, cur)
            res[(label, name)] = (a.get("winRate") or 0, total)
            lines.append(f"| {label} | {name} | {a.get('n', 0)} | %{100 * (a.get('winRate') or 0):.1f} | {a.get('averageWinR')}R | {a.get('averageLossR')}R | "
                         f"{total:+.1f} | {acc['end']:,.0f} $ ({acc['percent']:+.1f} %) | %{acc['maxDrawdownPercent']} | {peak} |")
            print(label, name, a.get("n"), a.get("winRate"), round(total, 1), acc["end"], flush=True)
    ok = all(res[(lb, "risksizken boşalır")][0] > res[(lb, "bugün: işlem bitene kadar dolu")][0]
             and res[(lb, "risksizken boşalır")][1] > res[(lb, "bugün: işlem bitene kadar dolu")][1] for lb in ("son 1 yıl", "son 3 yıl"))
    lines += ["", f"Ölçüt (son 3 yıl VE son 1 yıl, hem R hem kazanma): **{'geçti' if ok else 'geçmedi'}**.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
