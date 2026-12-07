r"""Step 29 (Aykut, 6 Dec 2026: "sonra bizdeki teste dahil edince ne oluyor bak"). No research rule passed step 28's screen; the ones whose
good side was the SAME in the discovery years and the last year are added to the algorithm anyway, to see what they would do:

  N-05 trapped positions   bad  -> skipped          N-07 high volatility   good -> x 1.5
  N-08 stretch             bad  -> skipped          N-09 US open           good -> x 1.5
  N-12 top-trader crowd    bad  -> skipped          N-13 previous day level bad -> skipped
  all                      the six together
The tags are computed from each live plan (step 28's `features`, thresholds from the discovery part of the plans). The live code's
replay, every variant scaled (plan.ALGO_RISK) to today's largest drawdown; kept only with more money in the last 3 years AND the last year
(a skip also needs a higher win rate). Luck control for "all": the same numbers of plans dropped / weighted at random (8 draws, 3 years).

  .\venv\Scripts\python.exe -m signals.sources.step29_new_rules_engine     -> signals/reports/adim29-yeni-kurallar-motor.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.live import algo
from signals.sources.audit_algo import _inputs
from signals.sources.step25_elliott_weight import BASE_RISK, STEP
from signals.sources.step27_elliott_both import at_drawdown, replay, variant
from signals.sources.step28_new_rules import NAMES, features

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim29-yeni-kurallar-motor.md"
USE = {"N05": "skip", "N07": "weight", "N08": "skip", "N09": "weight", "N12": "skip", "N13": "skip"}
DRAWS = 8


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    P = pd.DataFrame({"time": [pd.Timestamp(p.time, unit="s", tz="UTC") - STEP.get(p.evidence.get("rule"), pd.Timedelta("15min")) for p in plans],
                      "long": [p.direction == "LONG" for p in plans], "src": [p.evidence.get("rule") for p in plans]})
    end = P.time.max()
    disc = ((P.time >= end - pd.Timedelta(days=3 * 365)) & (P.time < end - pd.Timedelta(days=365))).to_numpy()
    Fe = features(P, bars5, F, funding, oi, ls, disc)
    none = np.zeros(len(plans), dtype=bool)
    variants = {"bugün": (none, none)}
    for k, how in USE.items():
        m = Fe[k].fillna(False).to_numpy().astype(bool)
        variants[f"{k} {NAMES[k]} ({'atla' if how == 'skip' else '× 1,5'})"] = (m, none) if how == "skip" else (none, m)
    drop_all = np.any([Fe[k].fillna(False).to_numpy().astype(bool) for k, h in USE.items() if h == "skip"], axis=0)
    w_all = np.any([Fe[k].fillna(False).to_numpy().astype(bool) for k, h in USE.items() if h == "weight"], axis=0) & ~drop_all
    variants["altısı birlikte"] = (drop_all, w_all)

    periods = (("son 3 yıl", 3 * 365), ("son 1 yıl", 365))
    target = {d: replay(plans, D, d, BASE_RISK)[0]["maxDrawdownPercent"] for _, d in periods}
    lines = ["# Adım 29: araştırma kuralları algoritmaya eklenince (aynı en büyük düşüşte)", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| çeşit | plan (atılan / büyütülen) | son 3 yıl: risk · kasa · kazanma | son 1 yıl: risk · kasa · kazanma | ölçüt |", "|---|---|---|---|---|"]
    base = {}
    goal = None
    for name, (drop, w) in variants.items():
        V = variant(plans, drop, w)
        cells, ok = [], True
        for _, d in periods:
            r, c, wr = at_drawdown(V, D, d, target[d])
            cells.append(f"%{r:.2f} · **{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']}) · %{wr:.1f}")
            if name == "bugün":
                base[d] = (c["end"], wr)
            else:
                ok &= c["end"] > base[d][0] and (wr > base[d][1] if drop.any() else True)
            if name == "altısı birlikte" and d == 3 * 365:
                goal = (c["end"], wr)
        lines.append(f"| {name} | {int(drop.sum())} / {int(w.sum())} | {cells[0]} | {cells[1]} | {'—' if name == 'bugün' else ('geçti' if ok else 'geçmedi')} |")
        print(lines[-1], flush=True)

    rng = np.random.default_rng(29)
    begin3 = (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp()
    in3 = np.flatnonzero([p.time >= begin3 for p in plans])
    kd, kw = int(drop_all[in3].sum()), int(w_all[in3].sum())
    hits = 0
    for _ in range(DRAWS):
        pick = rng.permutation(in3)
        drop, w = np.zeros(len(plans), dtype=bool), np.zeros(len(plans), dtype=bool)
        drop[pick[:kd]] = True
        w[pick[kd:kd + kw]] = True
        _, c, wr = at_drawdown(variant(plans, drop, w), D, 3 * 365, target[3 * 365], steps=7)
        hits += c["end"] >= goal[0]
    lines += ["", f"Şans kontrolü ('altısı birlikte', son 3 yıl): rastgele {kd} plan atılıp {kw} plan × 1,5 yapıldığında kasa en az bu kadar: "
                  f"**{hits} / {DRAWS}**.", "", f"Hedef düşüş: son 3 yıl %{target[3 * 365]}, son yıl %{target[365]} (ALGO_RISK %{BASE_RISK})."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-3:]))


if __name__ == "__main__":
    main()
