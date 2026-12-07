r"""Step 33 (Aykut, 6 Dec 2026: "devam, eski veride algoritmayı test et"). The research algorithm as it stands (variant C of
`combine4.algorithm_trades`: every accepted step up to N-25), UNCHANGED, on data it was never fitted on: Binance BTCUSDT perp 5m bars
2020-01 .. 2023-11 (`signals.data.old_perp`), joined to the research bars. The out-of-sample window starts 2020-09-01, when the Binance
metrics (OI, big accounts' and all accounts' long / short ratio) begin, and ends where the research data begins (2023-11-27). Funding is
stored from 2020. Every threshold stays as it was fixed on the research years.

Reported per period: research trades (win rate on decisive trades, |r| > 0.1R; total R) and the account rehearsal of `prova_final`
(1,000 $ at the start of each period, the live risk 1.52 % times `algo.WEIGHT`, cap 3 %). For comparison: variant B (without N-25) and ""
(without the entry filters of 5-6 Dec), to see whether the filters chosen on the research years also help on the old years.

  .\venv\Scripts\python.exe -m signals.sources.step33_old_data     -> signals/reports/adim33-eski-veri.md
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pandas as pd

from signals.data import perp_frames
from signals.data.trades import RAW_DIR
from signals.live import algo
from signals.sources import combine4, m45_all
from signals.sources.prova_final import RISK, rehearse
from signals.sources.scenario_test2 import stats

OUT = Path(__file__).resolve().parents[1] / "reports" / "adim33-eski-veri.md"
OLD = RAW_DIR / "binance_perp" / "BTCUSDT_old" / "5m.csv"
OOS = (pd.Timestamp("2020-09-01", tz="UTC"), pd.Timestamp("2023-11-27", tz="UTC"))


def all_bars() -> pd.DataFrame:
    new = perp_frames.load_5m("BTCBN")
    old = pd.read_csv(OLD, parse_dates=["open_time"]).set_index("open_time").sort_index()
    old = perp_frames.as_exchange_candles(old[old.index < new.index[0]], open_is_previous_close=False)
    return pd.concat([old, new[old.columns]]).sort_index()


def all_metrics() -> pd.DataFrame:
    frames = []
    for z in sorted((RAW_DIR / "binance" / "_zips" / "um").glob("BTCUSDT-metrics-*.zip")):
        with zipfile.ZipFile(z) as f:
            frames.append(pd.read_csv(f.open(f.namelist()[0])))
    M = pd.concat(frames)
    M["time"] = pd.to_datetime(M.create_time, utc=True)
    M = M.set_index("time").sort_index()[["sum_open_interest", "sum_toptrader_long_short_ratio", "count_long_short_ratio"]].astype(float)
    return M[~M.index.duplicated()]


def periods(end: pd.Timestamp) -> list[tuple[str, pd.Timestamp, pd.Timestamp]]:
    return [("**eski veri, hiç görülmemiş** (01.09.2020 – 26.11.2023)", *OOS),
            ("— 01.09.2020 – 31.12.2021", OOS[0], pd.Timestamp("2022-01-01", tz="UTC")),
            ("— 2022", pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2023-01-01", tz="UTC")),
            ("— 01.01.2023 – 26.11.2023", pd.Timestamp("2023-01-01", tz="UTC"), OOS[1]),
            ("araştırma: son 3 yıl (aynı çalıştırmada)", end - pd.Timedelta(days=3 * 365), end + pd.Timedelta("1s")),
            ("araştırma: son 1 yıl", end - pd.Timedelta(days=365), end + pd.Timedelta("1s"))]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars = all_bars()
    M = all_metrics()
    combine4.load_5m = lambda pair: bars                     # the algorithm reads the joined bars ...
    m45_all.metrics = lambda: M                              # ... and the metrics from 2020-09 (filters.ls_top_at reads them at call time)
    print(f"mum: {len(bars)} {bars.index[0]} .. {bars.index[-1]}; metrics {M.index[0]} .. {M.index[-1]}", flush=True)

    runs = {}
    for v in ("C", "B", ""):
        X, _ = combine4.algorithm_trades(v)
        runs[v] = X
        print(v, len(X), flush=True)
    end = runs["C"].time.max()
    lines = ["# Adım 33: algoritma eski veride (hiç görülmemiş 2020–2023)", "", " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             " ".join(__doc__.strip().split("\n\n")[2].split()), "",
             "| dönem | algoritma (C, N-25 dahil): işlem · kazanma · R | kasa (1.000 $'dan) · en büyük düşüş | B (N-25 yok) | süzgeçsiz |",
             "|---|---|---|---|---|"]
    for name, a, b in periods(end):
        cells = []
        for v in ("C", "B", ""):
            X = runs[v]
            T = X[(X.time >= a) & (X.time < b)].reset_index(drop=True)
            if v == "C":
                W = T.assign(size=T["size"] * T.src.map(algo.WEIGHT).fillna(1.0))
                r = rehearse(W, RISK)
                cells += [stats(T), f"**{r['eq']:,.0f} $** · %{r['dd']:.1f}"]
            else:
                cells.append(stats(T))
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
        print(lines[-1], flush=True)

    X = runs["C"]
    O = X[(X.time >= OOS[0]) & (X.time < OOS[1])]
    lines += ["", "Kurulum kurulum (C):", "", "| kurulum | eski veri (2020–2023) | araştırma son 3 yıl |", "|---|---|---|"]
    R3 = X[X.time >= end - pd.Timedelta(days=3 * 365)]
    for src in X.src.unique():
        lines.append(f"| {src} | {stats(O[O.src == src])} | {stats(R3[R3.src == src])} |")
    lines += ["", "Yönler (C, eski veri): " + " · ".join(f"{'long' if k else 'short'} {stats(g)}" for k, g in O.groupby("long"))]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-12:]))


if __name__ == "__main__":
    main()
