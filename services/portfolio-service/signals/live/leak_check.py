r"""Look-ahead check of the live algorithm (Aykut, 7 Dec 2026: "diğer kuralları da kontrol et, eksik-yanlış var mı"). `algo.build` is
run on all the stored data and again on the data cut at several moments (5m bars, funding, OI and the big accounts' ratio known by the
cut). Every plan decided by the cut must be the same in both: time, side, entry, stop, steps and size. A plan that differs, or exists on
one side only, means a rule read something that was not known yet. (The research's variant G is the same trades as this code: algo_check G.)

  .\venv\Scripts\python.exe -m signals.live.leak_check [cuts]      -> signals/reports/sizinti-kontrol.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.live import algo, v1

OUT = Path(__file__).resolve().parents[1] / "reports" / "sizinti-kontrol.md"
FIVE = pd.Timedelta("5min")


def inputs(cut: pd.Timestamp | None, bars5: pd.DataFrame, funding: pd.Series, oi: pd.Series, ls: pd.Series):
    if cut is not None:
        bars5 = bars5[bars5.index + FIVE <= cut]
        funding, oi, ls = funding[funding.index <= cut], oi[oi.index <= cut], ls[ls.index <= cut]
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    return F, bars5, funding, oi, ls


def key(p) -> tuple:
    ev = p.evidence or {}
    steps = tuple((s.get("zone"), round(float(s.get("price") or 0), 2), s.get("units"), s.get("at"),
                   None if s.get("stop_to") is None else round(float(s["stop_to"]), 2)) for s in p.steps)
    return (int(p.time), p.direction, ev.get("slot", ev.get("rule")), round(p.entry, 2), round(p.stop, 2), round(float(ev.get("size", 1.0)), 4), steps)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    n_cuts = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    bars5 = load_5m("BTCBN")
    funding, oi, ls = v1.funding_series(), algo.oi_series(), algo.ls_series()
    full = algo.build(*inputs(None, bars5, funding, oi, ls))
    end = bars5.index[-1]
    rng = np.random.default_rng(7)
    span = int((end - (end - pd.Timedelta(days=3 * 365))) / pd.Timedelta("1h"))
    cuts = sorted(end - pd.Timedelta(days=3 * 365) + pd.Timedelta(hours=int(h)) for h in rng.integers(24 * 30, span - 24, n_cuts))
    lines = ["# Sızıntı kontrolü: canlı algoritma, veri kesilerek", "", " ".join(__doc__.split("\n\n")[0].split()), "",
             "| kesim | kesime kadar plan (tüm veri) | aynı | yalnız tüm veride | yalnız kesik veride |", "|---|---|---|---|---|"]
    bad = []
    for cut in cuts:
        cut_s = cut.timestamp()
        part = algo.build(*inputs(cut, bars5, funding, oi, ls))
        A = {key(p): p for p in full if p.time <= cut_s}
        B = {key(p): p for p in part if p.time <= cut_s}
        only_a, only_b = sorted(set(A) - set(B)), sorted(set(B) - set(A))
        lines.append(f"| {cut:%Y-%m-%d %H:%M} | {len(A)} | {len(set(A) & set(B))} | {len(only_a)} | {len(only_b)} |")
        print(lines[-1], flush=True)
        # only the last few days before the cut can differ through a look-ahead; older plans differ only by a genuine bug elsewhere
        for k in only_a + only_b:
            bad.append((cut, "tüm veri" if k in A else "kesik veri", k))
    lines += ["", "## Farklı planlar", ""] + ([f"- kesim {c:%Y-%m-%d %H:%M}, yalnız {w}: {pd.Timestamp(k[0], unit='s', tz='UTC'):%Y-%m-%d %H:%M} {k[1]} {k[2]} "
                                                f"giriş {k[3]} stop {k[4]} büyüklük {k[5]}" for c, w, k in bad] or ["Yok: bütün planlar aynı."])
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-12:]))


if __name__ == "__main__":
    main()
