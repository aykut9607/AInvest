"""Hyperliquid collector parsing (signals/data/hl_collect.py); no network."""

from signals.data import hl_collect as hl


def test_trade_rows_keep_btc_and_the_two_accounts():
    msg = {"channel": "trades", "data": [
        {"coin": "BTC", "side": "B", "px": "44000.5", "sz": "0.5", "time": 1796534374355, "tid": 7, "users": ["0xbuy", "0xsell"]},
        {"coin": "ETH", "side": "A", "px": "3000", "sz": "1", "time": 1796534374355, "tid": 8, "users": ["0xa", "0xb"]}]}
    assert hl.trade_rows(msg) == [[1796534374355, 44000.5, 0.5, "B", 7, "0xbuy", "0xsell"]]
    assert hl.trade_rows({"channel": "pong"}) == []


def test_ctx_row_finds_btc():
    payload = [{"universe": [{"name": "ETH"}, {"name": "BTC"}]},
               [{}, {"markPx": "44096.0", "oraclePx": "44093.3", "openInterest": "52222.6", "funding": "0.0000125", "premium": "0.00006",
                     "dayNtlVlm": "6946304332.6"}]]
    assert hl.ctx_row(payload, "t") == ["t", 44096.0, 44093.3, 52222.6, 0.0000125, 0.00006, 6946304332.6]


def test_position_row_with_and_without_btc():
    state = {"marginSummary": {"accountValue": "3417.2"}, "assetPositions": [{"type": "oneWay", "position": {
        "coin": "BTC", "szi": "-0.31784", "leverage": {"type": "cross", "value": 4}, "entryPx": "43938.9", "positionValue": "14015.47",
        "unrealizedPnl": "-49.9", "liquidationPx": "54180.04"}}]}
    assert hl.position_row(state, "0xu", "fill", "t") == ["t", "0xu", "fill", -0.31784, 43938.9, 14015.47, -49.9, 4, "cross", "54180.04", 3417.2]
    assert hl.position_row({"assetPositions": []}, "0xu", "poll", "t")[3] == 0.0


def test_flow_flags_an_account_once_per_window():
    f = hl.Flow()
    rows = [[0, 50000.0, 12.0, "B", 1, "0xwhale", "0xsmall"]]           # 600 k $ each side
    assert f.add(rows) == []
    assert sorted(f.add(rows)) == ["0xsmall", "0xwhale"]               # both crossed 1 M $
    assert f.add(rows) == []
