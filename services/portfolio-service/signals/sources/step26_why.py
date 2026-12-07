r"""Why do the algorithm's trades against the 4h Elliott main path win more often (step 26)? Diagnostics, last 3 years, research trades.

1. Three groups: against / agreeing with / no main path. Is "against" special, or is "agreeing" bad?
2. Control twins: the same rule with the TWIN scenarios (same birth, direction and invalidation, zone moved 5-15 %). If the twins give
   the same split, the zone (the Elliott target) does not matter, only the birth / direction of the swing structure.
3. Where the trade sits: the main scenario's kind, its age, the distance from price to its zone, and how the trades end (R, duration).

  .\venv\Scripts\python.exe -m signals.sources.step26_why     -> signals/reports/adim26-neden.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.sources.combine4 import algorithm_trades
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test2 import stats
from signals.sources.step26_elliott_against import scenarios

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim26-neden.md"
STEP = pd.Timedelta("4h")


def main_row(S: pd.DataFrame, t: pd.Timestamp, real: bool):
    A = S[(S.real == real) & (S.born <= t) & (S.end + STEP > t) & (S.inner != "bad")]
    if not len(A):
        return None
    return A.sort_values(["born", "fit"], ascending=False).iloc[0]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = scenarios()
    X, _ = algorithm_trades()
    X = X[X.time >= X.time.max() - pd.Timedelta(days=3 * 365)].reset_index(drop=True)
    m15 = spot_frame("15m")
    px = m15.close.reindex(X.time - pd.Timedelta("15min"), method="ffill").to_numpy()
    rows = []
    for t, p in zip(X.itertuples(), px):
        r, w = main_row(S, t.time, True), main_row(S, t.time, False)
        rel = "yok" if r is None else ("ters" if (r.dir == 1) != t.long else "aynı")
        twin = "yok" if w is None else ("ters" if (w.dir == 1) != t.long else "aynı")
        dist = np.nan if r is None else 100 * abs((r.lo if r.dir == 1 else r.hi) / p - 1)
        rows.append({"rel": rel, "twin": twin, "kind": None if r is None else r.kind,
                     "age_h": np.nan if r is None else (t.time - r.born) / pd.Timedelta("1h"), "dist": dist,
                     "hold_h": (t.exitTime - t.time) / pd.Timedelta("1h")})
    X = pd.concat([X, pd.DataFrame(rows)], axis=1)
    lines = ["# Adım 26: neden? (teşhis)", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             "## 1. Üç grup (gerçek senaryolar) ve 2. aynı kural ikiz senaryolarla", "",
             "| grup | gerçek senaryoyla | ikiz senaryoyla |", "|---|---|---|"]
    for g in ("ters", "aynı", "yok"):
        lines.append(f"| 4h ana yoluna {g} | {stats(X[X.rel == g])} | {stats(X[X.twin == g])} |")
    lines += ["", "## 3. Ters işlemlerde ana senaryo", "", "| bölme | ters | aynı |", "|---|---|---|"]
    for k in ("abc", "impulse", "after5", "wxyxz"):
        lines.append(f"| tür {k} | {stats(X[(X.rel == 'ters') & (X.kind == k)])} | {stats(X[(X.rel == 'aynı') & (X.kind == k)])} |")
    for a, b, lab in ((0, 24, "senaryo yaşı < 1 gün"), (24, 96, "1–4 gün"), (96, 1e9, "> 4 gün")):
        lines.append(f"| {lab} | {stats(X[(X.rel == 'ters') & (X.age_h >= a) & (X.age_h < b)])} | "
                     f"{stats(X[(X.rel == 'aynı') & (X.age_h >= a) & (X.age_h < b)])} |")
    for a, b, lab in ((0, 3, "bölgeye uzaklık < %3"), (3, 8, "%3–8"), (8, 1e9, "> %8")):
        lines.append(f"| {lab} | {stats(X[(X.rel == 'ters') & (X.dist >= a) & (X.dist < b)])} | "
                     f"{stats(X[(X.rel == 'aynı') & (X.dist >= a) & (X.dist < b)])} |")
    for g in ("ters", "aynı", "yok"):
        G = X[X.rel == g]
        d = G[G.r.abs() > 0.1]
        lines.append(f"| {g}: ort. kazanç / kayıp R, süre | +{d[d.r > 0].r.mean():.2f} / {d[d.r < 0].r.mean():.2f}, medyan "
                     f"{G.hold_h.median():.0f} sa | |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
