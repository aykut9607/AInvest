r"""Audit of the live 4.4 algorithm (Aykut, 5 Dec 2026 night: "testleri doğru yaptığına emin ol, her kural için").

A. Look-ahead (repaint) test. The live code and the research share the signal code, so "live = research" does not prove that a signal
   uses only the past. Here the data are cut at several dates; `algo.build` runs on the cut data; every plan decided by the cut must be
   identical (setup, side, time, entry, stop, first target) to the plan built from the full data. A plan that exists only in the full data
   (or differs) used candles after its decision.
B. Coin-flip baseline with the same geometry. For every plan: does price reach its first target (v1 / H / HL 1.5R, M1 TP1, M2 the 0.382
   target) before the stop, on 15m candles (a candle that holds both counts as the stop)? The same geometry (side, stop %, target %) is
   entered at 20 random 15m closes of the same 3 years. The difference is what the rule adds over a coin flip.

  .\venv\Scripts\python.exe -m signals.sources.audit_algo lookahead   -> signals/reports/denetim-algo.md (section A)
  .\venv\Scripts\python.exe -m signals.sources.audit_algo baseline    -> section B
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.live import algo, v1

OUT = Path(__file__).resolve().parents[1] / "reports"


def _inputs(bars5: pd.DataFrame, cut: pd.Timestamp | None):
    funding, oi, ls = v1.funding_series(), algo.oi_series(), algo.ls_series()
    if cut is not None:
        bars5 = bars5[bars5.index < cut]
        funding, oi, ls = funding[funding.index < cut], oi[oi.index < cut], ls[ls.index < cut]
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    return F, bars5, funding, oi, ls


def _key(p) -> tuple:
    first = p.steps[0]["price"] if p.steps else None
    return (p.evidence.get("slot", p.evidence.get("rule")), p.direction, int(p.time), round(p.entry, 2), round(p.stop, 2),
            None if first is None else round(float(first), 2))


def lookahead() -> None:
    bars5 = load_5m("BTCBN")
    end = bars5.index[-1].floor("1D")
    full = algo.build(*_inputs(bars5, None))
    cuts = [end - pd.Timedelta(days=d) for d in (1000, 850, 700, 560, 420, 300, 180, 60)]
    lines = ["## A. Gelecekten bilgi testi (veri kesilerek)", "",
             "Veri her tarihte kesildi; kesilmiş veriyle üretilen planlar, tam veriyle üretilenlerle karşılaştırıldı (kurulum, yön, karar zamanı, "
             "giriş, stop, ilk hedef). Karşılaştırma: kesimden önceki son 120 gün (her kesimde).", "",
             "| kesim | plan (tam veri) | plan (kesik veri) | aynı | yalnız tam veride | yalnız kesik veride |", "|---|---|---|---|---|---|"]
    bad_rows = []
    for cut in cuts:
        t0 = time.time()
        part = algo.build(*_inputs(bars5, cut))
        lo = (cut - pd.Timedelta(days=120)).timestamp()
        a = {_key(p) for p in full if lo <= p.time <= cut.timestamp()}
        b = {_key(p) for p in part if lo <= p.time <= cut.timestamp()}
        only_full, only_cut = sorted(a - b, key=lambda k: k[2]), sorted(b - a, key=lambda k: k[2])
        lines.append(f"| {cut:%Y-%m-%d} | {len(a)} | {len(b)} | {len(a & b)} | {len(only_full)} | {len(only_cut)} |")
        for k in only_full:
            bad_rows.append(("tam", cut, k))
        for k in only_cut:
            bad_rows.append(("kesik", cut, k))
        print(lines[-1], f"({time.time() - t0:.0f} s)", flush=True)
    if bad_rows:
        lines += ["", "Farklı planlar:", "", "| kesim | hangi veride | kurulum / yuva | yön | zaman | giriş | stop | ilk hedef |", "|---|---|---|---|---|---|---|---|"]
        for where, cut, k in bad_rows:
            lines.append(f"| {cut:%Y-%m-%d} | {where} | {k[0]} | {k[1]} | {pd.Timestamp(k[2], unit='s', tz='UTC'):%Y-%m-%d %H:%M} | {k[3]} | {k[4]} | {k[5]} |")
    _write("A", lines)


def _first_hit(t0: np.ndarray, hi, lo, side: int, entry: float, stop: float, target: float, start: int, limit: int) -> int:
    """1 = target before stop, 0 = stop first (or both in one candle), -1 = neither within `limit` candles."""
    for k in range(start, min(len(hi), start + limit)):
        hit_stop = lo[k] <= stop if side == 1 else hi[k] >= stop
        if hit_stop:
            return 0
        if (hi[k] >= target) if side == 1 else (lo[k] <= target):
            return 1
    return -1


def baseline() -> None:
    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    hi, lo, cl = (D[c].to_numpy() for c in ("high", "low", "close"))
    tclose = ((D.index + pd.Timedelta("15min") - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1s")).to_numpy()
    begin = (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp()
    plans = [p for p in algo.build(F, b5, funding, oi, ls) if p.time >= begin]
    rng = np.random.default_rng(7)
    limit = 300 * 4                                     # 300 hours of 15m candles, the research time limit of H / HL
    rows = []
    pool = np.nonzero((tclose >= begin) & (np.arange(len(D)) < len(D) - limit))[0]
    for p in plans:
        side = 1 if p.direction == "LONG" else -1
        setup = p.evidence.get("rule")
        first = next((s for s in p.steps if s.get("units", 0) > 0), None)
        if first is None:
            continue
        i = int(np.searchsorted(tclose, p.time))        # the decision candle (its close = p.time)
        if i >= len(D) or tclose[i] != p.time:
            continue
        stop_pct, tgt_pct = (p.stop / p.entry - 1), (first["price"] / p.entry - 1)
        real = _first_hit(tclose, hi, lo, side, p.entry, p.stop, first["price"], i + 1, limit)
        rnd = []
        for j in rng.choice(pool, 20, replace=False):
            e = cl[j]
            rnd.append(_first_hit(tclose, hi, lo, side, e, e * (1 + stop_pct), e * (1 + tgt_pct), j + 1, limit))
        rows.append({"setup": setup, "time": pd.Timestamp(p.time, unit="s", tz="UTC"), "real": real, "rnd": np.mean([x == 1 for x in rnd if x >= 0]) if any(x >= 0 for x in rnd) else np.nan,
                     "R_target": abs(tgt_pct / stop_pct)})
    T = pd.DataFrame(rows)
    T = T[T.real >= 0]
    lines = ["## B. Yazı tura karşılaştırması (aynı yön, aynı stop ve ilk hedef mesafesi)", "",
             "Gerçek: kuralın girdiği an. Rastgele: aynı geometri, aynı 3 yılda 20 rastgele 15m kapanışı. Ölçü: ilk hedefe stoptan önce ulaşma "
             "(15m mumlar, aynı mumda ikisi = stop). M2 iki yarısı ayrı sayılır.", "",
             "| kurulum | işlem | ilk hedef / stop (medyan) | gerçek: hedefe ulaşma | rastgele (yazı tura) | fark | p (tek yönlü) |", "|---|---|---|---|---|---|---|"]
    from math import erf, sqrt
    for setup, g in list(T.groupby("setup")) + [("hepsi", T)]:
        n, k, q = len(g), int(g.real.sum()), float(g.rnd.mean())
        z = (k - n * q) / sqrt(n * q * (1 - q)) if 0 < q < 1 else 0.0
        p = 0.5 * (1 - erf(z / sqrt(2)))
        lines.append(f"| {setup} | {n} | {g.R_target.median():.2f} | %{100 * k / n:.1f} | %{100 * q:.1f} | {100 * (k / n - q):+.1f} puan | {p:.3f} |")
    for name, days in (("son 1 yıl", 365),):
        g = T[T.time >= T.time.max() - pd.Timedelta(days=days)]
        n, k, q = len(g), int(g.real.sum()), float(g.rnd.mean())
        lines.append(f"| hepsi, {name} | {n} | {g.R_target.median():.2f} | %{100 * k / n:.1f} | %{100 * q:.1f} | {100 * (k / n - q):+.1f} puan | |")
    print("\n".join(lines), flush=True)
    _write("B", lines)


def _write(section: str, lines: list[str]) -> None:
    path = OUT / "denetim-algo.md"
    old = path.read_text(encoding="utf-8") if path.exists() else "# 4.4 algoritmasının denetimi (5 Ara 2026 gece)\n\n" + __doc__.split("\n\n")[1] + "\n"
    head = f"## {section}. "
    parts = old.split("\n## ")
    keep = [parts[0]] + ["## " + x for x in parts[1:] if not ("## " + x).startswith(head)]
    path.write_text("\n".join(x.rstrip("\n") + "\n" for x in keep) + "\n" + "\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"lookahead": lookahead, "baseline": baseline}[sys.argv[1] if len(sys.argv) > 1 else "baseline"]()
