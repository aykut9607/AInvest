r"""Is our CVD right? (Aykut, 29 Nov 2026)

  1. The side: the 5m delta (aggressor buys - sells) must rise with the 5m price change; a flipped side would give a negative correlation.
  2. Bybit BTCUSD (inverse perp, USD) against Binance BTCUSDT (USD-M perp, USDT; data.binance.vision 5m klines, taker-buy volume):
     correlation of the delta per candle and how often it has the same sign, per frame.
  3. The divergence definition, at the real tops / bottoms (zigzag 1h ... 1w, the 5m moment of the extreme; div_frames), rule 1 only:
       close   CVD at the candle's close below the previous candle's (= the candle's own delta is negative): what we used so far
       tepe    the CVD candle's high below the previous CVD candle's high, as CVD candles are drawn (ExoCharts): high = the highest of the
               previous close and every 5m close inside the candle (on 5m: the previous close and its own close)
     for both exchanges; prices and tops are Bybit's. Mirrored for bottoms (CVD lows).

  .\venv\Scripts\python.exe -m signals.divergence.cvd_check     -> signals/reports/cvd-kontrol.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.trades import COLUMNS  # noqa: F401  (the 5m file layout)
from signals.divergence.div_frames import LOOK, TOPS, moments
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag
from signals.divergence.turns import RAW_DIR, load

REPORT = Path(__file__).resolve().parents[1] / "reports" / "cvd-kontrol.md"


def binance_5m() -> pd.DataFrame:
    b = pd.read_csv(RAW_DIR / "binance_perp" / "BTCUSDT" / "5m.csv", parse_dates=["open_time"]).set_index("open_time")
    b["delta"] = 2 * b["buy_quote_volume"] - b["quote_volume"]
    return b


def cvd_paths(five_delta: pd.Series, F: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(close, high, low) of the CVD per candle of F, from 5m deltas (the CVD starts at 0 at the first 5m bar)."""
    cv = five_delta.fillna(0).cumsum()
    k = F.index.searchsorted(cv.index, side="right") - 1
    ok = k >= 0
    s = pd.Series(cv.to_numpy()[ok]).groupby(k[ok])
    close = np.full(len(F), np.nan)
    hi, lo = close.copy(), close.copy()
    close[s.last().index] = s.last().to_numpy()
    hi[s.max().index] = s.max().to_numpy()
    lo[s.min().index] = s.min().to_numpy()
    prev = np.r_[np.nan, close[:-1]]
    return close, np.fmax(hi, prev), np.fmin(lo, prev)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(TOPS) | set(LOOK)}
    by5 = frames["5m"]
    bn = binance_5m()
    lines = ["# CVD kontrolü (BTC, 27.11.2023 – 27.11.2026)", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]

    # 1 + 2
    j = by5.join(bn[["delta", "close"]], rsuffix="_bn", how="inner")
    lines += ["## 1–2. Taraf ve iki borsa", "", f"Ortak 5m mum: {len(j):,}. Binance'te olmayan Bybit mumu: {len(by5) - len(j)}.", "",
              "| Dilim | Bybit: delta ~ fiyat değişimi (korelasyon) | Binance: delta ~ fiyat değişimi | Bybit ~ Binance delta (korelasyon) | aynı işaret |",
              "|---|---|---|---|---|"]
    for f in ("5m", "15m", "30m", "1h", "4h", "1d"):
        g = j.resample({"5m": "5min", "15m": "15min", "30m": "30min", "1h": "1h", "4h": "4h", "1d": "1D"}[f])
        a = pd.DataFrame({"d_by": g["delta"].sum(), "d_bn": g["delta_bn"].sum(), "r_by": g["close"].last().diff(),
                          "r_bn": g["close_bn"].last().diff()}).dropna()
        lines.append(f"| {f} | {a.d_by.corr(a.r_by):.2f} | {a.d_bn.corr(a.r_bn):.2f} | {a.d_by.corr(a.d_bn):.2f} | %{100 * (np.sign(a.d_by) == np.sign(a.d_bn)).mean():.0f} |")
    lines.append("")
    print("  1-2 tamam", flush=True)

    # 3: CVD series per frame and exchange
    cvd = {}
    for f in LOOK:
        F = frames[f]
        cvd[(f, "Bybit")] = cvd_paths(by5["delta"], F)
        cvd[(f, "Binance")] = cvd_paths(bn["delta"].reindex(by5.index), F)
    variants = [("Bybit", "close"), ("Binance", "close"), ("Bybit", "tepe"), ("Binance", "tepe")]
    flags = {}
    for f in LOOK:
        F = frames[f]
        h, l = F["high"].to_numpy(), F["low"].to_numpy()
        for side in (SHORT, LONG):
            new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]
            r = F["rsi"].to_numpy()
            flags[(f, side, "RSI")] = new & ((np.r_[np.nan, np.diff(r)] < 0) if side == SHORT else (np.r_[np.nan, np.diff(r)] > 0))
            for ex, how in variants:
                c, hi, lo = cvd[(f, ex)]
                v = c if how == "close" else (hi if side == SHORT else lo)
                d = np.r_[np.nan, np.diff(v)]
                flags[(f, side, f"{ex} {how}")] = new & ((d < 0) if side == SHORT else (d > 0))
    names = ["RSI"] + [f"{ex} {how}" for ex, how in variants]
    for side, name, word in ((SHORT, "N.U", "tepeler"), (LONG, "P.U", "dipler")):
        t_all, r_all = {k: [] for k in names}, {k: [] for k in names}
        both_t = {k: [] for k in names[1:]}
        both_r = {k: [] for k in names[1:]}
        for T in TOPS:
            F = frames[T]
            h, l = F["high"].to_numpy(), F["low"].to_numpy()
            turns = np.array([i for i, k in zigzag(h, l, TURN[T]) if (k == 1) == (side == SHORT)], dtype=int)
            new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
            ref = np.setdiff1d(new, turns)
            mom = moments(F, by5, side == SHORT)
            for store, both, cand in ((t_all, both_t, turns), (r_all, both_r, ref)):
                pos = mom[cand]
                tm = by5.index[pos[pos >= 0]]
                per = {}
                for f in LOOK:
                    D = frames[f]
                    c = D.index.searchsorted(tm, side="right") - 1
                    ok = c >= 1
                    for k in names:
                        v = np.zeros(len(tm), dtype=bool)
                        v[ok] = flags[(f, side, k)][c[ok]]
                        per[(f, k)] = v
                for k in names:
                    store[k].append(np.stack([per[(f, k)] for f in LOOK], axis=1))
                for k in names[1:]:
                    both[k].append(np.stack([per[(f, k)] & per[(f, "RSI")] for f in LOOK], axis=1))
        t = {k: np.concatenate(v) for k, v in t_all.items()}
        rr = {k: np.concatenate(v) for k, v in r_all.items()}
        bt = {k: np.concatenate(v) for k, v in both_t.items()}
        br = {k: np.concatenate(v) for k, v in both_r.items()}
        lines += [f"## 3. {name}: bütün {word} (1h … 1w, {len(t['RSI'])}), yalnız 1. kural", "",
                  "Hücre: tepelerde % (referans %) · kat = tepedeki / referanstaki.", "",
                  "| Dilim | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
        for n_f, f in enumerate(LOOK + ("herhangi biri",)):
            cells = []
            for k in names:
                a = t[k][:, n_f] if n_f < len(LOOK) else t[k].any(axis=1)
                b = rr[k][:, n_f] if n_f < len(LOOK) else rr[k].any(axis=1)
                cells.append(f"%{100 * a.mean():.0f} (%{100 * b.mean():.0f}) · {a.mean() / b.mean():.2f}")
            lines.append(f"| {f} | " + " | ".join(cells) + " |")
        lines += ["", f"### {name}: RSI ve CVD aynı dilimde", "", "| Dilim | " + " | ".join(names[1:]) + " |", "|---|" + "---|" * (len(names) - 1)]
        for n_f, f in enumerate(LOOK + ("herhangi biri",)):
            cells = []
            for k in names[1:]:
                a = bt[k][:, n_f] if n_f < len(LOOK) else bt[k].any(axis=1)
                b = br[k][:, n_f] if n_f < len(LOOK) else br[k].any(axis=1)
                cells.append(f"%{100 * a.mean():.0f} (%{100 * b.mean():.0f}) · {a.mean() / b.mean():.2f}")
            lines.append(f"| {f} | " + " | ".join(cells) + " |")
        lines.append("")
        print("  3", name, flush=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
