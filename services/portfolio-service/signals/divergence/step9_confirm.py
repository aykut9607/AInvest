r"""Step 9 (Aykut, 30 Nov 2026): a stricter divergence confirmation, inside Aykut's own rule.

The extra divergence is looked for at the moment of the signal candle's high: the lower-frame candle that holds the 5m bar of that high
(the same way H already reads 30m and 15m). The lower candle must have closed by the signal's close (else the signal is dropped: no look
ahead). Rules 1 and 2 as everywhere (rule 2 confirmed on the next lower frame; on 5m without confirmation).
  v1  + 5m RSI                 + 5m RSI and 5m CVD
  H   + 45m RSI (confirmed 15m) + 30m CVD (confirmed 15m)
Base: v1 with the volume-profile veto and stop room 0.911 % (steps 1, 4), H unchanged; far plan, entry at the close, one trade at a time,
the real exit. Criterion (Aykut): BOTH the total R AND the win rate rise over the last three years AND over the last year.

  .\venv\Scripts\python.exe -m signals.divergence.step9_confirm     -> signals/reports/adim9-onay.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.divergence.backtest2 import closes
from signals.divergence.step1_veto import cell, periods, stats
from signals.divergence.step2 import trades
from signals.divergence.step4_stop import passes
from signals.divergence.step5 import every_year
from signals.live import v1

FAR = [(k, u / 100) for k, u in v1.FAR]
V1_ROOM = v1.ROOM_PERCENT * 1.25          # step 4
REPORT = Path(__file__).resolve().parents[1] / "reports" / "adim9-onay.md"


def extra(F: dict, D: pd.DataFrame, js: list[int], g: str, inds: tuple[str, ...], lower: str | None) -> list[int]:
    """The signals among js with a divergence of every indicator in inds on frame g, at the moment of the signal candle's high."""
    if not js:
        return []
    five = F["5m"]
    k = D.index.searchsorted(five.index, side="right") - 1
    best = pd.Series(five["high"].to_numpy()).groupby(k).idxmax()
    pos = np.full(len(D), -1)
    keep = best.index >= 0
    pos[best.index[keep]] = best.to_numpy()[keep]
    j = np.array(sorted(js), dtype=int)
    p = pos[j]
    j, p = j[p >= 0], p[p >= 0]
    G = F[g]
    c = G.index.searchsorted(five.index[p], side="right") - 1
    ok = (c >= 3) & (closes(G)[np.clip(c, 0, len(G) - 1)] <= closes(D)[j])
    for ind in inds:
        v = np.zeros(len(j), dtype=bool)
        idx = np.flatnonzero(ok)
        if len(idx):
            v[idx] = v1.divergence(G, F[lower] if lower else None, c[idx], ind)
        ok &= v
    return [int(x) for x in j[ok]]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    F = v1.frames_of(bars5)
    F["45m"] = frame(bars5, "45m")
    funding = v1.funding_series()
    js_v1 = v1.signals(F[v1.FRAME], F[v1.LOWER], 0)
    hit = v1.volume_profile_hits(bars5, js_v1)
    js_v1 = [j for j in js_v1 if j not in hit]
    js_h = v1.h_signals(F, funding, 0)
    D15, DH = F[v1.FRAME], F[v1.H_FRAME]
    setups = {
        "v1 (15m, vetolu, stop %0,911)": (D15, js_v1, V1_ROOM, [
            ("+ 5m RSI", extra(F, D15, js_v1, "5m", ("rsi",), None)),
            ("+ 5m RSI ve 5m CVD", extra(F, D15, js_v1, "5m", ("rsi", "cvd"), None))]),
        "H (1h)": (DH, js_h, v1.H_ROOM, [
            ("+ 45m RSI", extra(F, DH, js_h, "45m", ("rsi",), "15m")),
            ("+ 30m CVD", extra(F, DH, js_h, "30m", ("cvd",), "15m"))]),
    }
    end = D15.index[-1]
    lines = ["# Adım 9: uyumsuzluk onayı sıkılaştırılırsa", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             "Hücre: işlem · kazanan · toplam R (komisyon dahil; kazanan = net R > 0).", ""]
    for name, (D, js, room, variants) in setups.items():
        bp = periods(trades(D, js, room, lambda j: FAR), end)
        b = {k: stats(v) for k, v in bp.items()}
        lines += [f"## {name}", "",
                  "| onay | sinyal | **son 3 yıl** | **son 1 yıl** | keşif 1. yıl | keşif 2. yıl | ölçüt | her yıl |", "|---|---|---|---|---|---|---|---|",
                  f"| bugün | {len(js)} | {cell(bp['3y'])} | {cell(bp['1y'])} | {cell(bp['y1'])} | {cell(bp['y2'])} | – | – |"]
        best = None
        for label, keep in variants:
            p = periods(trades(D, keep, room, lambda j: FAR), end)
            s = {k: stats(v) for k, v in p.items()}
            ok, ev = passes(s, b), every_year(s, b)
            lines.append(f"| {label} | {len(keep)} | {cell(p['3y'])} | {cell(p['1y'])} | {cell(p['y1'])} | {cell(p['y2'])} | "
                         f"{'✓' if ok else '–'} | {'✓' if ev else '–'} |")
            if ok and (best is None or s["3y"][2] + s["1y"][2] > best[0]):
                best = (s["3y"][2] + s["1y"][2], label, p)
        lines += ["", (f"**Ölçütü geçen en iyi: {best[1]}.** Son 3 yıl {cell(bp['3y'])} → {cell(best[2]['3y'])}; "
                       f"son 1 yıl {cell(bp['1y'])} → {cell(best[2]['1y'])}.") if best else "Ölçütü geçen seçenek yok.", ""]
        print(name, "en iyi:", best[1] if best else None, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
