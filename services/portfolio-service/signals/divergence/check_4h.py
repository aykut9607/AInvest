r"""4h candidates with the real exit, one trade at a time (Aykut, 30 Nov 2026). Table data/work/tablo-4h.pkl (Binance BTCUSDT perp).
Stop = the extreme + the 4h SFP room (N.U 5.263 %, P.U 3.423 %), at most 10 %; plans C and "uzak"; fee 0.11 %.

  .\venv\Scripts\python.exe -m signals.divergence.check_4h     -> signals/reports/4h-adaylar.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.manage import simulate_exit
from signals.divergence.plan_per_setup import PLANS, line
from signals.divergence.table import MAX_STOP_4H, OUT, PAIR, ROOM_4H
from signals.divergence.trigger_v2 import LAST_YEAR
from signals.divergence.turns import load

W, FEE = 300, 0.11
CANDIDATES = {
    "P.U · RSI 4h + 4h trend aşağı": ("P.U", ("eş zamanlı|RSI 4h", "piyasa|4h trend aşağı"), ()),
    "P.U · RSI 4h+1h+30m+15m": ("P.U", ("eş zamanlı|RSI hepsi",), ()),
    "N.U · RSI 4h + OI artış, 4 dilimde değil": ("N.U", ("eş zamanlı|RSI 4h", "piyasa|OI 24s artış > %2"), ("eş zamanlı|RSI 4 dilimde",)),
}
REPORT = Path(__file__).resolve().parents[1] / "reports" / "4h-adaylar.md"


def trades(D, js, side, room, plan) -> pd.DataFrame:
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    out, free = [], -1
    for j in sorted(js):
        if j < free or j + W + 1 >= len(D):
            continue
        px = c[j]
        if side == "N.U":
            stop = h[j] * (1 + room / 100)
            risk = stop - px
        else:
            stop = l[j] * (1 - room / 100)
            risk = px - stop
        if risk <= 0 or 100 * risk / px > MAX_STOP_4H:
            continue
        k = slice(j + 1, j + 1 + W)
        if side == "N.U":
            fav, adv, cl = (px - l[k]) / risk, (h[k] - px) / risk, (px - c[k]) / risk
        else:
            fav, adv, cl = (h[k] - px) / risk, (px - l[k]) / risk, (c[k] - px) / risk
        r, e = simulate_exit(fav, adv, cl, plan)
        free = j + 1 + e
        out.append({"time": D.index[j], "r": r - FEE / (100 * risk / px)})
    return pd.DataFrame(out)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    T = pd.read_pickle(OUT.with_name("tablo-4h.pkl"))
    D = load(PAIR, "4h")
    end = D.index[-1]
    lines = ["# 4h adayları, gerçek çıkışla tek işlem", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[0].split("\n")[1:]), "",
             "| aday | plan | keşif (ilk 2 yıl) | son 1 yıl | son 3 yıl |", "|---|---|---|---|---|"]
    for name, (side, need, veto) in CANDIDATES.items():
        S = T[(T.side == side) & T.tags.map(lambda v: all(x in v for x in need) and not any(x in v for x in veto))]
        for pname in ("C (şimdiki): %30 1,5R · %30 2R · %20 3R · %20 5R", "uzak: %30 1,5R · %30 3R · %20 5R · %20 8R"):
            t = trades(D, S.j.astype(int).tolist(), side, ROOM_4H[side], PLANS[pname])
            k, y1 = t[t.time < LAST_YEAR], t[t.time >= end - pd.Timedelta(days=365)]
            lines.append(f"| {name} | {pname.split(':')[0]} | {line(k)} | {line(y1)} | {line(t)} |")
            print(name, pname.split(":")[0], "| keşif", line(k), "| 1 yıl", line(y1), "| 3 yıl", line(t), flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
