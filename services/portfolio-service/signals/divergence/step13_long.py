r"""Step 13 (Aykut, 30 Nov 2026): the long side on 1h. H's recipe mirrored at bottoms, fixed before measuring:

  HL (1h long)  1h new low; at the 5m moment of the low: 1h RSI, 30m RSI and CVD, 15m RSI and CVD divergence (positive: a lower low with
                a higher indicator; rule 2 confirmed on the next lower frame); no active 4h leg (re-long); stop = low - 1.547 % (the 1h P.U
                SFP room of backtest 2), at most 5 %
  Funding, two variants: (a) as H: 0 <= funding <= 0.01 % (neutral, not overheated); (b) mirrored: funding <= 0 (shorts paying).
Every lower candle must have closed by the signal's close. Far plan, entry at the close, one trade at a time, its own slot. Criterion
(Aykut), on the whole algorithm (v1 + H + HL): BOTH the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step13_long     -> signals/reports/adim13-long.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.divergence import step11_third as s11
from signals.divergence.backtest2 import closes
from signals.divergence.manage import simulate_exit
from signals.divergence.measure import LONG
from signals.divergence.plan_per_setup import FEE, W
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step10_cvd import current
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.divergence.trigger_v2 import leg_arrays
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
CHECKS = (("1h", ("rsi",)), ("30m", ("rsi", "cvd")), ("15m", ("rsi", "cvd")))
LOWER = {"1h": "30m", "30m": "15m", "15m": "5m"}
ROOM, MAX_STOP = 1.547, 5.0
FUNDING = {"(a) funding 0 – %0,01 (H gibi)": lambda f: (f >= 0) & (f <= v1.FUNDING_MAX),
           "(b) funding ≤ 0 (aynası)": lambda f: f <= 0}
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim13-long.md"


def hl_signals(F: dict, funding: pd.Series, keep_funding) -> list[int]:
    """1h candle indexes where HL fires (long)."""
    T, five = F["1h"], F["5m"]
    lo = T["low"].to_numpy()
    j = np.arange(1, len(T))
    j = j[lo[j] < lo[j - 1]]
    tct = closes(T)
    k = T.index.searchsorted(five.index, side="right") - 1
    best = pd.Series(five["low"].to_numpy()).groupby(k).idxmin()
    pos = np.full(len(T), -1)
    keep = best.index >= 0
    pos[best.index[keep]] = best.to_numpy()[keep]
    pos = pos[j]
    j, pos = j[pos >= 0], pos[pos >= 0]
    tm = five.index[pos]
    ok = np.ones(len(j), dtype=bool)
    for g, inds in CHECKS:
        G = F[g]
        c = G.index.searchsorted(tm, side="right") - 1
        ok &= (c >= 3) & (closes(G)[np.clip(c, 0, len(G) - 1)] <= tct[j])
        for ind in inds:
            v = np.zeros(len(j), dtype=bool)
            idx = np.flatnonzero(ok)
            if len(idx):
                v[idx] = v1.divergence(G, F[LOWER[g]], c[idx], ind, side=LONG)
            ok &= v
    one, _ = leg_arrays(T, F["4h"], "4h", LONG)
    ok &= np.isnan(one[j])
    fv = funding.reindex(funding.index.union(tct[j])).ffill().reindex(tct[j]).to_numpy()
    ok &= ~np.isnan(fv) & keep_funding(np.nan_to_num(fv, nan=1.0))
    return [int(x) for x in j[ok]]


def long_trades(D: pd.DataFrame, js: list[int], room: float, max_stop: float) -> pd.DataFrame:
    """One long at a time, the far plan, the real exit (the mirror of step11_third.trades)."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        risk = px - l[j] * (1 - room / 100)
        if risk <= 0 or 100 * risk / px > max_stop:
            continue
        k = slice(j + 1, j + 1 + W)
        r, e = simulate_exit((h[k] - px) / risk, (px - l[k]) / risk, (c[k] - px) / risk, FAR)
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars5, funding)
    end = F[v1.FRAME].index[-1]
    base = pd.concat([s11.trades(F[v1.FRAME], js_v1, s11.V1_ROOM), s11.trades(F[v1.H_FRAME], js_h, v1.H_ROOM)], ignore_index=True)
    bp = periods(base, end)
    b = {k: stats(v) for k, v in bp.items()}
    lines = ["# Adım 13: long tarafı, H'nin aynası 1h'de", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).", "",
             "| | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|---|",
             f"| v1 + H (bugün) | | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |"]
    for name, keep_f in FUNDING.items():
        js = hl_signals(F, funding, keep_f)
        t = long_trades(F["1h"], js, ROOM, MAX_STOP)
        p1 = periods(t, end)
        p = periods(pd.concat([base, t], ignore_index=True), end)
        s = {k: stats(v) for k, v in p.items()}
        lines += [f"| HL {name}, tek başına | {len(js)} | {cell(p1['3y'])} | {cell(p1['1y'])} | {cell(p1['y1'])} | {cell(p1['y2'])} | | |",
                  f"| v1 + H + HL {name} | | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | "
                  f"{'✓' if passes(s, b) else '–'} | {'✓' if every_year(s, b) else '–'} |"]
        for k in ("3y", "1y"):
            lines.append(f"|  {k}: kesin | | {b[k][0]} → {s[k][0]} işlem | kazanma %{b[k][1]:.1f} → %{s[k][1]:.1f} | R {b[k][2]:+.2f} → {s[k][2]:+.2f} | | | |")
        print(name, "sinyal", len(js), "işlem", len(t), "toplamda", "geçti" if passes(s, b) else "geçmedi", flush=True)
    lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
