"""Returns of the assets in Turkey, before and after inflation (GET /api/portfolio/market/tr-assets)."""

import json

import pytest

from research import tr_assets as research
from services import tr_assets

ME = {"X-User-Id": "u1"}


def test_the_cpi_index_chains_the_monthly_changes():
    index = research.cpi_index({"2025-01": {"monthly": 10.0}, "2025-02": {"monthly": 10.0}, "2025-03": {"monthly": -5.0}})
    assert index["2025-02"] / index["2025-01"] == pytest.approx(1.10)
    assert index["2025-03"] / index["2025-01"] == pytest.approx(1.10 * 0.95)


def test_lump_sum_and_monthly_saver_before_and_after_inflation():
    # price doubles every month for one year while prices rise 1 % a month
    months = [research._months_back("2025-12", k) for k in range(12, -1, -1)]
    prices = {m: 2.0 ** i for i, m in enumerate(months)}
    cpi = {m: 1.01 ** i for i, m in enumerate(months)}
    s = research.period_stats(prices, cpi, "2025-12", 1)
    assert s["lumpSum"]["nominal"] == pytest.approx(2.0 ** 12)
    assert s["lumpSum"]["real"] == pytest.approx(2.0 ** 12 / 1.01 ** 12)
    assert s["inflation"] == pytest.approx(1.01 ** 12)
    # 12 buys of 1 TL; the buy k months before the end grew 2^k
    assert s["monthly"]["nominal"] == pytest.approx(sum(2.0 ** k for k in range(1, 13)) / 12)


def test_a_series_too_short_for_the_period_has_no_result():
    assert research.period_stats({"2025-12": 1.0}, {"2025-12": 1.0}, "2025-12", 1) is None


def test_a_jump_beyond_three_times_in_a_month_stops_the_build():
    with pytest.raises(SystemExit):
        research._check_jumps({"X": {"2025-01": 1.0, "2025-02": 3.5}})


REPORT = {"asOf": "2026-11", "periods": [1, 20], "inflation": {"1": 1.3, "20": 30.0}, "sources": [],
          "assets": [{"key": "GOLD", "name": "Gram altın", "note": "", "since": "2005-01",
                      "periods": {"1": {"lumpSum": {"nominal": 1.6, "real": 1.6 / 1.3, "realYearly": 0.23}, "monthly": {"nominal": 1.2, "real": 1.1}, "inflation": 1.3},
                                  "20": {"lumpSum": {"nominal": 200, "real": 200 / 30, "realYearly": 0.1}, "monthly": {"nominal": 20, "real": 3}, "inflation": 30}}},
                     {"key": "USD", "name": "Dolar", "note": "", "since": "2005-01",
                      "periods": {"1": {"lumpSum": {"nominal": 1.2, "real": 1.2 / 1.3, "realYearly": -0.08}, "monthly": {"nominal": 1.1, "real": 0.95}, "inflation": 1.3},
                                  "20": {"lumpSum": {"nominal": 35, "real": 35 / 30, "realYearly": 0.01}, "monthly": {"nominal": 8, "real": 1.1}, "inflation": 30}}},
                     {"key": "BTC", "name": "Bitcoin (TL)", "note": "", "since": "2014-09",
                      "periods": {"1": {"lumpSum": {"nominal": 0.8, "real": 0.8 / 1.3, "realYearly": -0.38}, "monthly": {"nominal": 0.9, "real": 0.8}, "inflation": 1.3}, "20": None}}]}


def test_ranked_by_the_real_result_and_short_series_listed_apart():
    v = tr_assets.view(REPORT, 20)
    assert [r["key"] for r in v["lumpSum"]] == ["GOLD", "USD"]
    assert v["missing"] == [{"key": "BTC", "name": "Bitcoin (TL)", "since": "2014-09"}]
    assert v["basket"] is None


def test_the_equal_weight_basket_is_the_average_of_the_chosen_assets():
    v = tr_assets.view(REPORT, 1, ["GOLD", "BTC"])
    assert v["basket"]["assets"] == ["GOLD", "BTC"]
    assert v["basket"]["lumpSum"]["nominal"] == pytest.approx((1.6 + 0.8) / 2)
    assert v["basket"]["lumpSum"]["real"] == pytest.approx((1.6 + 0.8) / 2 / 1.3)
    assert v["basket"]["monthly"]["real"] == pytest.approx((1.1 + 0.8) / 2)


def test_the_endpoint(client):
    if not tr_assets.FILE.exists():
        pytest.skip("report not built")
    body = client.get("/api/portfolio/market/tr-assets?years=5&assets=gold,usd", headers=ME).json()
    assert body["success"] is True
    data = body["data"]
    assert data["years"] == 5 and data["basket"]["assets"] == ["GOLD", "USD"]
    reals = [r["real"] for r in data["lumpSum"]]
    assert reals == sorted(reals, reverse=True)
    assert client.get("/api/portfolio/market/tr-assets?years=7", headers=ME).status_code == 400


def test_the_committed_report_is_consistent():
    if not tr_assets.FILE.exists():
        pytest.skip("report not built")
    report = json.loads(tr_assets.FILE.read_text(encoding="utf-8"))
    for asset in report["assets"]:
        for years, s in asset["periods"].items():
            if s:
                assert s["lumpSum"]["real"] == pytest.approx(s["lumpSum"]["nominal"] / s["inflation"], rel=1e-3)
                assert s["inflation"] == pytest.approx(report["inflation"][years], rel=1e-3)
