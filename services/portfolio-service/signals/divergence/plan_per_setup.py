r"""Which take-profit plan for each setup? (Aykut, 30 Nov 2026). v1 (15m) and H (1h), Binance BTCUSDT perp, short.

Each setup alone, one trade at a time with the real exit; stop as in TRADE_SPEC v1 (v1: high + 0.729 %, H: high + 1.747 %, at most 5 %);
the plan is chosen on keşif (the first two years) only. Shown: the last year and the last three years. Fee 0.11 % round trip.

  .\venv\Scripts\python.exe -m signals.divergence.plan_per_setup     -> signals/reports/plan-kurulum.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence.manage import INF, simulate_exit
from signals.divergence.trigger_v2 import LAST_YEAR
from signals.live import v1

PLANS = {
    "C (şimdiki): %30 1,5R · %30 2R · %20 3R · %20 5R": [(1.5, 0.3), (2.0, 0.3), (3.0, 0.2), (5.0, 0.2)],
    "yakın: %30 1R · %30 1,5R · %20 2R · %20 3R": [(1.0, 0.3), (1.5, 0.3), (2.0, 0.2), (3.0, 0.2)],
    "uzak: %30 1,5R · %30 3R · %20 5R · %20 8R": [(1.5, 0.3), (3.0, 0.3), (5.0, 0.2), (8.0, 0.2)],
    "çok uzak: %30 2R · %30 4R · %20 6R · %20 10R": [(2.0, 0.3), (4.0, 0.3), (6.0, 0.2), (10.0, 0.2)],
    "B: %40 1R · %20 3R · %20 4R · %20 6R": [(1.0, 0.4), (3.0, 0.2), (4.0, 0.2), (6.0, 0.2)],
    "koşucu: %30 1,5R · %30 3R · %40 hedefsiz": [(1.5, 0.3), (3.0, 0.3), (INF, 0.4)],
    "koşucu 2: %50 1R · %30 2R · %20 hedefsiz": [(1.0, 0.5), (2.0, 0.3), (INF, 0.2)],
    "tamamı 2R": [(2.0, 1.0)],
    "tamamı 3R": [(3.0, 1.0)],
}
W, FEE, MAX_STOP = 300, 0.11, 5.0
REPORT = Path(__file__).resolve().parents[1] / "reports" / "plan-kurulum.md"


def trades(D: pd.DataFrame, js: list[int], room: float, plan: list) -> pd.DataFrame:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        stop = h[j] * (1 + room / 100)
        risk = stop - px
        if risk <= 0 or 100 * risk / px > MAX_STOP:
            continue
        k = slice(j + 1, j + 1 + W)
        r, e = simulate_exit((px - l[k]) / risk, (h[k] - px) / risk, (px - c[k]) / risk, plan)
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


def line(t: pd.DataFrame) -> str:
    if not len(t):
        return "–"
    eq = np.r_[0, t.r.cumsum().to_numpy()]
    dd = float((np.maximum.accumulate(eq) - eq).max())
    return f"{len(t)} · {t.r.mean():+.3f}R · toplam **{t.r.sum():+.1f}R** · %{100 * (t.r > 0).mean():.0f} kazanan · düşüş {dd:.1f}R"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    F = v1.frames_of(load_5m("BTCBN"))
    funding = v1.funding_series()
    setups = {"v1 (15m)": (F[v1.FRAME], v1.signals(F[v1.FRAME], F[v1.LOWER], 0), v1.ROOM_PERCENT),
              "H (1h)": (F[v1.H_FRAME], v1.h_signals(F, funding, 0), v1.H_ROOM)}
    end = F[v1.FRAME].index[-1]
    lines = ["# Kurulum başına kâr alma planı", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · R/işlem · toplam R · kazanan · en büyük düşüş (R).", ""]
    for name, (D, js, room) in setups.items():
        lines += [f"## {name}", "", "| plan | keşif (ilk 2 yıl) | son 1 yıl | son 3 yıl |", "|---|---|---|---|"]
        best = None
        for pname, plan in PLANS.items():
            t = trades(D, js, room, plan)
            k, y1 = t[t.time < LAST_YEAR], t[t.time >= end - pd.Timedelta(days=365)]
            lines.append(f"| {pname} | {line(k)} | {line(y1)} | {line(t)} |")
            if best is None or k.r.sum() > best[1]:
                best = (pname, k.r.sum())
        lines += ["", f"Keşifte en iyi: **{best[0]}**", ""]
        print(name, "keşifte en iyi:", best, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
