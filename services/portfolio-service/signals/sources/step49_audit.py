r"""Step 49 (Aykut, 7 Dec 2026: "diğer kuralları da kontrol et, eksik-yanlış var mı"). The cut-data check (`live/leak_check.py`) found no
plan that changes when later data is removed. Two things it cannot see, found by reading the code:

  1. M2 golden's x2 size (step 18: our 15m RSI / CVD divergence at the fill) is read on the FILL candle, known only at its close; the
     limit order filled during that candle, so its size had to be set before. Honest: the last candle closed before the fill, or no x2.
  2. Binance's 5m OI value stamped t follows the trading of the bar that STARTS at t (|dOI| vs volume: corr 0.57 with that bar, 0.49 with
     the bar ending at t), so it is known only ~5 min after its stamp. HL's "OI fell with the price" reads it at the decision: 5 min early.
     Honest: OI used 5 min after its stamp. (The big accounts' ratio is read at the signal candle's OPEN, 15 min / 1 h before the
     decision: no issue.)

Each against today's algorithm (G), last 3 years and last year: trades, win rate, R (size-weighted), the account at 1.52 % and at G's
largest drawdown.

  .\venv\Scripts\python.exe -m signals.sources.step49_audit     -> signals/reports/adim49-denetim.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from signals.live import algo
from signals.sources.combine4 import algorithm_trades
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats
from signals.sources.step28_new_rules import win
from signals.sources.step35_relative_weights import at_dd, weighted

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim49-denetim.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cases = {"G (bugün)": {}, "1. M2 ×2: dolumdan önceki mum": {"m2_div": "before"}, "1. M2 ×2 yok": {"m2_div": "none"},
             "2. HL: OI 5 dk sonra": {"oi_lag": "5min"}, "1 + 2 (M2 ×2 yok, OI 5 dk)": {"m2_div": "none", "oi_lag": "5min"}}
    runs = {k: algorithm_trades(**kw)[0] for k, kw in cases.items()}
    end = runs["G (bugün)"].time.max()
    lines = ["# Adım 49: denetim, kesik veri testinin göremediği iki zamanlama", "", " ".join(__doc__.split("\n\n")[1].split()), "",
             "| durum | dönem | işlem | kazanma | R | kasa %1,52 (düşüş) | kasa, G'nin düşüşünde | HL | M2 golden |", "|---|---|---|---|---|---|---|---|---|"]
    base = {}
    for name, X in runs.items():
        for p, days in (("son 3 yıl", 3 * 365), ("son 1 yıl", 365)):
            T = X[X.time >= end - pd.Timedelta(days=days)].reset_index(drop=True)
            a = rehearse(weighted(T, algo.WEIGHT), RISK)
            base.setdefault(p, a)
            _, d = at_dd(weighted(T, algo.WEIGHT), base[p]["dd"])
            lines.append(f"| {name} | {p} | {len(T)} | %{win(T):.1f} | {(T.r * T['size']).sum():+.1f}R | {a['eq']:,.0f} $ (%{a['dd']:.1f}) | "
                         f"{d['eq']:,.0f} $ | {stats(T[T.src == 'HL'])} | {stats(T[T.src == 'M2 golden'])} |")
            print(lines[-1], flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
