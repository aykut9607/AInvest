r"""Gates counted per event, as the engine trades (Aykut, 30 Nov 2026).

The same top often fires on 15m, 30m, 45m and 1h, one after the other; the engine takes one trade at a time. So a filter is judged on
EVENTS: after the filter, signals of one side less than GAP apart form one event, and only its first signal is traded.
Rules are chosen on keşif (27.11.2023 - 27.11.2025) only, and only if their effect on the event R has the same sign in both of its
years; kontrol (the last year) is only reported. Goal: the total net R of keşif events (at least MIN_EVENTS events in keşif).
TRADE_SPEC v1 (plan C). Tables: data/work/tablo.pkl (RSI + CVD) and tablo-rsi.pkl (RSI only).

  .\venv\Scripts\python.exe -m signals.divergence.event_search     -> signals/reports/olay-arama.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.table import OUT
from signals.divergence.table_analysis import SPLIT

GAP = pd.Timedelta("12h")
MIN_WITH, MIN_EVENTS, MAX_STEPS = 100, 40, 4
REPORT = Path(__file__).resolve().parents[1] / "reports" / "olay-arama.md"


def event_r(t: np.ndarray, r: np.ndarray, m: np.ndarray) -> tuple[float, int, float]:
    """(total R, events, R per event) of the first signal of each event among the masked signals (t sorted, int64 ns)."""
    idx = np.flatnonzero(m)
    if not len(idx):
        return 0.0, 0, np.nan
    tt = t[idx]
    first = idx[np.r_[True, np.diff(tt) > GAP.value]]
    rr = r[first]
    return float(rr.sum()), len(rr), float(rr.mean())


def run(T: pd.DataFrame, side: str) -> list[str]:
    S = T[(T.side == side) & ~T.r.isna()].sort_values("time").reset_index(drop=True)
    t = S.time.dt.as_unit("ns").astype("int64").to_numpy()          # nanoseconds, the same unit as GAP.value
    r = S.r.to_numpy()
    last = S["last"].to_numpy()
    y1 = (S.time < SPLIT).to_numpy() & ~last
    y2 = ~last & ~y1
    tags = sorted({x for v in S.tags for x in v})
    has = {tg: S.tags.map(lambda v, tg=tg: tg in v).to_numpy() for tg in tags}
    has = {tg: h for tg, h in has.items() if h[~last].sum() >= MIN_WITH and (~h[~last]).sum() >= MIN_WITH}

    def show(m: np.ndarray) -> str:
        k = event_r(t, r, m & ~last)
        c = event_r(t, r, m & last)
        return (f"{k[2]:+.3f}R · {k[1]} olay · toplam {k[0]:+.1f}R", f"{c[2]:+.3f}R · {c[1]} olay · toplam {c[0]:+.1f}R")

    base = np.ones(len(S), dtype=bool)
    out = [f"| 0 | temel | {show(base)[0]} | {show(base)[1]} |"]
    m = base.copy()
    for step in range(1, MAX_STEPS + 1):
        cur = event_r(t, r, m & ~last)[0]
        c1, c2 = event_r(t, r, m & y1)[0], event_r(t, r, m & y2)[0]
        best, best_v = None, cur + 1.0
        for tg, h in has.items():
            for mode in ("ŞART", "VETO"):
                mm = m & (h if mode == "ŞART" else ~h)
                tot, n, _ = event_r(t, r, mm & ~last)
                if n < MIN_EVENTS:
                    continue
                d1, d2 = event_r(t, r, mm & y1)[0] - c1, event_r(t, r, mm & y2)[0] - c2
                if d1 <= 0 or d2 <= 0:          # must help in both years of keşif
                    continue
                if tot > best_v:
                    best, best_v = (tg, mode, mm), tot
        if best is None:
            break
        tg, mode, m = best
        a, b = show(m)
        out.append(f"| {step} | {mode}: {tg} | {a} | {b} |")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    lines = ["# Olay bazında kapılar (motor gibi: her olaydan ilk sinyal)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]
    for title, path in (("RSI + CVD aynı mumda", OUT), ("Yalnız RSI", OUT.with_name("tablo-rsi.pkl"))):
        T = pd.read_pickle(path)
        for side in ("N.U", "P.U"):
            lines += [f"## {side} · {title}", "", "| adım | şart | keşif (ilk 2 yıl) | kontrol (son 1 yıl) |", "|---|---|---|---|"] + run(T, side) + [""]
            print("  ", side, title, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
