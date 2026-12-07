r"""Step 25 (5 Dec 2026 night, after the Elliott gaps were completed, `sources/scenario_test2.py`): two Elliott groups of the algorithm's
trades won more often in the discovery years AND the last year. Does giving them more risk help, at the SAME largest drawdown?

  against4h   at the decision, the 4h main path (the most recently born alive real scenario, `rules/scenario_track.py`) expects the
              opposite direction to the trade (the trade fades the 4h move into its zone)
  w2B         1h "2 / B, last leg a three" (sources/elliott_trade_check.tag, lower degree 15m ATR x 1.5): the candidate declared earlier

Weight 1.5 for a trade in the group (fixed beforehand: the largest weight of step 24; not searched). The tag is computed from the
live plan itself (its decision time and side), as the engine would. Fair comparison as in step 24: the live code's replay, every
variant scaled (plan.ALGO_RISK) to today's largest drawdown; a weighting passes only with more money at that drawdown in the last 3
years AND the last year. Luck control: the same number of plans picked at random and weighted the same (last 3 years).

  .\venv\Scripts\python.exe -m signals.sources.step25_elliott_weight     -> signals/reports/adim25-elliott-agirlik.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.live import algo, v1
from signals.live.plan import Plan
from signals.live.replay import curve, play
from signals.patterns.inner import Inner
from signals.sources.audit_algo import _inputs
from signals.sources.elliott_trade_check import tag
from signals.sources.ev_elliott import candles
from signals.sources.scenario_test2 import SAVE, main_dir

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim25-elliott-agirlik.md"
W = 1.5
STEP = {"H": pd.Timedelta("1h"), "HL": pd.Timedelta("1h")}       # the others decide on 15m candles
DRAWS = 8
BASE_RISK = algo.planning.ALGO_RISK


def weighted(plans: list[Plan], mask: np.ndarray) -> list[Plan]:
    out = []
    for p, m in zip(plans, mask):
        if not m:
            out.append(p)
            continue
        ev = p.evidence | {"size": p.evidence.get("size", 1.0) * W}
        out.append(Plan(**(p.as_dict() | {"evidence": ev})))
    return out


def run(plans, D, days: int, risk: float) -> dict:
    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy().astype(float)
    begin = D.index[-1] - pd.Timedelta(days=days)
    m = t >= begin.timestamp() - 900
    series = {v1.ASSET: (t[m], *(D[c].to_numpy()[m] for c in ("open", "high", "low", "close")))}
    algo.planning.ALGO_RISK = risk
    try:
        return curve(play([p for p in plans if p.time >= begin.timestamp()], series))
    finally:
        algo.planning.ALGO_RISK = BASE_RISK


def at_drawdown(plans, D, days: int, target: float, steps: int = 9) -> tuple[float, dict]:
    lo, hi = 0.4, 3.0
    best = None
    for _ in range(steps):
        mid = (lo + hi) / 2
        c = run(plans, D, days, mid)
        best = (mid, c)
        if c["maxDrawdownPercent"] > target:
            hi = mid
        else:
            lo = mid
    return best


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = pd.read_pickle(SAVE)
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    # the research convention: the signal candle's open (the decision is at its close)
    t = [pd.Timestamp(p.time, unit="s", tz="UTC") - STEP.get(p.evidence.get("rule"), pd.Timedelta("15min")) for p in plans]
    X = pd.DataFrame({"time": t, "long": [p.direction == "LONG" for p in plans]})
    against = np.array([(d := main_dir(S, "4h", x.time)) != 0 and (d == 1) != x.long for x in X.itertuples()])
    el = tag(frame(bars5, "1h"), X, Inner(frame(bars5, "15m"), candles, 1.5))
    w2b = el.map(lambda s: "w2B" in s).to_numpy()
    groups = {"4h ana yoluna ters": against, "1h 2 / B son bacak üçlü": w2b, "ikisinden biri": against | w2b}
    print({k: int(v.sum()) for k, v in groups.items()}, len(plans), flush=True)

    periods = (("son 3 yıl", 3 * 365), ("son 1 yıl", 365))
    target = {d: run(plans, D, d, BASE_RISK)["maxDrawdownPercent"] for _, d in periods}
    base = {d: at_drawdown(plans, D, d, target[d]) for _, d in periods}
    lines = ["# Adım 25: Elliott gruplarına daha fazla risk (aynı en büyük düşüşte)", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "", " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             f"Plan sayısı (bütün veri): {len(plans)}; grupta: " + ", ".join(f"{k} {int(v.sum())}" for k, v in groups.items()) + ".", "",
             "| çeşit | son 3 yıl: risk · kasa | son 1 yıl: risk · kasa | ölçüt | şans: rastgele aynı sayıda plan × 1,5 (3 yıl) en az bu kadar |",
             "|---|---|---|---|---|",
             "| bugün | " + " | ".join(f"%{base[d][0]:.2f} · **{base[d][1]['end']:,.0f} $** (düşüş %{base[d][1]['maxDrawdownPercent']})"
                                      for _, d in periods) + " | — | — |"]
    print(lines[-1], flush=True)
    rng = np.random.default_rng(25)
    begin3 = (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp()
    in3 = np.array([p.time >= begin3 for p in plans])
    for name, mask in groups.items():
        cells, ok, ends = [], True, {}
        for _, d in periods:
            r, c = at_drawdown(weighted(plans, mask), D, d, target[d])
            cells.append(f"%{r:.2f} · **{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']})")
            ends[d] = c["end"]
            ok &= c["end"] > base[d][1]["end"]
        k = int((mask & in3).sum())
        hits = 0
        for _ in range(DRAWS):
            rnd = np.zeros(len(plans), dtype=bool)
            rnd[rng.choice(np.flatnonzero(in3), k, replace=False)] = True
            hits += at_drawdown(weighted(plans, rnd), D, 3 * 365, target[3 * 365], steps=7)[1]["end"] >= ends[3 * 365]
        lines.append(f"| {name} | {cells[0]} | {cells[1]} | {'geçti' if ok else 'geçmedi'} | {hits} / {DRAWS} |")
        print(lines[-1], flush=True)
    lines += ["", f"Hedef düşüş: son 3 yıl %{target[3 * 365]}, son yıl %{target[365]} (bugünkü ayar, ALGO_RISK %{BASE_RISK})."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
