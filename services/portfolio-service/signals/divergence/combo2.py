r"""v1 (15m) and the new 1h setup, alone and together, one trade at a time with the real exit time (Aykut, 30 Nov 2026).

  v1   15m: RSI + CVD on the same candle + a wick SFP of a broken 15m support (data/work/tablo.pkl, signals/live/v1.py)
  H    1h unit (data/work/tablo-1h.pkl): RSI divergence on 1h, 30m and 15m at the moment of the hour's extreme, CVD divergence on 15m,
       no active 4h leg (fib|4h bacak yok), funding <= 0.01 % (not crowded longs); short at the hour's close, stop = its high + 1.75 %
Both: TRADE_SPEC v1 (plan C), one trade at a time across both, keşif = the first two years, kontrol = the last year.

  .\venv\Scripts\python.exe -m signals.divergence.combo2     -> signals/reports/v1-ve-1h.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import closes
from signals.divergence.combo import run_trade, summary, take
from signals.divergence.table import OUT, PAIR
from signals.divergence.table_analysis import SPLIT
from signals.divergence.turns import load

B = "seviye|S/R flip · SFP fitil → 15m pivot"
H = ("eş zamanlı|RSI 1h+30m+15m ve CVD 15m", "fib|4h bacak yok", "piyasa|funding ≤ %0,01")
ROOM = {"15m": 0.729, "1h": 1.747}
REPORT = Path(__file__).resolve().parents[1] / "reports" / "v1-ve-1h.md"


def trades(T: pd.DataFrame, f: str, name: str) -> pd.DataFrame:
    D = load(PAIR, f)
    ct = closes(D)
    out = []
    for row in T.itertuples():
        got = run_trade(D, int(row.j), ROOM[f])
        if got:
            out.append({"time": row.time, "setup": name, "r": got[0], "exit_time": ct[got[1]], "last": row.last})
    return pd.DataFrame(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    T15, T1 = pd.read_pickle(OUT), pd.read_pickle(OUT.with_name("tablo-1h.pkl"))
    a = trades(T15[(T15.side == "N.U") & (T15.f == "15m") & T15.tags.map(lambda v: B in v)], "15m", "v1")
    b = trades(T1[(T1.side == "N.U") & T1.tags.map(lambda v: all(x in v for x in H))], "1h", "H")
    lines = ["# v1 ve yeni 1h kurulumu: ayrı ayrı ve birlikte (aynı anda tek işlem, gerçek çıkış)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    for title, X in (("v1 (15m)", a), ("H (1h)", b), ("v1 + H birlikte", pd.concat([a, b], ignore_index=True))):
        t = take(X)
        y1 = (t.time < SPLIT) & ~t["last"]
        lines += [f"## {title}", "", f"- keşif 1. yıl: {summary(t[y1])}", f"- keşif 2. yıl: {summary(t[~t['last'] & ~y1])}",
                  f"- **keşif: {summary(t[~t['last']])}**", f"- **kontrol: {summary(t[t['last']])}**", f"- kurulumlar: {t.setup.value_counts().to_dict()}", ""]
        print(title, "| keşif:", summary(t[~t["last"]]), "| kontrol:", summary(t[t["last"]]), flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
