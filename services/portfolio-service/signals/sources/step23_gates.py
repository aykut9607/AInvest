r"""Step 23 (Aykut, 5 Dec 2026 night: "yeni kurallar: 59,5'i 65'e çıkarabilir miyiz"). Two gates from the promising (UMUT) source rules that
can be judged at a trade's entry, fixed BEFORE looking at our trades (no search):

  crowd    M4-89 / M4-125 / M5-61: when the accounts' long share is in its top 10 %, price tends to fall (24 h). Gate: no LONG when the
           all-account long/short ratio (Binance, the last 5m value known at the entry) is >= its 90th percentile, no SHORT when it is
           <= its 10th (the mirror, M4-125 "the crowd's sentiment turns"). Percentiles from the discovery years only.
  weekend  M5-26 / M5-92: Monday-Wednesday tends to reverse the weekend's move (59 % vs 53 % control). Gate: a trade entered Monday to
           Wednesday (UTC) in the SAME direction as Saturday + Sunday's move is not taken.

This is a SCREEN on the research trades (combine4.algorithm_trades): a gated trade is removed after the one-at-a-time choice, so a removed
trade cannot free its slot for a later signal. A gate that passes is redone on the signals before the choice.
Win rate on decisive trades (|r| > 0.1R). Luck control: the same number of trades removed at random (2,000 draws): how often does chance do
at least as well on the win rate? Acceptance: win rate AND R up in the discovery years (first 2), the last year and the last 3 years.

  .\venv\Scripts\python.exe -m signals.sources.step23_gates     -> signals/reports/adim23-kapilar.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame
from signals.sources.combine4 import algorithm_trades
from signals.sources.m45_all import metrics

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim23-kapilar.md"


def win(T: pd.DataFrame) -> float:
    d = T[T.r.abs() > 0.1]
    return 100 * (d.r > 0).mean() if len(d) else float("nan")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, bars5 = algorithm_trades()
    end = X.time.max()
    s3, s1 = end - pd.Timedelta(days=3 * 365), end - pd.Timedelta(days=365)
    X = X[X.time >= s3].reset_index(drop=True)
    disc = X.time < s3 + pd.Timedelta(days=730)

    # crowd: the last all-account ratio known at the entry (a 5m snapshot is known 5 minutes after its stamp, to be safe)
    ratio = metrics().count_long_short_ratio.dropna()
    pos = ratio.index.searchsorted(X.time - pd.Timedelta("5min"), side="right") - 1
    X["crowd"] = np.where(pos >= 0, ratio.to_numpy()[np.maximum(pos, 0)], np.nan)
    hi, lo = X.loc[disc, "crowd"].quantile(0.9), X.loc[disc, "crowd"].quantile(0.1)
    gate_crowd = (X.long & (X.crowd >= hi)) | (~X.long & (X.crowd <= lo))

    # weekend: Saturday + Sunday's move = Sunday's daily close / Friday's daily close
    Dd = frame(bars5, "1d")
    day = X.time.dt.floor("1D")
    dow = X.time.dt.day_of_week
    monday = day - pd.to_timedelta(dow, unit="D")
    fri, sun = Dd.close.reindex(monday - pd.Timedelta(days=3)).to_numpy(), Dd.close.reindex(monday - pd.Timedelta(days=1)).to_numpy()
    wk = np.sign(sun / fri - 1)
    gate_week = dow.isin({0, 1, 2}).to_numpy() & (wk == np.where(X.long, 1, -1))

    rng = np.random.default_rng(3)
    lines = ["# Adım 23: iki kapı (kalabalık, hafta sonu) — tarama", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Kalabalık eşikleri (keşif yılları): üst %10 ≥ {hi:.3f}, alt %10 ≤ {lo:.3f}.", "",
             "| kapı | elenen (3 yıl) · elenenlerde kazanma | keşif (ilk 2 yıl): kazanma · R | son 1 yıl | son 3 yıl | şans: rastgele eleme en az bu kadar iyi | ölçüt |",
             "|---|---|---|---|---|---|---|"]
    periods = (("keşif", disc.to_numpy()), ("son 1 yıl", (X.time >= s1).to_numpy()), ("son 3 yıl", np.ones(len(X), dtype=bool)))
    for name, g in (("yok", np.zeros(len(X), dtype=bool)), ("kalabalık", gate_crowd.to_numpy()), ("hafta sonu", gate_week),
                    ("ikisi", gate_crowd.to_numpy() | gate_week)):
        cells, ok = [], True
        for _, m in periods:
            P, K = X[m], X[m & ~g]
            w0, w1 = win(P), win(K)
            r0, r1 = float((P.r * P["size"]).sum()), float((K.r * K["size"]).sum())
            cells.append(f"%{w1:.1f} · {r1:+.1f}R" + ("" if name == "yok" else f" ({w1 - w0:+.1f} puan, {r1 - r0:+.1f}R)"))
            ok &= w1 > w0 and r1 > r0
        G = X[g]
        k = int(g.sum())
        if k:
            base_w = win(X[~g])
            hits = 0
            for _ in range(2000):
                drop = np.zeros(len(X), dtype=bool)
                drop[rng.choice(len(X), k, replace=False)] = True
                hits += win(X[~drop]) >= base_w
            luck = f"%{100 * hits / 2000:.1f}"
        else:
            luck = "—"
        lines.append(f"| {name} | {k} · %{win(G):.1f} | {cells[0]} | {cells[1]} | {cells[2]} | {luck} | "
                     f"{'—' if name == 'yok' else ('geçti' if ok else 'geçmedi')} |")
        print(lines[-1], flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
