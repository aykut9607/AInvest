r"""Live code vs research (5 Dec 2026): the replay of `signals/live/algo.py` (live plans, `manage.Position` on 15m candles, `replay.play`)
against the research trades of `signals/sources/combine4.algorithm_trades` and their account rehearsal (`sources/prova_final.py`).

Matched trade by trade: v1 / H / HL / M1 by the signal candle, M2 golden by its setup (the two halves of the live engine summed).
Expected differences: the live fee is 0.10 % (research 0.11 %); H and HL are followed on 15m candles (research: 1h), M2's fill candle
is not checked for the stop in the live engine (research: it is, stop first); the live account books partial take-profits as they come.

  .\venv\Scripts\python.exe -m signals.live.algo_check      -> signals/reports/canli-prova-karsilastirma.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.live.algo import WEIGHT, rehearse
from signals.live.replay import curve
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse as research_rehearse

OUT = Path(__file__).resolve().parents[1] / "reports" / "canli-prova-karsilastirma.md"
STEP = {"v1": pd.Timedelta("15min"), "M1 Pazartesi": pd.Timedelta("15min"), "H": pd.Timedelta("1h"), "HL": pd.Timedelta("1h")}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    variant = sys.argv[1] if len(sys.argv) > 1 else None         # e.g. G: the research rules that are in the engine
    X, bars5 = algorithm_trades(variant) if variant else algorithm_trades()
    end = X.time.max()
    lines = ["# Canlı kod ile araştırma provası: karşılaştırma", "", " ".join(__doc__.strip().split("\n\n")[1].split()), ""]
    for name, days in (("Son 3 yıl", 3 * 365), ("Son 1 yıl", 365)):
        trades, _ = rehearse(days)
        acc = curve(trades)
        L = pd.DataFrame([x for x in trades if x["status"] == "CLOSED"])
        L["src"] = L["rule"]
        P = X[X.time >= end - pd.Timedelta(days=days)].reset_index(drop=True)
        P = P.assign(size=P["size"] * P.src.map(WEIGHT))           # the live engine's risk by setup (step 24)
        r = research_rehearse(P, RISK)
        lines += [f"## {name}", "",
                  f"Hesap: canlı kod {acc['end']:,.0f} $ (düşüş %{acc['maxDrawdownPercent']}) · araştırma {r['eq']:,.0f} $ (düşüş %{r['dd']:.1f}).", "",
                  "| kurulum | canlı: işlem · kazanma · R×büyüklük | araştırma | eşleşen işlem | eşleşenlerde R farkı (ortalama · en büyük) |",
                  "|---|---|---|---|---|"]
        for src in ("v1", "H", "HL", "M1 Pazartesi", "M2 golden"):
            Ls, Rs = L[L.src == src].copy(), P[P.src == src].copy()
            if src == "M2 golden":
                Ls["key"] = Ls.slot.str.split(" ").str[2].astype(int)
                g = Ls.groupby("key").agg(pnl=("pnlUsd", "sum"), risk=("riskUsd", "sum"), size=("riskUsd", "size"))
                # a setup's two halves together risk what the research's one setup risks (each half sized 0.5)
                g["R"] = g.pnl / g.risk * np.where(g["size"] == 2, 1.0, 0.5)
                live_n, live_w, live_R = len(g), (g.R > 0).mean(), float((g.pnl / (g.risk / np.where(g["size"] == 2, 1.0, 0.5))).sum())
                matched = "—"
                diff = "—"
            else:
                Ls["R"] = Ls.pnlUsd / Ls.riskUsd
                live_n, live_w = len(Ls), (Ls.R > 0).mean() if len(Ls) else np.nan
                live_R = float(Ls.R.sum())
                Ls["key"] = pd.to_datetime(Ls.time, unit="s", utc=True) - STEP[src]
                M = Rs.merge(Ls[["key", "R"]], left_on="time", right_on="key", how="outer", indicator=True)
                both = M[M._merge == "both"]
                matched = f"{len(both)} / araştırma {len(Rs)} / canlı {len(Ls)}"
                d = (both.R - both.r).abs()
                diff = f"{d.mean():.3f}R · {d.max():.3f}R" if len(both) else "—"
            res = f"{len(Rs)} · %{100 * (Rs.r > 0).mean():.1f} · {(Rs.r * Rs['size']).sum():+.1f}R" if len(Rs) else "0"
            lines.append(f"| {src} | {live_n} · %{100 * live_w:.1f} · {live_R:+.1f}R | {res} | {matched} | {diff} |")
        lines.append("")
        print("\n".join(lines[-9:]), flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
