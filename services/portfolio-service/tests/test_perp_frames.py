"""The 13 frames from 5m perp bars: sums, boundaries, CVD and Wilder RSI (no files, synthetic bars)."""
import numpy as np
import pandas as pd
import pytest

from signals.data.perp_frames import FRAMES, as_exchange_candles, frame, rsi


def bars(days: int = 70) -> pd.DataFrame:
    idx = pd.date_range("2026-01-05", periods=days * 288, freq="5min", tz="UTC")          # a Monday
    rng = np.random.default_rng(1)
    close = 100 + np.cumsum(rng.normal(0, 0.1, len(idx)))
    vol = rng.uniform(1, 2, len(idx))
    buy = vol * rng.uniform(0.3, 0.7, len(idx))
    return pd.DataFrame({"open": close, "high": close + 0.05, "low": close - 0.05, "close": close, "volume": vol, "buy_volume": buy,
                         "sell_volume": vol - buy, "quote_volume": vol * close, "buy_quote_volume": buy * close, "trades": 3}, index=idx)


def test_frames_sum_the_5m_bars_and_keep_their_boundaries():
    b = bars()
    h4 = frame(b, "4h")
    assert h4.index[0] == pd.Timestamp("2026-01-05 00:00", tz="UTC") and (h4.index.hour % 4 == 0).all()
    first = b.loc["2026-01-05 00:00":"2026-01-05 03:55"]
    assert h4["volume"].iloc[0] == pytest.approx(first["volume"].sum())
    assert h4["high"].iloc[0] == pytest.approx(first["high"].max()) and h4["close"].iloc[0] == pytest.approx(first["close"].iloc[-1])
    assert (frame(b, "8h").index.hour % 8 == 0).all()
    assert len(frame(b, "45m").loc["2026-01-06"]) == 32          # 24 h / 45 min
    assert (frame(b, "1w").index.day_of_week == 0).all() and (frame(b, "1M").index.day == 1).all()


def test_cvd_is_the_running_sum_of_aggressive_buys_minus_sells():
    b = bars(3)
    h1 = frame(b, "1h")
    delta = 2 * b["buy_quote_volume"] - b["quote_volume"]
    assert h1["cvd"].iloc[-1] == pytest.approx(delta.loc[: h1.index[-1] + pd.Timedelta("55min")].sum())


def test_the_last_still_forming_bar_is_dropped():
    b = bars(3).iloc[:-10]          # the last hour is not complete
    assert frame(b, "1h").index[-1] < b.index[-1].floor("1h")


def test_a_whole_last_bar_is_kept():
    b = bars(3)          # ends at 23:55 of the third day: the last day is complete
    assert frame(b, "1d").index[-1] == pd.Timestamp("2026-01-07", tz="UTC")
    assert frame(b, "1h").index[-1] == pd.Timestamp("2026-01-07 23:00", tz="UTC")


def test_wilder_rsi_matches_known_values():
    up = pd.Series(np.arange(30, dtype=float))
    assert rsi(up).iloc[-1] == 100.0 and rsi(up).iloc[:14].isna().all()
    flat_down = pd.Series(np.r_[np.ones(15), 0.0] * 10)
    assert rsi(flat_down).iloc[-1] == pytest.approx(0.0)


def test_a_minute_without_trades_is_a_flat_zero_volume_candle_and_bybit_opens_at_the_previous_close():
    b = bars(1).drop(pd.Timestamp("2026-01-05 01:00", tz="UTC"))
    filled = as_exchange_candles(b.copy(), open_is_previous_close=False)
    gap = filled.loc["2026-01-05 01:00"]
    prev = filled.loc["2026-01-05 00:55"]
    assert len(filled) == 288 and gap["volume"] == 0 and gap["trades"] == 0
    assert gap["open"] == gap["high"] == gap["low"] == gap["close"] == prev["close"]
    bybit = as_exchange_candles(b.copy(), open_is_previous_close=True)
    assert (bybit["open"].iloc[1:].to_numpy() == bybit["close"].iloc[:-1].to_numpy()).all()
    assert (bybit["high"] >= bybit[["open", "close"]].max(axis=1)).all() and (bybit["low"] <= bybit[["open", "close"]].min(axis=1)).all()


def test_all_thirteen_frames():
    assert FRAMES == ("5m", "15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w", "1M")
    b = bars(20)
    d3 = frame(b, "3d")
    assert ((d3.index - pd.Timestamp("1970-01-01", tz="UTC")).days % 3 == 0).all()
    assert d3["volume"].iloc[0] == pytest.approx(b.loc[d3.index[0]: d3.index[0] + pd.Timedelta("3D") - pd.Timedelta("5min"), "volume"].sum())
