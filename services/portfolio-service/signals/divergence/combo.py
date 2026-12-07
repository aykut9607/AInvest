r"""Two N.U setups, alone and together, one trade at a time with the real exit time (Aykut, 30 Nov 2026).

  A  RSI + CVD on the same candle, at the previous week's high (the trigger frame's rule tree: "Önceki dönem|önceki hafta HIGH")
  B  RSI + CVD on the same candle, at a wick SFP of a broken 15m support (levels.py: "S/R flip · SFP fitil", level from a 15m pivot)
Trade: TRADE_SPEC v1 (entry at the close; stop = the extreme + the frame's SFP room; plan C), the exit = the candle where the last part
closed (a stop, the last take-profit or the 300th candle). One trade at a time: a signal is taken only if the previous trade has closed
by its close. keşif = 27.11.2023 - 27.11.2025, kontrol = the last year. Data: data/work/tablo.pkl (Binance BTCUSDT perp).

  .\venv\Scripts\python.exe -m signals.divergence.combo     -> signals/reports/iki-kurulum.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import closes
from signals.divergence.manage import INF
from signals.divergence.score_r import rooms
from signals.divergence.table import FEE, MAX_STOP, OUT, PAIR, PLAN_C, W
from signals.divergence.table_analysis import SPLIT
from signals.divergence.turns import load

A = "tetik dilimi kural|Önceki dönem|önceki hafta HIGH"
B = "seviye|S/R flip · SFP fitil → 15m pivot"
REPORT = Path(__file__).resolve().parents[1] / "reports" / "iki-kurulum.md"


def run_trade(D: pd.DataFrame, j: int, room_pct: float) -> tuple[float, int] | None:
    """(net R, index of the exit candle) of a short from the close of candle j; None if the stop would be over MAX_STOP %."""
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    px, ext = c[j], h[j]
    stop = ext * (1 + room_pct / 100)
    risk = stop - px
    if risk <= 0 or 100 * risk / px > MAX_STOP:
        return None
    realized, rem, stop_r, step = 0.0, 1.0, 1.0, 0
    for k in range(j + 1, min(j + 1 + W, len(D))):
        fav, adv = (px - l[k]) / risk, (h[k] - px) / risk
        if adv >= stop_r:
            return realized + rem * -stop_r - FEE / (100 * risk / px), k
        new_stop = stop_r
        while step < len(PLAN_C) and PLAN_C[step][0] != INF and fav >= PLAN_C[step][0]:
            realized += PLAN_C[step][1] * PLAN_C[step][0]
            rem -= PLAN_C[step][1]
            new_stop = min(new_stop, 0.0 if step == 0 else -PLAN_C[step - 1][0])
            step += 1
        if rem <= 1e-9:
            return realized - FEE / (100 * risk / px), k
        stop_r = new_stop
    k = min(j + W, len(D) - 1)
    return realized + rem * (px - c[k]) / risk - FEE / (100 * risk / px), k


def take(trades: pd.DataFrame) -> pd.DataFrame:
    """One at a time, by signal close time."""
    keep, free_at = [], pd.Timestamp.min.tz_localize("UTC")
    for t in trades.sort_values("time").itertuples():
        if t.time >= free_at:
            keep.append(t.Index)
            free_at = t.exit_time
    return trades.loc[keep]


def summary(t: pd.DataFrame) -> str:
    if not len(t):
        return "–"
    eq = t.r.cumsum().to_numpy()
    dd = float((np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max())
    streak = run = 0
    for x in t.r:
        run = run + 1 if x <= 0 else 0
        streak = max(streak, run)
    return (f"{len(t)} işlem · {t.r.mean():+.3f}R/işlem · toplam **{t.r.sum():+.1f}R** · kazanan %{100 * (t.r > 0).mean():.0f} · "
            f"en büyük düşüş {dd:.1f}R · en uzun kayıp serisi {streak}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    T = pd.read_pickle(OUT)
    S = T[(T.side == "N.U") & T.tags.map(lambda v: A in v or B in v)].copy()
    S["A"], S["B"] = S.tags.map(lambda v: A in v), S.tags.map(lambda v: B in v)
    frames = {f: load(PAIR, f) for f in S.f.unique()}
    room = rooms()
    out = []
    for row in S.itertuples():
        D = frames[row.f]
        got = run_trade(D, int(row.j), room[row.f]["N.U"])
        if got is None:
            continue
        r, k = got
        out.append({"time": row.time, "f": row.f, "A": row.A, "B": row.B, "r": r, "exit_time": closes(D)[k], "last": row.last,
                    "check": row.r})
    X = pd.DataFrame(out)
    assert np.allclose(X.r, X.check, atol=1e-9), "the trade simulation does not match the table's R"
    lines = ["# İki N.U kurulumu: ayrı ayrı ve birlikte (aynı anda tek işlem, gerçek çıkış zamanıyla)", "",
             " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), "",
             f"- A: {A}", f"- B: {B}", ""]
    for name, m in (("A (önceki hafta tepesi)", X.A), ("B (kırılmış 15m desteğine fitilli dönüş)", X.B), ("A veya B (birlikte)", X.A | X.B)):
        t = take(X[m])
        y1 = (t.time < SPLIT) & ~t["last"]
        lines += [f"## {name}", "", f"- keşif 1. yıl: {summary(t[y1])}", f"- keşif 2. yıl: {summary(t[~t['last'] & ~y1])}",
                  f"- **keşif (2 yıl): {summary(t[~t['last']])}**", f"- **kontrol (son yıl): {summary(t[t['last']])}**",
                  f"- dilimler: {t.f.value_counts().to_dict()}", ""]
        if "birlikte" in name:
            both = t[t.A & t.B]
            lines += [f"- Birlikte alınan işlemlerin {len(both)} tanesinde iki kurulum aynı sinyalde: {summary(both)}",
                      f"- Yalnız A: {summary(t[t.A & ~t.B])}", f"- Yalnız B: {summary(t[t.B & ~t.A])}", ""]
        print(name, "keşif:", summary(t[~t["last"]]), "| kontrol:", summary(t[t["last"]]), flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
