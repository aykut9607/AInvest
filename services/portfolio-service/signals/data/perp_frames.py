r"""The 13 timeframes of the three pairs (Aykut, 27 Nov 2026), built from the 5m perp bars with the aggressor split (signals/data/trades.py):
OHLC, volume, buy / sell volume, delta, CVD and RSI (14, Wilder) on every frame.

  .\venv\Scripts\python.exe -m signals.data.perp_frames [BTC XAU TSLA]   -> data/raw/frames/<pair>/<frame>.csv

Pairs and their CVD source (the venue with the volume; CVD is venue specific):
  BTC  = Bybit BTCUSD inverse perpetual (Aykut: the USD contract, not USDT)
  XAU  = OKX XAU-USDT-SWAP (XAUT-USDT-SWAP until 15 Jan 2026): the longest liquid gold perp with a per-trade aggressor archive, from
         9 Apr 2025 (Aykut, 28 Nov 2026; Binance XAUUSDT only from 11 Dec 2025, kept for the cross-venue CVD check)
  TSLA = Binance TSLAUSDT perpetual (8x Bybit), from 28 Jan 2026: the longest correct TSLA CVD there is for free (Aykut: keep it)
  BTCBN = Binance BTCUSDT USD-M perpetual (data.binance.vision 5m klines, taker-buy volume = the aggressor buys). Its delta follows the
         price far closer than Bybit BTCUSD's (5m correlation 0.70 against 0.43; signals/reports/cvd-kontrol.md): the CVD source for BTC
         from 29 Nov 2026 (Aykut).
Frames start at 00:00 UTC (45m: 32 bars a day), the week on Monday, the month on the 1st. A bar is kept only when all of its 5m bars that
traded are inside it; the last, still forming bar of each frame is dropped. Delta and CVD are in USD (quote volume), so BTCUSD's USD contracts
and the USDT pairs read the same way.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.download import RAW_DIR

PAIRS = {"BTC": ("bybit_perp", "BTCUSD"), "XAU": ("okx_perp", "XAU-USDT-SWAP"), "TSLA": ("binance_perp", "TSLAUSDT"),
         "BTCBN": ("binance_perp", "BTCUSDT")}
FRAMES = ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w", "1M")
RULE = {"5m": "5min", "15m": "15min", "30m": "30min", "45m": "45min", "1h": "1h", "2h": "2h", "4h": "4h", "6h": "6h", "8h": "8h", "12h": "12h",
        "1d": "1D", "3d": "3D", "1w": "W-MON", "1M": "MS"}
RSI_LENGTH = 14


def rsi(close: pd.Series, length: int = RSI_LENGTH) -> pd.Series:
    """Wilder's RSI (TradingView ta.rsi): the first value after `length` changes, then RMA smoothing."""
    change = close.diff()
    up, down = change.clip(lower=0), -change.clip(upper=0)
    avg_up = up.ewm(alpha=1 / length, adjust=False, min_periods=length).mean()
    avg_down = down.ewm(alpha=1 / length, adjust=False, min_periods=length).mean()
    out = 100 - 100 / (1 + avg_up / avg_down)
    return out.where(avg_down != 0, 100.0)


VOLUMES = ["volume", "buy_volume", "sell_volume", "quote_volume", "buy_quote_volume", "trades"]


def as_exchange_candles(df: pd.DataFrame, open_is_previous_close: bool) -> pd.DataFrame:
    """The 5m bars as the exchange (and TradingView) draws them, checked against each exchange's own candles on 28 Nov 2026:
    - a 5 minutes without a trade is a flat candle at the last price with zero volume (Bybit, OKX and Binance all show one);
    - Bybit: a candle opens at the previous candle's close and its high / low include that open (OKX, Binance: the first trade)."""
    df = df.reindex(pd.date_range(df.index[0], df.index[-1], freq="5min", name=df.index.name))
    empty = df["close"].isna()
    df["close"] = df["close"].ffill()
    for c in ("open", "high", "low"):
        df[c] = df[c].where(~empty, df["close"])
    df[VOLUMES] = df[VOLUMES].fillna(0)
    if open_is_previous_close:
        df["open"] = df["close"].shift(1).fillna(df["open"])
        df["high"] = df[["high", "open"]].max(axis=1)
        df["low"] = df[["low", "open"]].min(axis=1)
    return df


def load_5m(pair: str) -> pd.DataFrame:
    source, symbol = PAIRS[pair]
    df = pd.read_csv(RAW_DIR / source / symbol / "5m.csv", parse_dates=["open_time"]).set_index("open_time").sort_index()
    return as_exchange_candles(df[~df.index.duplicated()], open_is_previous_close=source == "bybit_perp")


def bar_ends(starts: pd.DatetimeIndex, name: str) -> pd.DatetimeIndex:
    """When each bar of the frame closes (the next bar's open)."""
    if name == "1M":
        return starts + pd.offsets.MonthBegin(1)
    if name == "1w":
        return starts + pd.Timedelta("7D")
    return starts + pd.Timedelta(RULE[name])


def frame(bars: pd.DataFrame, name: str) -> pd.DataFrame:
    """One timeframe from the 5m bars; the CVD starts at 0 on the first bar of the data."""
    if name == "5m":
        out = bars.copy()
    else:
        if name == "1w":
            g = bars.resample("W-MON", label="left", closed="left")
        elif name == "1M":
            g = bars.resample("MS")
        elif name == "45m":
            g = bars.resample("45min", origin="start_day")
        elif name == "3d":
            # counted from 1 Jan 1970, so the 3-day bars do not depend on where the data starts; "72h", because pandas 3 ignores the
            # origin of a "3D" rule on a time-zone aware index
            g = bars.resample("72h", origin="epoch")
        else:
            g = bars.resample(RULE[name])
        out = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last(),
                            "volume": g["volume"].sum(), "buy_volume": g["buy_volume"].sum(), "sell_volume": g["sell_volume"].sum(),
                            "quote_volume": g["quote_volume"].sum(), "buy_quote_volume": g["buy_quote_volume"].sum(), "trades": g["trades"].sum()})
        out = out.dropna(subset=["open"])
        ends = bar_ends(out.index, name)
        out = out[ends <= bars.index[-1] + pd.Timedelta("5min")]          # a bar still forming at the end of the data is dropped
        if len(out) and bars.index[0] > out.index[0]:
            out = out.iloc[1:]          # the first bar started before the data: it is not whole either
    out["delta"] = 2 * out["buy_quote_volume"] - out["quote_volume"]          # USD: aggressive buys minus aggressive sells
    out["cvd"] = out["delta"].cumsum()
    out["rsi"] = rsi(out["close"])
    return out


def build(pair: str) -> dict[str, pd.DataFrame]:
    bars = load_5m(pair)
    return {f: frame(bars, f) for f in FRAMES}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    for pair in [p for p in sys.argv[1:] if p in PAIRS] or list(PAIRS):
        try:
            frames = build(pair)
        except FileNotFoundError as error:
            print(pair, "veri yok:", error)
            continue
        folder = RAW_DIR / "frames" / pair
        folder.mkdir(parents=True, exist_ok=True)
        print(f"== {pair} ({' '.join(PAIRS[pair])})")
        for f, df in frames.items():
            df.to_csv(folder / f"{f}.csv")
            n_rsi = int(df["rsi"].notna().sum())
            print(f"  {f:4s} {len(df):7d} mum  {df.index[0]:%Y-%m-%d} .. {df.index[-1]:%Y-%m-%d %H:%M}  RSI olan {n_rsi:7d}"
                  + ("  (RSI için çok kısa)" if n_rsi < 30 else ""))


if __name__ == "__main__":
    main()
