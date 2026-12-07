r"""Divergence measurement, step 1 of signals/rules/DIVERGENCE_PLAN.md (Aykut, 28 Nov 2026): nothing is chosen by hand, the moves are measured.

  .\venv\Scripts\python.exe -m signals.divergence.measure      -> signals/reports/divergence-measure.json + .md

Divergence against the previous candle only (known at the candle's close, nothing after it is read):
  short (N.U): high > previous high and the indicator < the previous candle's      long (P.U): low < previous low and the indicator >
  CVD (in USD, perp aggressor side), RSI (14, Wilder), or both on the same candle.
Per signal, over the next 100 candles of the frame (entry = the divergent candle's close, the top = its high):
  - gap: how far the top is from the entry (%)
  - for each stop room r (% above the top): stopped or not, and the largest move from the entry before the stop (MFE, %);
    a candle that reaches the stop counts as stopped before its low (the cautious order)
  - SFP: how far above the top price went before the best point of the 100 candles (%), and in multiples of the gap
  - re-entry: how often the candle that hits the stop is itself a divergence of the same kind
Reference: every candle as a short (top = its high) and as a long, so the divergence can be read against "any candle".
Frames as in signals/data/perp_frames.py (BTC Bybit BTCUSD, XAU OKX, TSLA Binance).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from signals.data.download import RAW_DIR
from signals.data.perp_frames import FRAMES, PAIRS

WINDOW = 100
ROOMS = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0)          # % beyond the top
KINDS = ("CVD", "RSI", "RSI+CVD", "her mum")
SHORT, LONG = -1, 1
REPORT = Path(__file__).resolve().parents[1] / "reports" / "divergence-measure"


def divergences(df: pd.DataFrame, side: int, kind: str) -> np.ndarray:
    """Boolean per candle: the divergence of `kind` on `side`, against the previous candle."""
    h, l = df["high"].to_numpy(), df["low"].to_numpy()
    new = np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]]

    def weaker(col: str) -> np.ndarray:
        v = df[col].to_numpy()
        d = np.r_[np.nan, v[1:] - v[:-1]]
        return (d < 0) if side == SHORT else (d > 0)          # NaN compares False

    if kind == "CVD":
        return new & weaker("cvd")
    if kind == "RSI":
        return new & weaker("rsi")
    if kind == "RSI+CVD":
        return new & weaker("rsi") & weaker("cvd")
    if kind == "her mum":
        return np.r_[False, np.ones(len(df) - 1, dtype=bool)]
    raise ValueError(kind)


def measure(df: pd.DataFrame, at: np.ndarray, side: int) -> dict[str, np.ndarray]:
    """Moves after the candles `at` (indexes with a full 100-candle window after them)."""
    h, l, c = df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
    entry = c[at]
    extreme = h[at] if side == SHORT else l[at]
    wh, wl = sliding_window_view(h, WINDOW)[at + 1], sliding_window_view(l, WINDOW)[at + 1]
    if side == SHORT:
        beyond = (wh / extreme[:, None] - 1) * 100          # above the top
        fav = (1 - wl / entry[:, None]) * 100               # down from the entry
        gap = (extreme / entry - 1) * 100
    else:
        beyond = (1 - wl / extreme[:, None]) * 100
        fav = (wh / entry[:, None] - 1) * 100
        gap = (1 - extreme / entry) * 100
    best = fav.argmax(axis=1)
    run_beyond = np.maximum.accumulate(beyond, axis=1)
    sfp = np.maximum(run_beyond[np.arange(len(at)), best], 0)
    out = {"gap": gap, "mfe100": fav.max(axis=1), "sfp": sfp}
    run_fav = np.maximum.accumulate(fav, axis=1)
    for r in ROOMS:
        hit = beyond >= r
        stopped = hit.any(axis=1)
        k = np.where(stopped, hit.argmax(axis=1), WINDOW)
        before = np.where(k > 0, run_fav[np.arange(len(at)), np.maximum(k - 1, 0)], 0.0)
        out[f"stopped_{r}"] = stopped
        out[f"bar_{r}"] = k
        out[f"mfe_{r}"] = np.maximum(before, 0)
    return out


def measure_in_parts(df: pd.DataFrame, at: np.ndarray, side: int, part: int = 20_000) -> dict[str, np.ndarray]:
    """`measure` in slices: "every candle" on 5m is 300k signals x 100 candles, too much memory at once."""
    if len(at) <= part:
        return measure(df, at, side)
    pieces = [measure(df, at[i:i + part], side) for i in range(0, len(at), part)]
    return {k: np.concatenate([p[k] for p in pieces]) for k in pieces[0]}


def summary(m: dict[str, np.ndarray], again: np.ndarray, at: np.ndarray) -> dict:
    n = len(m["gap"])
    if n == 0:
        return {"n": 0}
    q = lambda v, p: round(float(np.percentile(v, p)), 3)          # noqa: E731
    gap_pos = np.where(m["gap"] > 0, m["gap"], np.nan)
    ratio = m["sfp"] / gap_pos
    out = {"n": n, "gap_p50": q(m["gap"], 50), "sfp_p50": q(m["sfp"], 50), "sfp_p75": q(m["sfp"], 75), "sfp_p90": q(m["sfp"], 90),
           "sfp_gap_x_p50": round(float(np.nanmedian(ratio)), 2) if np.isfinite(ratio).any() else None,
           "mfe100_p50": q(m["mfe100"], 50), "rooms": {}}
    for r in ROOMS:
        st, mfe, k = m[f"stopped_{r}"], m[f"mfe_{r}"], m[f"bar_{r}"]
        stop_bar = at[st] + 1 + k[st]
        re = float(again[stop_bar[stop_bar < len(again)]].mean()) if st.any() else 0.0
        out["rooms"][str(r)] = {"stop": round(float(st.mean()), 3), "mfe_p50": q(mfe, 50), "mfe_mean": round(float(mfe.mean()), 3),
                                **{f"reach_{t}": round(float((mfe >= t).mean()), 3) for t in (1, 2, 3, 4)}, "reentry": round(re, 3)}
    return out


def run(pairs=None) -> dict:
    result = {}
    for pair in pairs or PAIRS:
        for f in FRAMES:
            df = pd.read_csv(RAW_DIR / "frames" / pair / f"{f}.csv", parse_dates=["open_time"]).set_index("open_time")
            if len(df) <= WINDOW + 2:
                continue
            for side, side_name in ((SHORT, "short"), (LONG, "long")):
                for kind in KINDS:
                    flag = divergences(df, side, kind)
                    at = np.flatnonzero(flag[: len(df) - WINDOW])
                    result[f"{pair}|{f}|{kind}|{side_name}"] = summary(measure_in_parts(df, at, side), flag, at)
            print(f"  {pair} {f} bitti", flush=True)
    return result


def markdown(result: dict) -> str:
    rows = ["| Parite | Dilim | Tür | Yön | n | Tepe-kapanış % (medyan) | SFP % p50 / p75 / p90 | SFP / boşluk (kat) | 100 mumda en çok % (medyan) "
            "| Stop %0,5: stop oranı · stoptan önce en çok % medyan · ≥%2 | Stop %1 | Stop %2 | Stop %3 |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, s in result.items():
        pair, f, kind, side = key.split("|")
        if not s.get("n"):
            continue
        cell = lambda r: f"{s['rooms'][r]['stop']:.0%} · {s['rooms'][r]['mfe_p50']:.2f} · {s['rooms'][r]['reach_2']:.0%}"          # noqa: E731
        rows.append(f"| {pair} | {f} | {kind} | {side} | {s['n']} | {s['gap_p50']:.2f} | {s['sfp_p50']:.2f} / {s['sfp_p75']:.2f} / {s['sfp_p90']:.2f} "
                    f"| {s['sfp_gap_x_p50']} | {s['mfe100_p50']:.2f} | {cell('0.5')} | {cell('1.0')} | {cell('2.0')} | {cell('3.0')} |")
    return "\n".join(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    result = run([p for p in sys.argv[1:] if p in PAIRS] or None)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    REPORT.with_suffix(".md").write_text("# Uyumsuzluk ölçümü (adım 1: fib şartı yok)\n\n" + markdown(result) + "\n", encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
