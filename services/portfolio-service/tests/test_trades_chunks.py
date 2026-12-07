"""Reading a day's Bybit trades in slices gives exactly the bars of reading it at once (no network, synthetic trades)."""
import io

import numpy as np
import pandas as pd
import pytest

from signals.data.trades import bybit_trades_to_bars, okx_trades_to_bars


def trades_csv(descending: bool) -> str:
    rng = np.random.default_rng(7)
    n = 5000
    ts = np.sort(1_700_000_000 + rng.uniform(0, 3 * 3600, n))
    ts[100:110] = ts[100]          # equal timestamps, some of them across a slice boundary
    ts[2995:3005] = ts[2995]
    price = 30000 + np.cumsum(rng.normal(0, 5, n))
    size = rng.integers(1, 5000, n).astype(float)          # inverse: USD contracts
    t = pd.DataFrame({"timestamp": ts, "symbol": "BTCUSD", "side": rng.choice(["Buy", "Sell"], n), "size": size, "price": price,
                      "tickDirection": "PlusTick", "trdMatchID": "x", "grossValue": 0, "homeNotional": size, "foreignNotional": size / price})
    if descending:
        t = t.iloc[::-1]
    return t.to_csv(index=False)


@pytest.mark.parametrize("descending", [False, True])
def test_slices_give_the_same_bars_as_one_read(descending):
    text = trades_csv(descending)
    whole = bybit_trades_to_bars(io.StringIO(text), inverse=True, chunksize=10**9)
    sliced = bybit_trades_to_bars(io.StringIO(text), inverse=True, chunksize=1000)
    pd.testing.assert_frame_equal(whole, sliced, check_exact=False, rtol=1e-12)
    buckets = (pd.read_csv(io.StringIO(text))["timestamp"] // 300).nunique()
    assert whole["trades"].sum() == 5000 and len(whole) == buckets          # one bar per 5 minutes that traded


def test_okx_contracts_become_coin_and_usd_and_the_taker_side_is_kept():
    trades = pd.DataFrame({"trade_id": [3, 1, 2], "side": ["sell", "buy", "buy"], "price": [2001.0, 2000.0, 2002.0],
                           "size": [500.0, 1000.0, 10.0], "created_time": [1_744_214_405_000, 1_744_214_402_000, 1_744_214_402_000]})
    bars = okx_trades_to_bars(trades, contract=0.001)
    assert len(bars) == 1
    b = bars.iloc[0]
    assert b["open"] == 2000.0 and b["close"] == 2001.0 and b["high"] == 2002.0          # same ms: trade id 1 before 2
    assert b["volume"] == pytest.approx(1.51) and b["buy_volume"] == pytest.approx(1.01)          # XAU
    assert b["quote_volume"] == pytest.approx(1.0 * 2000 + 0.01 * 2002 + 0.5 * 2001)
    assert b["buy_quote_volume"] == pytest.approx(1.0 * 2000 + 0.01 * 2002)


def test_inverse_contract_volume_is_in_usd():
    text = trades_csv(False)
    bars = bybit_trades_to_bars(io.StringIO(text), inverse=True)
    t = pd.read_csv(io.StringIO(text))
    assert bars["quote_volume"].sum() == pytest.approx(t["size"].sum())                  # USD contracts
    assert bars["volume"].sum() == pytest.approx(t["foreignNotional"].sum())             # BTC
    assert bars["buy_quote_volume"].sum() == pytest.approx(t.loc[t["side"] == "Buy", "size"].sum())
