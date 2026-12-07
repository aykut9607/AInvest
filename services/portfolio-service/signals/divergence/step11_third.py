r"""Step 11 (Aykut, 30 Nov 2026): a third setup. H's recipe, moved up one or two frames, fixed before measuring:

  H (today)  1h new high; at the 5m moment of the high: 1h RSI, 30m RSI and CVD, 15m RSI and CVD divergence; no active 4h leg;
             0 <= funding <= 0.01 %; stop = high + 1.747 % (1h SFP room)
  H2 (2h)    2h RSI, 1h RSI and CVD, 30m RSI and CVD; no active 8h leg; same funding; stop = high + 3.03 % (between the 1h 1.747 % and
             the 4h 5.263 % SFP rooms, geometric mean: backtest 2 had no 2h); at most 10 %
  H4 (4h)    4h RSI, 2h RSI and CVD, 1h RSI and CVD; no active 1d leg; same funding; stop = high + 5.263 % (4h SFP room); at most 10 %
Every lower candle must have closed by the signal's close (no look ahead); rule 2 confirmed on the next lower frame. Far plan, entry at the
close, one trade at a time per setup (each setup its own slot, as in the engine's design). Criterion (Aykut), on the whole algorithm (v1 + H
+ the new setup together): BOTH the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step11_third     -> signals/reports/adim11-ucuncu.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.divergence.backtest2 import closes
from signals.divergence.manage import simulate_exit
from signals.divergence.plan_per_setup import FEE, W
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step10_cvd import current
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.divergence.trigger_v2 import leg_arrays
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
LOWER = {"4h": "2h", "2h": "1h", "1h": "30m", "30m": "15m", "15m": "5m"}
RECIPES = {
    "H2 (2h)": {"frame": "2h", "checks": (("2h", ("rsi",)), ("1h", ("rsi", "cvd")), ("30m", ("rsi", "cvd"))), "leg": "8h",
                "room": round(float(np.sqrt(1.747 * 5.263)), 3), "max_stop": 10.0},
    "H4 (4h)": {"frame": "4h", "checks": (("4h", ("rsi",)), ("2h", ("rsi", "cvd")), ("1h", ("rsi", "cvd"))), "leg": "1d",
                "room": 5.263, "max_stop": 10.0},
}
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim11-ucuncu.md"


def recipe_signals(F: dict, funding: pd.Series, r: dict) -> list[int]:
    """H's recipe on another frame (short)."""
    T, five = F[r["frame"]], F["5m"]
    h = T["high"].to_numpy()
    j = np.arange(1, len(T))
    j = j[h[j] > h[j - 1]]
    tct = closes(T)
    k = T.index.searchsorted(five.index, side="right") - 1
    best = pd.Series(five["high"].to_numpy()).groupby(k).idxmax()
    pos = np.full(len(T), -1)
    keep = best.index >= 0
    pos[best.index[keep]] = best.to_numpy()[keep]
    pos = pos[j]
    j, pos = j[pos >= 0], pos[pos >= 0]
    tm = five.index[pos]
    ok = np.ones(len(j), dtype=bool)
    for g, inds in r["checks"]:
        G = F[g]
        c = G.index.searchsorted(tm, side="right") - 1
        ok &= (c >= 3) & (closes(G)[np.clip(c, 0, len(G) - 1)] <= tct[j])
        for ind in inds:
            v = np.zeros(len(j), dtype=bool)
            idx = np.flatnonzero(ok)
            if len(idx):
                v[idx] = v1.divergence(G, F[LOWER[g]], c[idx], ind)
            ok &= v
    one, _ = leg_arrays(T, F[r["leg"]], r["leg"], v1.SHORT)
    ok &= np.isnan(one[j])
    fv = funding.reindex(funding.index.union(tct[j])).ffill().reindex(tct[j]).to_numpy()
    ok &= ~np.isnan(fv) & (fv >= 0) & (fv <= v1.FUNDING_MAX)
    return [int(x) for x in j[ok]]


def trades(D: pd.DataFrame, js: list[int], room: float, max_stop: float = 5.0) -> pd.DataFrame:
    """One short at a time (step2.trades with the far plan and a maximum stop)."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        risk = h[j] * (1 + room / 100) - px
        if risk <= 0 or 100 * risk / px > max_stop:
            continue
        k = slice(j + 1, j + 1 + W)
        r, e = simulate_exit((px - l[k]) / risk, (h[k] - px) / risk, (px - c[k]) / risk, FAR)
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    for f in ("2h", "8h", "1d"):
        F[f] = frame(bars5, f)
    funding = v1.funding_series()
    js_v1, js_h = current(F, bars5, funding)
    end = F[v1.FRAME].index[-1]
    t_v1 = trades(F[v1.FRAME], js_v1, V1_ROOM)
    t_h = trades(F[v1.H_FRAME], js_h, v1.H_ROOM)
    base = pd.concat([t_v1, t_h], ignore_index=True)
    bp = periods(base, end)
    b = {k: stats(v) for k, v in bp.items()}
    lines = ["# Adım 11: üçüncü kurulum (H'nin tarifi üst dilimlerde)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).", "",
             "## Kurulumlar tek tek", "",
             "| kurulum | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl |", "|---|---|---|---|---|---|"]
    for name, t, n in (("v1", t_v1, len(js_v1)), ("H", t_h, len(js_h))):
        p = periods(t, end)
        lines.append(f"| {name} (bugün) | {n} | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} |")
    new = {}
    for name, r in RECIPES.items():
        js = recipe_signals(F, funding, r)
        t = trades(F[r["frame"]], js, r["room"], r["max_stop"])
        new[name] = t
        p = periods(t, end)
        lines.append(f"| {name}, stop %{r['room']:g} | {len(js)} | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} |")
        print(name, "sinyal", len(js), "işlem", len(t), flush=True)
    lines += ["", "## Algoritmanın toplamı (ölçüt buna uygulanır)", "",
              "| algoritma | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|",
              f"| v1 + H (bugün) | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |"]
    for name, t in new.items():
        p = periods(pd.concat([base, t], ignore_index=True), end)
        s = {k: stats(v) for k, v in p.items()}
        lines.append(f"| v1 + H + {name} | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | "
                     f"{'✓' if passes(s, b) else '–'} | {'✓' if every_year(s, b) else '–'} |")
        for k in ("3y", "1y"):
            lines.append(f"|  {k}: kesin | {b[k][0]} → {s[k][0]} işlem | kazanma %{b[k][1]:.1f} → %{s[k][1]:.1f} | R {b[k][2]:+.2f} → {s[k][2]:+.2f} | | | |")
        print(name, "toplamda", "geçti" if passes(s, b) else "geçmedi", flush=True)
    lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
