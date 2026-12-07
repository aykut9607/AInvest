r"""Bybit open interest, 5 minutes, from Bybit's public API (GET /v5/market/open-interest), for the trap study (Aykut, 6 Dec 2026):
BTCUSDT (linear perp, in BTC) and BTCUSD (inverse perp, "BTCUSD.P" on the charts, in USD contracts: one contract = 1 USD). The API keeps
the history from the contract's launch; the research data starts 2023-11-27, so the download starts 2023-11-20. Each request asks for one
window of 200 points (1,000 minutes) between startTime and endTime. Incremental: an existing file is continued from its last row.

  data/raw/bybit_perp/BTCUSDT_oi_5m.csv      time (UTC, the snapshot's timestamp), open_interest_btc
  data/raw/bybit_perp/BTCUSD_oi_5m.csv       time, open_interest_usd

  .\venv\Scripts\python.exe -m signals.data.bybit_oi [BTCUSDT | BTCUSD]
"""

from __future__ import annotations

import json
import sys
import time

import pandas as pd

from signals.data.trades import RAW_DIR, fetch

URL = "https://api.bybit.com/v5/market/open-interest?category={}&symbol={}&intervalTime=5min&limit=200&startTime={}&endTime={}"
SYMBOLS = {"BTCUSDT": ("linear", "open_interest_btc"), "BTCUSD": ("inverse", "open_interest_usd")}
FIRST = pd.Timestamp("2023-11-20", tz="UTC")
STEP_MS = 200 * 300_000


def target(symbol: str):
    return RAW_DIR / "bybit_perp" / f"{symbol}_oi_5m.csv"


def parse(payload: bytes) -> list[tuple[pd.Timestamp, float]]:
    data = json.loads(payload)
    if data.get("retCode") != 0:
        raise RuntimeError(f"Bybit: {data.get('retMsg')}")
    return [(pd.Timestamp(int(x["timestamp"]), unit="ms", tz="UTC"), float(x["openInterest"])) for x in data["result"]["list"]]


def load(symbol: str = "BTCUSDT") -> pd.Series:
    df = pd.read_csv(target(symbol), parse_dates=["time"])
    return pd.Series(df[SYMBOLS[symbol][1]].to_numpy(), index=pd.DatetimeIndex(df.time)).sort_index()


def main(symbol: str = "BTCUSDT") -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    category, column = SYMBOLS[symbol]
    path = target(symbol)
    old = load(symbol) if path.exists() else pd.Series(dtype=float)
    start = int(((old.index[-1] + pd.Timedelta("5min")) if len(old) else FIRST).timestamp() * 1000)
    end = int((pd.Timestamp.now(tz="UTC").floor("5min") - pd.Timedelta("5min")).timestamp() * 1000)
    rows, n = [], 0
    while start <= end:
        stop = min(start + STEP_MS - 1, end)
        rows += parse(fetch(URL.format(category, symbol, start, stop)))
        start = stop + 1
        n += 1
        if n % 100 == 0:
            print(f"  {n} istek, son {rows[-1][0] if rows else '-'}", flush=True)
        time.sleep(0.12)
    new = pd.Series({t: v for t, v in rows}).sort_index()
    s = pd.concat([old, new])
    s = s[~s.index.duplicated(keep="last")].sort_index()
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"time": s.index, column: s.to_numpy()}).to_csv(path, index=False)
    gaps = int((s.index.to_series().diff().dt.total_seconds().div(300).sub(1).clip(lower=0)).sum())
    print(f"{path}: {len(s)} satır, {s.index[0]} .. {s.index[-1]}, eksik 5m: {gaps}, istek {n}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
