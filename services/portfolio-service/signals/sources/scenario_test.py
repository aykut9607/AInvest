r"""Scenario tracking ("which path are we on?") tested, then put on the algorithm's trades (Aykut, 5 Dec 2026).

1. Touches: when price reaches an alive scenario's zone (4h and 1d degrees, `signals/rules/scenario_track.py`), Aykut's
   confirmation rule at the zone edge: a 4h close 3 % away in the turn's direction before price trades 3 % beyond the edge.
   Control: the twin zone moved 5-15 %. Split: main path vs alternative at the touch, kind, degree.
2. As a setup of its own: enter at the zone edge in the turn's direction, stop 3 % beyond, out at the first 4h close 3 % away
   (R = that close's distance / 3 %), fee 0.11 % round trip; 90 days at most.
3. On the step-18 algorithm (combine4.algorithm_trades):
     confirmed    a real scenario touched its zone in the 12 hours before the entry and the trade is in the turn's direction
     contradicted at the entry, the main alive scenario of a degree expects price to move against the trade
   Variants: without the contradicted trades; only the confirmed ones; confirmed at 2x size.
Periods: the last 3 years and the last year (to the end of the perp data for 3).

  .\venv\Scripts\python.exe -m signals.sources.scenario_test     -> signals/reports/senaryo-takibi.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.rules.scenario_track import edge, frame_table, track
from signals.sources.combine4 import algorithm_trades
from signals.sources.elliott_guides import Tape
from signals.sources.m45_all import _z_two
from signals.sources.m4_visuals import spot_frame
from signals.sources.npoc_test import first_touch

OUT = Path(__file__).resolve().parents[1] / "reports" / "senaryo-takibi.md"
PCT, FEE, CAP = 0.03, 0.11, 90 * 96


def react_trade(tape: Tape, x: float, since: pd.Timestamp, turn_up: bool) -> dict | None:
    """First touch of x from `since`; win = a 4h close 3 % away in the turn direction before a 3 % wick beyond; R as a trade."""
    s = int(tape.F.index.searchsorted(since))
    t = first_touch(tape.lo, tape.hi, x, s)
    if t < 0:
        return None
    e = min(len(tape.cl), t + CAP)
    L, H, C, Q = tape.lo[t:e], tape.hi[t:e], tape.cl[t:e], tape.is4h[t:e]
    if turn_up:
        fail, win = np.flatnonzero(L <= x * (1 - PCT)), np.flatnonzero(Q & (C >= x * (1 + PCT)))
    else:
        fail, win = np.flatnonzero(H >= x * (1 + PCT)), np.flatnonzero(Q & (C <= x * (1 - PCT)))
    f, w = (fail[0] if len(fail) else np.inf), (win[0] if len(win) else np.inf)
    if f == np.inf and w == np.inf:
        return None
    ok = w < f
    r = (abs(C[int(w)] / x - 1) / PCT if ok else -1.0) - FEE / 100 / PCT
    return {"time": tape.F.index[t], "win": float(ok), "r": r}


def rate(X: pd.DataFrame, C: pd.DataFrame, label: str) -> str:
    if len(X) < 5:
        return f"| {label} | {len(X)} | — | — | — |"
    return (f"| {label} | {len(X)} | **%{100 * X.win.mean():.0f}** | %{100 * C.win.mean():.0f} (n {len(C)}) · z {_z_two(X.win, C.win):+.1f} | "
            f"{X.r.sum():+.1f}R ({X.r.mean():+.2f}) |")


def stats(T: pd.DataFrame) -> str:
    if not len(T):
        return "0"
    pnl = T.r * T["size"]
    return f"{len(T)} · %{100 * (T.r > 0).mean():.1f} · {pnl.sum():+.1f}R"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    tape = Tape()
    tables = []
    for degree in ("4h", "1d"):
        df = spot_frame(degree)
        df = df[df.index >= "2020-01-01"]
        tables.append(frame_table(df, track(df, degree)))
    S = pd.concat(tables, ignore_index=True)
    rows = []
    for r in S[S.how == "touch"].itertuples():
        out = react_trade(tape, edge(r), r.end, turn_up=r.dir == -1)
        if out:
            rows.append({**r._asdict(), **out})
    T = pd.DataFrame(rows)
    end = tape.F.index[-1]
    lines = ["# Senaryo takibi ('hangi yoldayız'): test ve algoritmaya etkisi", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Senaryo sayısı (gerçek): {int(S.real.sum())}; sonuç: dokunuş {int((S.real & (S.how == 'touch')).sum())}, "
             f"geçersiz {int((S.real & (S.how == 'dead')).sum())}, süre doldu {int((S.real & (S.how == 'expired')).sum())}.", ""]
    for name, days in (("Son 3 yıl", 3 * 365), ("Son 1 yıl", 365)):
        P = T[T.time >= end - pd.Timedelta(days=days)]
        R, C = P[P.real], P[~P.real]
        lines += [f"## {name}: hedef bölgesine dokunuşta dönüş (işlem olarak da)", "",
                  "| grup | n | çalıştı | kontrol (kaydırılmış bölge) · z | işlem olarak R (ort.) |", "|---|---|---|---|---|",
                  rate(R, C, "hepsi"), rate(R[R["rank"] == 0], C[C["rank"] == 0], "ana yol"),
                  rate(R[R["rank"] >= 1], C[C["rank"] >= 1], "alternatif yol")]
        for kind in ("impulse", "abc", "after5", "wxyxz"):
            lines.append(rate(R[R.kind == kind], C[C.kind == kind], f"tür: {kind}"))
        for deg in ("4h", "1d"):
            lines.append(rate(R[R.degree == deg], C[C.degree == deg], f"derece: {deg}"))
        per_year = len(R) / (days / 365)
        lines += ["", f"Tek başına kurulum olarak: yılda ≈ {per_year:.0f} işlem, kazanma %{100 * R.win.mean():.0f}, toplam {R.r.sum():+.1f}R.", ""]

    # 3. the algorithm's trades
    X, _ = algorithm_trades()
    real = S[S.real]
    touches = T[T.real][["time", "dir"]]                     # exact 15m touch time (no look-ahead)
    conf, contra = [], []
    for t in X.itertuples():
        near = touches[(touches.time <= t.time) & (touches.time >= t.time - pd.Timedelta(hours=12))]
        conf.append(bool(((near.dir == -1) == t.long).any() if len(near) else False))
        c = False
        for deg in ("4h", "1d"):
            alive = real[(real.degree == deg) & (real.born <= t.time) & (real.end > t.time)]
            if len(alive):
                main = alive.loc[alive.fit.idxmax()]
                c |= (main.dir == 1) != t.long
        contra.append(c)
    X["conf"], X["contra"] = conf, contra
    ctrl_t = T[~T.real][["time", "dir"]]
    X["conf_ctrl"] = [bool((((w := ctrl_t[(ctrl_t.time <= t.time) & (ctrl_t.time >= t.time - pd.Timedelta(hours=12))]).dir == -1) == t.long).any()) if True else False for t in X.itertuples()]
    xend = X.time.max()
    lines += ["## Algoritmaya eklenseydi (Adım 18 algoritması, perp verisi sonuna kadar)", "",
              "| varyant | son 3 yıl (işlem · kazanma · R) | son 1 yıl |", "|---|---|---|"]
    for label, Y in (("bugün (Adım 18)", X),
                     ("çelişenler çıkarılırsa", X[~X.contra]),
                     ("yalnız onaylılar", X[X.conf]),
                     ("onaylılar 2 kat", X.assign(size=np.where(X.conf, X["size"] * 2, X["size"])))):
        lines.append(f"| {label} | {stats(Y)} | {stats(Y[Y.time >= xend - pd.Timedelta(days=365)])} |")
    lines += ["", "| grup | son 3 yıl | son 1 yıl |", "|---|---|---|"]
    for label, Y in (("onaylı işlemler", X[X.conf]), ("kontrol: kaydırılmış bölgeyle onaylı", X[X.conf_ctrl]), ("çelişen işlemler", X[X.contra]), ("ne onaylı ne çelişen", X[~X.conf & ~X.contra])):
        lines.append(f"| {label} | {stats(Y)} | {stats(Y[Y.time >= xend - pd.Timedelta(days=365)])} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
