r"""Step 31 (Aykut, 6 Dec 2026). Step 30's rules added to the algorithm, step 29's method: the passing rule (N-25) and the ones whose good
side was the same in the discovery years and the last year:

  N-25 rejection wick         bad  -> skipped          N-28 against the daily trend   good -> x 1.5
  N-16 retail crowd           good -> x 1.5            N-18 7-day extreme             bad  -> skipped
  N-25 + N-28                 together
Tags from each live plan (step 30's `features2`, thresholds from the discovery part of the plans). The live code's replay, every variant
scaled (plan.ALGO_RISK) to today's largest drawdown; kept only with more money in the last 3 years AND the last year (a skip also needs a
higher win rate). Luck control for every variant that passes on money: the same number of plans dropped / weighted at random (12 draws per
period).

  .\venv\Scripts\python.exe -m signals.sources.step31_new_rules2_engine     -> signals/reports/adim31-yeni-kurallar-2-motor.md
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
from signals.sources.step30_new_rules2 import NAMES, features2

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim31-yeni-kurallar-2-motor.md"
USE = {"N25": "skip", "N28": "weight", "N16": "weight", "N18": "skip"}
DRAWS = 12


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
    Fe = features2(P, bars5, F, funding, oi, ls, disc)
    none = np.zeros(len(plans), dtype=bool)
    mask = {k: Fe[k].fillna(False).to_numpy().astype(bool) for k in USE}
    variants = {"bugün": (none, none)}
    for k, how in USE.items():
        variants[f"{k} {NAMES[k]} ({'atla' if how == 'skip' else '× 1,5'})"] = (mask[k], none) if how == "skip" else (none, mask[k])
    variants["N25 atla + N28 × 1,5"] = (mask["N25"], mask["N28"] & ~mask["N25"])

    periods = (("son 3 yıl", 3 * 365), ("son 1 yıl", 365))
    target = {d: replay(plans, D, d, BASE_RISK)[0]["maxDrawdownPercent"] for _, d in periods}
    lines = ["# Adım 31: ikinci tur araştırma kuralları algoritmaya eklenince (aynı en büyük düşüşte)", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "| çeşit | plan (atılan / büyütülen) | son 3 yıl: risk · kasa · kazanma | son 1 yıl: risk · kasa · kazanma | ölçüt |", "|---|---|---|---|---|"]
    base, money = {}, {}
    for name, (drop, w) in variants.items():
        V = variant(plans, drop, w)
        cells, ok, okm = [], True, True
        for _, d in periods:
            r, c, wr = at_drawdown(V, D, d, target[d])
            cells.append(f"%{r:.2f} · **{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']}) · %{wr:.1f}")
            if name == "bugün":
                base[d] = (c["end"], wr)
            else:
                okm &= c["end"] > base[d][0]
                ok &= c["end"] > base[d][0] and (wr > base[d][1] if drop.any() else True)
                money.setdefault(name, {})[d] = c["end"]
        verdict = "—" if name == "bugün" else ("geçti" if ok else ("para geçti, kazanma geçmedi" if okm else "geçmedi"))
        lines.append(f"| {name} | {int(drop.sum())} / {int(w.sum())} | {cells[0]} | {cells[1]} | {verdict} |")
        print(lines[-1], flush=True)
        if name != "bugün" and okm:
            money[name]["luck"] = (drop, w)

    luck_lines = []
    rng = np.random.default_rng(31)
    for name, m in money.items():
        if "luck" not in m:
            continue
        drop0, w0 = m["luck"]
        cells = []
        for _, d in periods:
            begin = (D.index[-1] - pd.Timedelta(days=d)).timestamp()
            idx = np.flatnonzero([p.time >= begin for p in plans])
            kd, kw = int(drop0[idx].sum()), int(w0[idx].sum())
            hits = 0
            for _ in range(DRAWS):
                pick = rng.permutation(idx)
                drop, w = np.zeros(len(plans), dtype=bool), np.zeros(len(plans), dtype=bool)
                drop[pick[:kd]] = True
                w[pick[kd:kd + kw]] = True
                _, c, _ = at_drawdown(variant(plans, drop, w), D, d, target[d], steps=7)
                hits += c["end"] >= m[d]
            cells.append(f"**{hits} / {DRAWS}**")
            print(name, d, hits, flush=True)
        luck_lines.append(f"| {name} | {cells[0]} | {cells[1]} |")
    if luck_lines:
        lines += ["", "Şans kontrolü (rastgele aynı sayıda plan atılıp / büyütülünce kasa en az bu kadar):", "",
                  "| çeşit | son 3 yıl | son 1 yıl |", "|---|---|---|", *luck_lines]
    lines += ["", f"Hedef düşüş: son 3 yıl %{target[3 * 365]}, son yıl %{target[365]} (ALGO_RISK %{BASE_RISK})."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
