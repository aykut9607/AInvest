r"""Step 24 (Aykut, 5 Dec 2026 night: "kaybettiren kural var mı; kazandıranlardan başarı oranı yüksek olanın riskini biraz artırabilir miyiz").

A. Is a setup losing? Research trades (combine4.algorithm_trades), each of the last 3 years separately and by direction. Losing = negative
   R over the 3 years, or negative in at least 2 of the 3 years.
B. Risk by setup. Weights fixed from the DISCOVERY years only (the first 2 of the 3), so the last year is a clean test:
     W1  v1 x 1.5 (the setup with the highest win rate and the largest edge over a coin flip in the audit), the rest x 1
     W2  weight = the setup's mean R per trade in the discovery years / the mean of all trades, clipped to [0.5, 1.5]
   Fair comparison: the live code's replay (algo.build + replay.play), every variant scaled (plan.ALGO_RISK) to the SAME largest drawdown
   as today's 1.85 % uniform risk; a weighting is worth it only if it ends with more money at that drawdown, in the last 3 years AND the last
   year. (A weighting that only raises the risk is the same as raising the risk of everything.)

  .\venv\Scripts\python.exe -m signals.sources.step24_weights     -> signals/reports/adim24-agirlik.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.live import algo, v1
from signals.live.plan import Plan
from signals.live.replay import curve, play
from signals.sources.audit_algo import _inputs
from signals.sources.combine4 import algorithm_trades

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim24-agirlik.md"
SETUPS = ("v1", "H", "HL", "M1 Pazartesi", "M2 golden")


def win(T: pd.DataFrame) -> str:
    d = T[T.r.abs() > 0.1]
    return f"%{100 * (d.r > 0).mean():.0f}" if len(d) else "—"


def cell(T: pd.DataFrame) -> str:
    return f"{len(T)} · {win(T)} · {(T.r * T['size']).sum():+.1f}R" if len(T) else "0"


def weighted(plans: list[Plan], w: dict[str, float]) -> list[Plan]:
    out = []
    for p in plans:
        k = w.get(p.evidence.get("rule"), 1.0)
        if k == 1.0:
            out.append(p)
            continue
        ev = p.evidence | {"size": p.evidence.get("size", 1.0) * k}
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
        algo.planning.ALGO_RISK = 1.85


def at_drawdown(plans, D, days: int, target: float) -> tuple[float, dict]:
    """The risk (and its account) whose largest drawdown is `target` %, by bisection on plan.ALGO_RISK."""
    lo, hi = 0.5, 4.0
    best = None
    for _ in range(9):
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
    X, _ = algorithm_trades()
    end = X.time.max()
    s3 = end - pd.Timedelta(days=3 * 365)
    X = X[X.time >= s3]
    years = [(s3 + pd.Timedelta(days=365 * k), s3 + pd.Timedelta(days=365 * (k + 1))) for k in range(3)]
    lines = ["# Adım 24: kaybettiren kurulum var mı; kurulum başına risk", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "## A. Yıl yıl (araştırma: işlem · kazanma (sonuçlanan) · R)", "",
             "| kurulum | yön | 1. yıl | 2. yıl | 3. yıl (son) | 3 yıl | kaybettiren mi |", "|---|---|---|---|---|---|---|"]
    for s in SETUPS:
        for side, m in (("hepsi", None), ("long", True), ("short", False)):
            T = X[X.src == s] if m is None else X[(X.src == s) & (X.long == m)]
            if not len(T) or (m is not None and len(T) == len(X[X.src == s])):
                continue
            ys = [T[(T.time >= a) & (T.time < b)] for a, b in years]
            R = [(y.r * y["size"]).sum() for y in ys]
            lose = (T.r * T["size"]).sum() < 0 or sum(r < 0 for r in R) >= 2
            lines.append(f"| {s} | {side} | " + " | ".join(cell(y) for y in ys) + f" | {cell(T)} | {'**evet**' if lose else 'hayır'} |")
    print("\n".join(lines[-14:]), flush=True)

    # B. weights from the discovery years
    disc = X[X.time < years[1][1]]
    mean_all = float((disc.r * disc["size"]).mean())
    w2 = {s: float(np.clip((disc[disc.src == s].r * disc[disc.src == s]["size"]).mean() / mean_all, 0.5, 1.5)) for s in SETUPS}
    variants = {"eşit (bugün)": {}, "W1: v1 × 1,5": {"v1": 1.5}, "W2: keşif beklentisine göre": w2}
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    lines += ["", "## B. Kurulum başına risk, aynı en büyük düşüşte", "",
              "W2 ağırlıkları (ilk 2 yılın işlem başı R'si / hepsinin ortalaması, 0,5–1,5): " +
              ", ".join(f"{s} × {w:.2f}" for s, w in w2.items()) + ".", "",
              "| çeşit | son 3 yıl: eşit %1,85'in düşüşünde risk · kasa | son 1 yıl: aynı | ölçüt |", "|---|---|---|---|"]
    target = {d: run(plans, D, d, 1.85)["maxDrawdownPercent"] for d in (3 * 365, 365)}
    base = {}
    for name, w in variants.items():
        P = weighted(plans, w)
        cells, ok = [], True
        for d in (3 * 365, 365):
            r, c = at_drawdown(P, D, d, target[d])
            cells.append(f"%{r:.2f} · **{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']})")
            if not w:
                base[d] = c["end"]
            else:
                ok &= c["end"] > base[d]
        lines.append(f"| {name} | {cells[0]} | {cells[1]} | {'—' if not w else ('geçti' if ok else 'geçmedi')} |")
        print(lines[-1], flush=True)
    lines += ["", f"Hedef düşüş: son 3 yıl %{target[3 * 365]}, son yıl %{target[365]} (bugünkü eşit %1,85). Risk her çeşitte o düşüşe "
                  "ulaşacak kadar ölçeklendi (ikiye bölme, 9 adım); W'li kurulumun riski = gösterilen risk × ağırlığı (en çok %3)."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
