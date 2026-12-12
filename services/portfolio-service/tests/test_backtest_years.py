"""The stored rehearsals (GET /api/portfolio/market/backtest?years=1|3): the last year and the last three years, each trade id naming its file."""

import pytest

from services import backtest

ME = {"X-User-Id": "u1"}


def test_a_trade_id_names_its_rehearsal():
    assert backtest.split_id("year-12") == (1, 12)
    assert backtest.split_id("year3-0") == (3, 0)
    assert backtest.split_id("year-") is None
    assert backtest.split_id("year3-x") is None
    assert backtest.split_id("7") is None


def test_only_one_and_three_years_exist(client):
    assert client.get("/api/portfolio/market/backtest?years=2", headers=ME).status_code == 400


@pytest.mark.parametrize("years, prefix", [(1, "year-"), (3, "year3-")])
def test_each_rehearsal_and_its_trades(client, years, prefix):
    if not backtest.FILES[years].exists():
        pytest.skip("rehearsal not stored")
    body = client.get(f"/api/portfolio/market/backtest?years={years}", headers=ME).json()
    assert body["success"] is True
    trades = body["data"]["trades"]
    assert trades and all(t["id"].startswith(prefix) for t in trades)
    detail = client.get(f"/api/portfolio/market/backtest/{trades[0]['id']}", headers=ME)
    assert detail.status_code == 200 and detail.json()["data"]["id"] == trades[0]["id"]


def test_three_years_cover_more_than_one(client):
    if not all(f.exists() for f in backtest.FILES.values()):
        pytest.skip("rehearsals not stored")
    one = client.get("/api/portfolio/market/backtest?years=1", headers=ME).json()["data"]
    three = client.get("/api/portfolio/market/backtest?years=3", headers=ME).json()["data"]
    assert three["from"] < one["from"] and len(three["trades"]) > len(one["trades"])


def test_an_unknown_rehearsed_trade_is_404(client):
    assert client.get("/api/portfolio/market/backtest/year3-999999", headers=ME).status_code == 404
    assert client.get("/api/portfolio/market/backtest/other-1", headers=ME).status_code == 404


def test_the_account_by_iq_starts_with_the_live_accounts_iq(client):
    if not backtest.FILES[1].exists():
        pytest.skip("rehearsal not stored")
    rows = client.get("/api/portfolio/market/backtest?years=1", headers=ME).json()["data"]["byIq"]
    assert rows[0]["iq"] == 50 and rows[0]["riskPercent"] == 2.0
    assert [r["iq"] for r in rows] == sorted(r["iq"] for r in rows)
