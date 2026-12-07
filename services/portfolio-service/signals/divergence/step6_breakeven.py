r"""Step 6 (Aykut, 30 Nov 2026): when the stop moves to the entry. Today: at the first take-profit (1.5 R in the far plan).

Variants: the stop goes to the entry once the price has gone X R in favour (X = 1, 1.25, 2, 2.5, 3), from the next candle on; the other
moves are unchanged (after the 2nd, 3rd... take-profit the stop goes to the previous take-profit). Base: v1 with the volume-profile veto
and stop room 0.911 % (steps 1, 4), H unchanged; far plan, entry at the close, one trade at a time, the real exit. Criterion (Aykut): BOTH
the total R AND the win rate rise over the last three years AND over the last year. Also shown: each of the three years.

  .\venv\Scripts\python.exe -m signals.divergence.step6_breakeven     -> signals/reports/adim6-basabas.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.manage import INF, simulate_exit
from signals.divergence.plan_per_setup import FEE, MAX_STOP, W
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
LEVELS = (1.0, 1.25, 2.0, 2.5, 3.0)
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim6-basabas.md"


def simulate_be(fav, adv, cl, plan, be: float | None) -> tuple[float, int]:
    """simulate_exit, but the move to the entry happens at `be` R (None = at the first take-profit, as today)."""
    realized, rem, stop, step = 0.0, 1.0, 1.0, 0
    for k in range(len(fav)):
        if adv[k] >= stop:
            return realized + rem * -stop, k
        new_stop = stop
        if be is not None and fav[k] >= be:
            new_stop = min(new_stop, 0.0)
        while step < len(plan) and plan[step][0] != INF and fav[k] >= plan[step][0]:
            realized += plan[step][1] * plan[step][0]
            rem -= plan[step][1]
            if step == 0:
                if be is None:
                    new_stop = min(new_stop, 0.0)
            else:
                new_stop = min(new_stop, -plan[step - 1][0])
            step += 1
            if rem <= 1e-9:
                return realized, k
        stop = new_stop
    return realized + rem * cl[-1], len(fav) - 1


def trades(D: pd.DataFrame, js: list[int], room: float, be: float | None) -> pd.DataFrame:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        risk = h[j] * (1 + room / 100) - px
        if risk <= 0 or 100 * risk / px > MAX_STOP:
            continue
        k = slice(j + 1, j + 1 + W)
        r, e = simulate_be((px - l[k]) / risk, (h[k] - px) / risk, (px - c[k]) / risk, FAR, be)
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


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
    lines = ["# Adım 6: stop ne zaman girişe çekilsin (başabaş)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R. Başabaşta kapanan işlem kazanan sayılmaz (R ≤ 0, komisyon yüzünden).", ""]
    for name, (D, js, room) in setups.items():
        bp = periods(trades(D, js, room, None), end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "",
                  "| stop girişe | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|",
                  f"| bugün: ilk kârda (1,5R) | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |"]
        best = None
        for be in LEVELS:
            p = periods(trades(D, js, room, be), end)
            s = {k: stats(v) for k, v in p.items()}
            ok, ev = passes(s, b), every_year(s, b)
            lines.append(f"| {be:g}R | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | {'✓' if ok else '–'} | {'✓' if ev else '–'} |")
            if ok and (best is None or s["3y"][2] + s["1y"][2] > best[0]):
                best = (s["3y"][2] + s["1y"][2], be, p)
        lines += ["", (f"**Ölçütü geçen en iyi: {best[1]:g}R.** Son 3 yıl {cell(bp['3y'])} → {cell(best[2]['3y'])}; "
                       f"son 1 yıl {cell(bp['1y'])} → {cell(best[2]['1y'])}.") if best else "Ölçütü geçen seçenek yok.", ""]
        print(name, "en iyi:", best[1] if best else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


def check() -> None:
    """simulate_be(None) and simulate_be(first TP) must equal simulate_exit."""
    import numpy as np
    rng = np.random.default_rng(1)
    for _ in range(2000):
        n = 60
        cl = np.cumsum(rng.normal(0.05, 0.6, n))
        fav = cl + rng.uniform(0, 0.8, n)
        adv = -cl + rng.uniform(0, 0.8, n)
        a = simulate_exit(fav, adv, cl, FAR)
        assert simulate_be(fav, adv, cl, FAR, None) == a
        assert simulate_be(fav, adv, cl, FAR, FAR[0][0]) == a
    print("check ok")


if __name__ == "__main__":
    check() if sys.argv[1:] == ["check"] else main()
