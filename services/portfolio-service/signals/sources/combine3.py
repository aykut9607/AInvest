r"""Step 18 (Aykut, 1 Dec 2026): a bigger position when OUR divergence confirms a source setup.

The algorithm accepted in step 17 (v1 + H + HL with the OI confirmation + M2 golden + M1 Monday, each its own slot; research trades,
R units). M2 golden and M1 Monday trades with a 15m RSI / CVD divergence at the entry (rule 1 / 2) are taken at 1.5x or 2x size
(1.5R / 2R of risk), the others at 1R. Sizing does not change which trades win, so the win rate stays the same by definition; reported:
total R, R per unit of risk taken, and the deepest drop of the cumulative R curve (in R), last 3 years and last year.

  .\venv\Scripts\python.exe -m signals.sources.combine3     -> signals/reports/kaynak-adim18.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.data.derivatives import load as load_deriv
from signals.data.perp_frames import frame, load_5m
from signals.divergence import step11_third as s11
from signals.divergence.measure import LONG
from signals.divergence.step10_cvd import current
from signals.divergence.step13_long import hl_signals, long_trades
from signals.live import v1
from signals.sources.combine import tags
from signals.sources.combine2 import div_at
from signals.sources.m1_monday import day_vwap, ranges, trades as monday_trades
from signals.sources.m2_rules import fib_setups

REPORT = Path(__file__).resolve().parents[1] / "reports" / "kaynak-adim18.md"


def summary(T: pd.DataFrame) -> str:
    T = T.sort_values("time")
    pnl = T.r * T["size"]
    curve = pnl.cumsum()
    dd = float((curve.cummax().clip(lower=0) - curve).max())
    return (f"{len(T)} · kazanan %{100 * (T.r > 0).mean():.0f} · {pnl.sum():+.1f}R · risk birimi başına {pnl.sum() / T['size'].sum():+.3f}R · "
            f"en derin düşüş {dd:.1f}R")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["4h"] = frame(bars5, "4h")
    D, H, L5 = F["15m"], F["1h"], F["5m"]
    end = D.index[-1]
    vw = day_vwap(bars5, D.index)
    G = pd.DataFrame(fib_setups(D, F["4h"], "4h", vw.to_numpy(), 0.382, "avg2.5", 8.7))
    G["div"] = div_at(D, L5, G.fillTime, G.side)
    M = pd.DataFrame(monday_trades(D, vw, ranges(D, 0), 0.114, 0.214, 1.5, 0, min_range=3.0))
    M = M[M.time.dt.day_of_week.isin({1, 2, 3})].reset_index(drop=True)
    M["div"] = div_at(D, L5, M.wick, M.side)
    funding = v1.funding_series()
    rows = load_deriv("oi_5m")
    oi = pd.Series([v for _, v in rows], index=pd.DatetimeIndex([t for t, _ in rows]))
    js_v1, js_h = current(F, bars5, funding)
    js_hl = hl_signals(F, funding, lambda f: f <= 0)
    t_hl = long_trades(H, js_hl, 1.547, 5.0).merge(tags(bars5, F, "1h", js_hl, LONG, oi)[["time", "oi"]], on="time", how="left")
    ours = pd.concat([s11.trades(D, js_v1, s11.V1_ROOM)[["time", "r"]], s11.trades(H, js_h, v1.H_ROOM)[["time", "r"]],
                      t_hl[t_hl.oi.fillna(False).astype(bool)][["time", "r"]]]).assign(div=False)
    src = pd.concat([G[["time", "r", "div"]], M[["time", "r", "div"]]])
    lines = ["# Adım 18: uyumsuzluk varsa büyük pozisyon", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             f"Uyumsuzluklu kaynak işlemi: {int(src['div'].sum())} (M2 golden {int(G['div'].sum())}, M1 Pazartesi {int(M['div'].sum())}).", "",
             "| büyüklük (uyumsuzluk varsa) | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    for k in (1.0, 1.5, 2.0):
        X = pd.concat([ours.assign(size=1.0), src.assign(size=[k if d else 1.0 for d in src["div"]])])
        Y = X[X.time >= end - pd.Timedelta(days=365)]
        lines.append(f"| {k:g}x {'(Adım 17, bugün)' if k == 1 else ''} | {summary(X)} | {summary(Y)} |")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
