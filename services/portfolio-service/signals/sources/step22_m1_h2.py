r"""Step 22 (Aykut, 5 Dec 2026 night: "ikisini de yap, önce M1 sonra H ikinci yuva"). Measured with the live code's replay
(`signals/live/algo.build` + `replay.play`, the same as the research trade by trade), one 1,000 USD account, 1.25 % risk.

M1 (the audit: M1 does not beat a coin flip with its own geometry, +2.5 points, p 0.33):
  a) M1 out;  b) M1 only with our 15m RSI / CVD divergence at the wick (the step-18 flag already in the rule, no new search):
  first: does that subgroup beat the coin flip (same side, stop and TP1 distance, 20 random 15m closes each)?
H second slot (298 H signals in 3 years, 71 traded: the slot was busy):
  first: how many signals belong to the same top (within 12 h of the previous H signal);
  then: two H trades may be open at once (`replay.play(capacity={"H": 2})`).
Acceptance (since step 4): the win rate AND the total R must rise in the last 3 years AND in the last year. Win rate on trades that ended
decisively (|R| > 0.1, the audit's measure); M2's two halves count as one trade.

  .\venv\Scripts\python.exe -m signals.sources.step22_m1_h2     -> signals/reports/adim22-m1-h2.md
"""

from __future__ import annotations

import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live import algo, v1
from signals.live.replay import curve, play
from signals.sources.audit_algo import _first_hit, _inputs
from signals.data.perp_frames import load_5m

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim22-m1-h2.md"


def stats(trades: list[dict]) -> dict:
    rows = []
    for x in trades:
        if x["status"] != "CLOSED":
            continue
        unit = x["balanceBefore"] * algo.planning.ALGO_RISK / 100          # 1.25 % of the account at entry = 1 R of the algorithm
        key = x["slot"].rsplit(" ", 1)[0] if x["rule"] == "M2 golden" else id(x)
        rows.append({"key": key, "rule": x["rule"], "pnl": x["pnlUsd"], "risk": x["riskUsd"], "Rsz": x["pnlUsd"] / unit})
    T = pd.DataFrame(rows).groupby("key").agg(rule=("rule", "first"), pnl=("pnl", "sum"), risk=("risk", "sum"), Rsz=("Rsz", "sum"))
    T["R"] = T.pnl / T.risk
    d = T[T.R.abs() > 0.1]
    return {"n": len(T), "dec": len(d), "win": 100 * (d.R > 0).mean(), "R": float(T.Rsz.sum()), "by": T}


def coin(plans, D, setup_filter) -> tuple[int, int, float]:
    hi, lo, cl = (D[c].to_numpy() for c in ("high", "low", "close"))
    tclose = ((D.index + pd.Timedelta("15min") - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()
    limit = 1200
    begin = (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp()
    pool = np.nonzero((tclose >= begin) & (np.arange(len(D)) < len(D) - limit))[0]
    rng = np.random.default_rng(11)
    real, rnd = [], []
    for p in plans:
        if p.time < begin or not setup_filter(p):
            continue
        side = 1 if p.direction == "LONG" else -1
        first = next(s for s in p.steps if s.get("units", 0) > 0)
        i = int(np.searchsorted(tclose, p.time))
        if i >= len(D) or tclose[i] != p.time:
            continue
        sp, tp = p.stop / p.entry - 1, first["price"] / p.entry - 1
        r = _first_hit(tclose, hi, lo, side, p.entry, p.stop, first["price"], i + 1, limit)
        if r < 0:
            continue
        real.append(r)
        for j in rng.choice(pool, 20, replace=False):
            e = cl[j]
            x = _first_hit(tclose, hi, lo, side, e, e * (1 + sp), e * (1 + tp), j + 1, limit)
            if x >= 0:
                rnd.append(x)
    n, k, q = len(real), int(sum(real)), float(np.mean(rnd))
    return n, k, q


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    lines = ["# Adım 22: M1 ve ikinci H yuvası", "", " ".join(__doc__.strip().split("\n\n")[1].split()), ""]

    # --- M1: the divergence subgroup against a coin flip
    lines += ["## 1. M1: uyumsuzluklu alt grup yazı turadan iyi mi?", "",
              "| M1 grubu (son 3 yıl, plan) | plan | TP1'e stoptan önce | yazı tura | fark | p |", "|---|---|---|---|---|---|"]
    for name, f in (("hepsi", lambda p: p.evidence.get("rule") == "M1 Pazartesi"),
                    ("uyumsuzluklu (2 kat)", lambda p: p.evidence.get("rule") == "M1 Pazartesi" and p.evidence.get("size") == 2.0),
                    ("uyumsuzluksuz", lambda p: p.evidence.get("rule") == "M1 Pazartesi" and p.evidence.get("size") != 2.0)):
        n, k, q = coin(plans, D, f)
        z = (k - n * q) / sqrt(n * q * (1 - q)) if n and 0 < q < 1 else 0.0
        lines.append(f"| {name} | {n} | %{100 * k / max(n, 1):.1f} | %{100 * q:.1f} | {100 * (k / max(n, 1) - q):+.1f} puan | {0.5 * (1 - erf(z / sqrt(2))):.3f} |")
        print(lines[-1], flush=True)

    # --- H: how many signals belong to the same top
    th = sorted(p.time for p in plans if p.evidence.get("rule") == "H" and p.time >= (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp())
    gaps = np.diff(th) / 3600 if len(th) > 1 else np.array([])
    tops = 1 + int((gaps > 12).sum()) if len(th) else 0
    lines += ["", "## 2. H sinyalleri: kaç ayrı tepe?", "",
              f"Son 3 yılda {len(th)} H sinyali; bir öncekinden 12 saat içinde olan {int((gaps <= 12).sum())}, yani **{tops} ayrı tepe** "
              f"(aradaki süre medyanı {np.median(gaps):.0f} saat).", ""]
    print(lines[-2], flush=True)

    # --- the account rehearsal
    t = ((D.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy().astype(float)
    variants = [("bugün", lambda p: True, None),
                ("a) M1 yok", lambda p: p.evidence.get("rule") != "M1 Pazartesi", None),
                ("b) M1 yalnız uyumsuzluklu", lambda p: p.evidence.get("rule") != "M1 Pazartesi" or p.evidence.get("size") == 2.0, None),
                ("c) H iki yuva", lambda p: True, {"H": 2}),
                ("a + c", lambda p: p.evidence.get("rule") != "M1 Pazartesi", {"H": 2}),
                ("b + c", lambda p: p.evidence.get("rule") != "M1 Pazartesi" or p.evidence.get("size") == 2.0, {"H": 2}),
                # the fair comparison for c: the same drawdown reached by a higher risk on today's algorithm (1.85 = 1.25 x 11.7 / 7.9)
                ("bugün, risk %1,85 (c ile aynı düşüş)", lambda p: True, None, 1.85)]
    lines += ["## 3. Kasa provası (canlı kod, 1.000 $, %1,25 risk)", "",
              "| çeşit | son 3 yıl: işlem · sonuçlanan · kazanma · R · kasa · düşüş | son 1 yıl | ölçüt |", "|---|---|---|---|---|"]
    base = {}
    for name, keep, cap, *risk in variants:
        algo.planning.ALGO_RISK = risk[0] if risk else 1.25
        cells, ok = [], True
        for days in (3 * 365, 365):
            begin = D.index[-1] - pd.Timedelta(days=days)
            todo = [p for p in plans if p.time >= begin.timestamp() and keep(p)]
            m = t >= begin.timestamp() - 900
            series = {v1.ASSET: (t[m], *(D[c].to_numpy()[m] for c in ("open", "high", "low", "close")))}
            tr = play(todo, series, capacity=cap)
            s, acc = stats(tr), curve(tr)
            if name == "bugün":
                base[days] = s
            else:
                ok &= s["win"] > base[days]["win"] and s["R"] > base[days]["R"]
            hs = s["by"][s["by"].rule == "H"]
            cells.append(f"{s['n']} · {s['dec']} · %{s['win']:.1f} · {s['R']:+.1f}R · **{acc['end']:,.0f} $** · %{acc['maxDrawdownPercent']} "
                         f"(H {len(hs)} · {hs.R.sum():+.1f}R)")
        lines.append(f"| {name} | {cells[0]} | {cells[1]} | {'—' if name == 'bugün' else ('geçti' if ok else 'geçmedi')} |")
        print(lines[-1], flush=True)
    algo.planning.ALGO_RISK = 1.25
    lines += ["", "R = her çeşidin kendi işlem başı riski birim: risk çeşidinin işlemleri ve R'si bugünküyle aynı, farkı yalnız kasa ve düşüş "
              "gösterir (ölçüt sütunu orada anlamsız)."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
