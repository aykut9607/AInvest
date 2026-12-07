r"""Step 26 (5 Dec 2026 night): the strongest Elliott finding of `sources/scenario_test3.py` D, checked before anything is decided.

  group   at the decision, the 4h main path is against the trade. Main path = the most recently born alive real scenario whose inner
          structure is not broken (inner by 1h swings at ATR x 1.5, `rules/scenario_track.py`); research: 92 trades, 79.7 % won
          (discovery 77.8 %, last year 85.0 %), the rest 51.8 %.

A. Robustness on the research trades (combine4.algorithm_trades): each of the 3 years, each setup, long / short.
B. Money, the live code's replay (algo.build + replay.play), the tag computed from each live plan:
     x1.5 / x2   the group's plans weighted, every variant scaled to today's largest drawdown (as in steps 24-25); luck control = the
                 same number of plans picked at random, weighted the same (8 draws, last 3 years)
     only        only the group's plans (the win rate it would give, and its money at today's risk)
Acceptance as always: more money at the same drawdown in the last 3 years AND the last year; for a filter, win rate AND R up in both.

  .\venv\Scripts\python.exe -m signals.sources.step26_elliott_against     -> signals/reports/adim26-elliott-ters.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import load_5m
from signals.live import algo
from signals.live.plan import Plan
from signals.patterns.inner import Inner
from signals.rules.scenario_track import frame_table, track
from signals.sources.audit_algo import _inputs
from signals.sources.combine4 import algorithm_trades
from signals.sources.ev_elliott import candles
from signals.sources.m4_visuals import spot_frame
from signals.sources.scenario_test2 import stats
from signals.sources.scenario_test3 import against
from signals.sources.step25_elliott_weight import BASE_RISK, STEP, at_drawdown, run

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim26-elliott-ters.md"
SAVE15 = Path(__file__).resolve().parents[2] / "data" / "work" / "scenarios-4h-inner15.pkl"
DRAWS = 8


def scenarios() -> pd.DataFrame:
    if SAVE15.exists():
        return pd.read_pickle(SAVE15)
    df = spot_frame("4h")
    df = df[df.index >= "2020-01-01"]
    s = spot_frame("1h")
    S = frame_table(df, track(df, "4h", inner=Inner(s[s.index >= "2019-06-01"], candles, 1.5), log_over=0.25))
    S.to_pickle(SAVE15)
    return S


def scaled(plans: list[Plan], mask: np.ndarray, w: float) -> list[Plan]:
    return [Plan(**(p.as_dict() | {"evidence": p.evidence | {"size": p.evidence.get("size", 1.0) * w}})) if m else p
            for p, m in zip(plans, mask)]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S = scenarios()
    ok = lambda A: A.inner != "bad"                                    # noqa: E731
    X, _ = algorithm_trades()
    xend = X.time.max()
    s3, s1 = xend - pd.Timedelta(days=3 * 365), xend - pd.Timedelta(days=365)
    X = X[X.time >= s3].reset_index(drop=True)
    g = against(X, S, "4h", ok)
    lines = ["# Adım 26: 4h Elliott ana yoluna ters işlemler (iç yapı × 1,5) — sağlamlık ve para", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "", " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             "## A. Araştırma işlemleri: grup / geri kalanlar (işlem · kazanma · R)", "",
             "| bölme | grup | geri kalanlar |", "|---|---|---|"]
    for k in range(3):
        a, b = s3 + pd.Timedelta(days=365 * k), s3 + pd.Timedelta(days=365 * (k + 1))
        m = ((X.time >= a) & (X.time < b)).to_numpy()
        lines.append(f"| {k + 1}. yıl | {stats(X[g & m])} | {stats(X[~g & m])} |")
    for src in ("v1", "H", "HL", "M1 Pazartesi", "M2 golden"):
        m = (X.src == src).to_numpy()
        lines.append(f"| {src} | {stats(X[g & m])} | {stats(X[~g & m])} |")
    for side, m in (("long", X.long.to_numpy()), ("short", ~X.long.to_numpy())):
        lines.append(f"| {side} | {stats(X[g & m])} | {stats(X[~g & m])} |")
    lines.append("")
    print("\n".join(lines[-14:]), flush=True)

    bars5 = load_5m("BTCBN")
    F, b5, funding, oi, ls = _inputs(bars5, None)
    D = F["15m"]
    plans = algo.build(F, b5, funding, oi, ls)
    P = pd.DataFrame({"time": [pd.Timestamp(p.time, unit="s", tz="UTC") - STEP.get(p.evidence.get("rule"), pd.Timedelta("15min")) for p in plans],
                      "long": [p.direction == "LONG" for p in plans]})
    mask = against(P, S, "4h", ok)
    periods = (("son 3 yıl", 3 * 365), ("son 1 yıl", 365))
    target = {d: run(plans, D, d, BASE_RISK)["maxDrawdownPercent"] for _, d in periods}
    base = {d: at_drawdown(plans, D, d, target[d]) for _, d in periods}
    lines += ["## B. Para: canlı kodun provası, aynı en büyük düşüşte", "",
              f"Plan: {len(plans)}, grupta {int(mask.sum())}.", "",
              "| çeşit | son 3 yıl: risk · kasa | son 1 yıl: risk · kasa | ölçüt | şans: rastgele aynı sayıda plan en az bu kadar (3 yıl) |",
              "|---|---|---|---|---|",
              "| bugün | " + " | ".join(f"%{base[d][0]:.2f} · **{base[d][1]['end']:,.0f} $** (düşüş %{base[d][1]['maxDrawdownPercent']})"
                                      for _, d in periods) + " | — | — |"]
    rng = np.random.default_rng(26)
    begin3 = (D.index[-1] - pd.Timedelta(days=3 * 365)).timestamp()
    in3 = np.array([p.time >= begin3 for p in plans])
    for w in (1.5, 2.0):
        cells, okk, ends = [], True, {}
        for _, d in periods:
            r, c = at_drawdown(scaled(plans, mask, w), D, d, target[d])
            cells.append(f"%{r:.2f} · **{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']})")
            ends[d] = c["end"]
            okk &= c["end"] > base[d][1]["end"]
        k = int((mask & in3).sum())
        hits = 0
        for _ in range(DRAWS):
            rnd = np.zeros(len(plans), dtype=bool)
            rnd[rng.choice(np.flatnonzero(in3), k, replace=False)] = True
            hits += at_drawdown(scaled(plans, rnd, w), D, 3 * 365, target[3 * 365], steps=7)[1]["end"] >= ends[3 * 365]
        lines.append(f"| grup × {w:g} | {cells[0]} | {cells[1]} | {'geçti' if okk else 'geçmedi'} | {hits} / {DRAWS} |")
        print(lines[-1], flush=True)
    only = [p for p, m in zip(plans, mask) if m]
    cells = []
    for _, d in periods:
        c = run(only, D, d, BASE_RISK)
        cells.append(f"**{c['end']:,.0f} $** (düşüş %{c['maxDrawdownPercent']})")
    lines.append(f"| yalnız grup (bugünkü risk) | {cells[0]} | {cells[1]} | (filtre: A'daki kazanma / R'ye bak) | — |")
    lines += ["", f"Hedef düşüş: son 3 yıl %{target[3 * 365]}, son yıl %{target[365]} (bugünkü ayar, ALGO_RISK %{BASE_RISK})."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-4:]))


if __name__ == "__main__":
    main()
