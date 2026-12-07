r"""Step 27 (Aykut, 6 Dec 2026: "ikisini birlikte aynı düşüşte test et"). The 4h Elliott main path (step 26: the most recently born alive
real scenario whose inner structure, by 1h swings at ATR x 1.5, is not broken) splits the plans into "against" (trade against the expected
C / wave), "with" and "none". Variants, each scaled (plan.ALGO_RISK) to today's largest drawdown in the live code's replay:

  today          every plan, as now
  weight         "against" plans x 1.5 (step 26)
  skip           "with" plans not taken
  both           "with" plans not taken AND "against" plans x 1.5
Win rate: the live trades on decisive ones (|R| > 0.1, M2's two halves counted as one setup), and the research trades for reference.
Acceptance: more money at the same drawdown AND a higher win rate, in the last 3 years AND the last year. Luck control for "both": the
same number of plans dropped and weighted at random (8 draws, last 3 years).

  .\venv\Scripts\python.exe -m signals.sources.step27_elliott_both     -> signals/reports/adim27-elliott-ikisi.md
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
from signals.sources.scenario_test2 import stats
from signals.sources.step25_elliott_weight import BASE_RISK, STEP
from signals.sources.step26_elliott_against import scenarios
from signals.sources.step26_why import main_row

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim27-elliott-ikisi.md"
DRAWS = 8


def tags(S: pd.DataFrame, times, longs) -> np.ndarray:
    out = []
    for t, lg in zip(times, longs):
        r = main_row(S, t, True)
        out.append("yok" if r is None else ("ters" if (r.dir == 1) != lg else "aynı"))
    return np.array(out)


def variant(plans: list[Plan], drop: np.ndarray, weight: np.ndarray) -> list[Plan]:
    out = []
    for p, d, w in zip(plans, drop, weight):
        if d:
            continue
        out.append(Plan(**(p.as_dict() | {"evidence": p.evidence | {"size": p.evidence.get("size", 1.0) * 1.5}})) if w else p)
    return out


def replay(plans, D, days: int, risk: float) -> tuple[dict, float]:
    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy().astype(float)
    begin = D.index[-1] - pd.Timedelta(days=days)
    m = t >= begin.timestamp() - 900
    series = {v1.ASSET: (t[m], *(D[c].to_numpy()[m] for c in ("open", "high", "low", "close")))}
    algo.planning.ALGO_RISK = risk
    try:
        trades = play([p for p in plans if p.time >= begin.timestamp()], series)
    finally:
        algo.planning.ALGO_RISK = BASE_RISK
    L = pd.DataFrame([x for x in trades if x["status"] == "CLOSED"])
    L["key"] = np.where(L["rule"] == "M2 golden", L["slot"].str.split(" ").str[2], L.index.astype(str))
    g = L.groupby(["rule", "key"]).agg(pnl=("pnlUsd", "sum"), risk=("riskUsd", "sum"))
    R = g.pnl / g.risk
    d = R[R.abs() > 0.1]
    return curve(trades), 100 * float((d > 0).mean())


def at_drawdown(plans, D, days: int, target: float, steps: int = 9):
    lo, hi = 0.4, 3.5
    best = None
    for _ in range(steps):
        mid = (lo + hi) / 2
        c, w = replay(plans, D, days, mid)
        best = (mid, c, w)
        if c["maxDrawdownPercent"] > target:
            hi = mid
        else:
            lo = mid
    return best


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = scenarios()
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    rel = tags(S, [pd.Timestamp(p.time, unit="s", tz="UTC") - STEP.get(p.evidence.get("rule"), pd.Timedelta("15min")) for p in plans],
               [p.direction == "LONG" for p in plans])
    none = np.zeros(len(plans), dtype=bool)
    variants = {"bugün": (none, none), "ağırlık: ters × 1,5": (none, rel == "ters"), "atla: aynı yöndekiler yok": (rel == "aynı", none),
                "ikisi: aynı yöndekiler yok + ters × 1,5": (rel == "aynı", rel == "ters")}
    periods = (("son 3 yıl", 3 * 365), ("son 1 yıl", 365))
    target = {d: replay(plans, D, d, BASE_RISK)[0]["maxDrawdownPercent"] for _, d in periods}

    # research reference
    X, _ = algorithm_trades()
    xend = X.time.max()
    X = X[X.time >= xend - pd.Timedelta(days=3 * 365)].reset_index(drop=True)
    X["rel"] = tags(S, X.time, X.long)
    xs1 = xend - pd.Timedelta(days=365)

    lines = ["# Adım 27: Elliott ağırlık + atla, aynı en büyük düşüşte", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Plan: {len(plans)} (ters {int((rel == 'ters').sum())}, aynı {int((rel == 'aynı').sum())}, yok {int((rel == 'yok').sum())}).", "",
             "| çeşit | son 3 yıl: risk · kasa · kazanma (canlı) | son 1 yıl: risk · kasa · kazanma | ölçüt | araştırma: 3 yıl · son yıl |",
             "|---|---|---|---|---|"]
    base, results = {}, {}
    for name, (drop, w) in variants.items():
        P = variant(plans, drop, w)
        cells, ok = [], True
        for _, d in periods:
            r, c, wr = at_drawdown(P, D, d, target[d])
            results[(name, d)] = (c["end"], wr)
            cells.append(f"%{r:.2f} · **{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']}) · %{wr:.1f}")
            if name == "bugün":
                base[d] = (c["end"], wr)
            else:
                ok &= c["end"] > base[d][0] and wr > base[d][1]
        Y = X[~X.rel.isin(["aynı"])] if "aynı" in name else X
        res = f"{stats(Y)} · {stats(Y[Y.time >= xs1])}"
        lines.append(f"| {name} | {cells[0]} | {cells[1]} | {'—' if name == 'bugün' else ('geçti' if ok else 'geçmedi')} | {res} |")
        print(lines[-1], flush=True)

    rng = np.random.default_rng(27)
    begin3 = (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp()
    in3 = np.flatnonzero([p.time >= begin3 for p in plans])
    kd, kw = int((rel == "aynı")[in3].sum()), int((rel == "ters")[in3].sum())
    goal = results[("ikisi: aynı yöndekiler yok + ters × 1,5", 3 * 365)]
    hits = 0
    for _ in range(DRAWS):
        pick = rng.permutation(in3)
        drop = np.zeros(len(plans), dtype=bool)
        w = np.zeros(len(plans), dtype=bool)
        drop[pick[:kd]] = True
        w[pick[kd:kd + kw]] = True
        _, c, wr = at_drawdown(variant(plans, drop, w), D, 3 * 365, target[3 * 365], steps=7)
        hits += c["end"] >= goal[0] or wr >= goal[1]
    lines += ["", f"Şans kontrolü ('ikisi', son 3 yıl): rastgele {kd} plan atılıp {kw} plan × 1,5 yapıldığında kasa ya da kazanma en az bu kadar: "
                  f"**{hits} / {DRAWS}**.", "",
              f"Hedef düşüş: son 3 yıl %{target[3 * 365]}, son yıl %{target[365]} (bugünkü ayar, ALGO_RISK %{BASE_RISK}).",
              "Araştırma sütununda 'ağırlık' kazanma oranını değiştirmez; kazanma = sonuçlanan işlemler (|R| > 0,1)."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-4:]))


if __name__ == "__main__":
    main()
