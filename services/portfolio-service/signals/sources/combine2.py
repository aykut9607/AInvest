r"""Two more checks (Aykut, 1 Dec 2026), research only.

1. The other direction: OUR divergence as a confirmation on the sources' successful setups. M2 golden + 0.786 (4h legs >= 8.7 %): a 15m
   RSI / CVD divergence (rule 1 / 2, 5m confirmation) at the first fill's 15m bar in the trade's direction. M1 Monday (range >= 3 %, stop
   >= 1.5 %): the same at the wick. With vs without.
2. The algorithm as accepted on 1 Dec: v1 + H + HL with the OI confirmation (price down over 4 h with OI down) + M2 golden + M1 Monday,
   each its own slot; R-unit totals, last 3 years and last year, against v1 + H + HL.

  .\venv\Scripts\python.exe -m signals.sources.combine2     -> signals/reports/kaynak-birlesim2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m
from signals.divergence import step11_third as s11
from signals.divergence.measure import LONG, SHORT
from signals.divergence.step10_cvd import current
from signals.divergence.step13_long import hl_signals, long_trades
from signals.live import v1
from signals.sources.combine import tags
from signals.sources.m1_monday import day_vwap, ranges, trades as monday_trades
from signals.sources.m2_rules import fib_setups

REPORT = Path(__file__).resolve().parents[1] / "reports" / "kaynak-birlesim2.md"


def cell(T: pd.DataFrame) -> str:
    return f"{len(T)} · %{100 * (T.r > 0).mean():.0f} · zararsız %{100 * (T.r > -0.25).mean():.0f} · {T.r.sum():+.1f}R" if len(T) else "0"


def div_at(D: pd.DataFrame, L5: pd.DataFrame, times: pd.Series, sides: pd.Series) -> np.ndarray:
    idx = D.index.searchsorted(pd.DatetimeIndex(times))
    idx = np.clip(idx, 3, len(D) - 1)
    out = np.zeros(len(idx), dtype=bool)
    for name, side in (("LONG", LONG), ("SHORT", SHORT)):
        m = (sides == name).to_numpy()
        if m.any():
            out[m] = v1.divergence(D, L5, idx[m], "rsi", side=side) | v1.divergence(D, L5, idx[m], "cvd", side=side)
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    D, H, L5 = F["15m"], F["1h"], F["5m"]
    end = D.index[-1]
    last = lambda T: T[T.time >= end - pd.Timedelta(days=365)]          # noqa: E731
    vw = day_vwap(bars5, D.index)
    G = pd.DataFrame(fib_setups(D, F["4h"], "4h", vw.to_numpy(), 0.382, "avg2.5", 8.7))
    G["div"] = div_at(D, L5, G.fillTime, G.side)
    M = pd.DataFrame(monday_trades(D, vw, ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=3.0))
    M = M[M.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
    M["div"] = div_at(D, L5, M.wick, M.side)
    lines = ["# Kaynak kuralları: ters yön ve kabul edilen algoritma", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "## 1. Bizim uyumsuzluk, kaynak kurulumlarına onay olarak", "", "| kurulum | uyumsuzluk | son 3 yıl | son 1 yıl |", "|---|---|---|---|"]
    for name, X in (("M2 golden + 0,786", G), ("M1 Pazartesi (≥ %3)", M)):
        for lab, m in (("var", X["div"]), ("yok", ~X["div"]), ("hepsi", X["div"] | ~X["div"])):
            lines.append(f"| {name} | {lab} | {cell(X[m])} | {cell(last(X[m]))} |")
    funding = v1.funding_series()
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    js_v1, js_h = current(F, bars5, funding)
    js_hl = hl_signals(F, funding, lambda f: f <= 0)
    t_v1, t_h = s11.trades(D, js_v1, s11.V1_ROOM), s11.trades(H, js_h, v1.H_ROOM)
    t_hl = long_trades(H, js_hl, 1.547, 5.0)
    tg = tags(bars5, F, "1h", js_hl, LONG, oi)
    t_hl = t_hl.merge(tg[["time", "oi"]], on="time", how="left")
    t_hl_oi = t_hl[t_hl.oi.fillna(False).astype(bool)]
    base = pd.concat([t_v1[["time", "r"]], t_h[["time", "r"]], t_hl[["time", "r"]]])
    new = pd.concat([t_v1[["time", "r"]], t_h[["time", "r"]], t_hl_oi[["time", "r"]], G[["time", "r"]], M[["time", "r"]]])
    lines += ["", "## 2. Kabul edilen algoritma (1 Ara)", "", "| algoritma | son 3 yıl | son 1 yıl |", "|---|---|---|",
              f"| önceki: v1 + H + HL | {cell(base)} | {cell(last(base))} |",
              f"| **yeni: v1 + H + HL (OI onaylı) + M2 golden + M1 Pazartesi** | {cell(new)} | {cell(last(new))} |", "",
              "Kurulum kurulum: " + "; ".join(f"{n} {cell(X)} (son yıl {cell(last(X))})" for n, X in
                                               (("v1", t_v1), ("H", t_h), ("HL+OI", t_hl_oi), ("M2 golden", G), ("M1 Pazartesi", M)))]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
