r"""Look-ahead check of step 26's group: for a random sample of the algorithm's trades, the 4h and 1h spot data are cut at the trade's
time (only candles CLOSED by then), the scenarios rebuilt from scratch, and the tag ("the 4h main path is against the trade") recomputed.
It must equal the tag computed from the full history, trade by trade.

  .\venv\Scripts\python.exe -m signals.sources.step26_lookahead     -> signals/reports/adim26-zaman-denetimi.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.patterns.inner import Inner
from signals.rules.scenario_track import frame_table, track
from signals.sources.combine4 import algorithm_trades
from signals.sources.ev_elliott import candles
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test3 import against
from signals.sources.step26_elliott_against import scenarios

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim26-zaman-denetimi.md"
N = 30


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = scenarios()
    ok = lambda A: A.inner != "bad"                                    # noqa: E731
    X, _ = algorithm_trades()
    X = X[X.time >= X.time.max() - pd.Timedelta(days=3 * 365)].reset_index(drop=True)
    full = against(X, S, "4h", ok)
    rng = np.random.default_rng(7)
    # half from the group, half from the rest, so both answers are checked
    pick = np.concatenate([rng.choice(np.flatnonzero(full), N // 2, replace=False), rng.choice(np.flatnonzero(~full), N // 2, replace=False)])
    df4, df1 = spot_frame("4h"), spot_frame("1h")
    df4, df1 = df4[df4.index >= "2020-01-01"], df1[df1.index >= "2019-06-01"]
    rows = []
    for i in sorted(pick):
        t = X.time.iloc[i]
        a = df4[df4.index + pd.Timedelta("4h") <= t]
        b = df1[df1.index + pd.Timedelta("1h") <= t]
        St = frame_table(a, track(a, "4h", inner=Inner(b, candles, 1.5), log_over=0.25))
        cut = bool(against(X.iloc[[i]], St, "4h", ok)[0])
        rows.append((t, bool(full[i]), cut))
        print(t, full[i], cut, flush=True)
    same = sum(f == c for _, f, c in rows)
    lines = ["# Adım 26 zaman denetimi", "", " ".join(__doc__.strip().split("\n\n")[0].split()), "",
             f"**Aynı: {same} / {len(rows)}** (grupta {sum(f for _, f, _ in rows)}, dışında {sum(not f for _, f, _ in rows)}).", "",
             "| işlem zamanı | tam veri | kesilmiş veri |", "|---|---|---|"] + [f"| {t} | {f} | {c} |" for t, f, c in rows]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[4])


if __name__ == "__main__":
    main()
