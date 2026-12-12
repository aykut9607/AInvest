"""The news and fear research for the screen (GET /api/portfolio/market/research/news): numbers from the committed reports only."""

import json

from services import news_research

ME = {"X-User-Id": "u1"}
DAILY = json.loads(news_research.DAILY.read_text(encoding="utf-8"))
LONG = json.loads(news_research.LONG.read_text(encoding="utf-8"))


def _asset(study: dict, code: str) -> dict:
    return next(a for a in study["assets"] if a["asset"] == code)


def _zone(asset: dict, zone: str) -> dict:
    return next(r for r in asset["zones"] if r["zone"] == zone)


def test_the_endpoint_returns_the_study_in_the_envelope(client):
    response = client.get("/api/portfolio/market/research/news", headers=ME)
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True and body["message"] == "News research loaded."
    data = body["data"]
    assert [a["asset"] for a in data["assets"]] == ["BTC", "SPX"]
    for key in ("title", "summary", "method", "signal", "longTerm", "limits", "asOf"):
        assert data[key]
    assert data["asOf"] == max(r["last"] for r in DAILY["results"])


def test_the_numbers_are_the_reports_numbers():
    study = news_research.build(DAILY, LONG)
    results = {r["asset"]: r for r in DAILY["results"]}
    btc, spx = _asset(study, "BTC"), _asset(study, "SPX")
    s = results["BTC"]["thresholds"]["10"]["summary"]
    assert btc["zigzagPercent"] == 10.0 and spx["zigzagPercent"] == 3.0
    assert _zone(btc, "DIP")["newsScore"] == round(s["dip"]["net"], 3)
    assert _zone(btc, "DIP")["fearP"] == round(s["dip"]["fear_p"], 4)
    assert _zone(btc, "TOP")["newsScoreExPriceP"] == round(s["tepe"]["net_np_p"], 4)
    assert _zone(btc, "ALL")["fear"] == round(results["BTC"]["baseline_fear"], 1) and _zone(btc, "ALL")["fearP"] is None
    assert _zone(spx, "DIP")["fear"] == round(results["SPX"]["thresholds"]["3"]["summary"]["dip"]["fear"], 1)
    # only the tops and bottoms inside the news window, with their following move
    assert all(p["date"] >= btc["from"] for p in btc["pivots"])
    assert [h["horizonDays"] for h in btc["forward"]] == [3, 5, 10]
    assert btc["forward"][1]["newsCorrelation"] == round(results["BTC"]["forward"]["all_5"]["corr"], 3)


def test_the_text_is_turkish_and_carries_the_report_numbers():
    study = news_research.build(DAILY, LONG)
    assert "−0,49" in study["summary"] and "10,5" in study["summary"] and "27,5" in study["summary"]
    assert 2 <= study["summary"].count(". ") + 1 <= 4
    assert "p < 0,001" in " ".join(_asset(study, "SPX")["text"])
    assert study["signal"]["worked"] is False and study["signal"]["verdict"].startswith("Tutmadı")
    assert "+0,20" in study["signal"]["text"][0]
    assert any("4 ay" in line for line in study["limits"])


def test_no_advice_or_disclaimer_lines():
    study = json.dumps(news_research.build(DAILY, LONG), ensure_ascii=False).lower()
    assert "tavsiye" not in study and "örnek veri" not in study
    assert len(news_research.build(DAILY, LONG)["longTerm"]["statements"]) == len(LONG["statements"])


def test_without_the_long_report_the_daily_study_still_loads():
    study = news_research.build(DAILY, None)
    assert study["longTerm"] is None and study["sources"] == ["signals/reports/haber-tepe-dip.json"]


def test_no_report_is_404(client, monkeypatch, tmp_path):
    monkeypatch.setattr(news_research, "DAILY", tmp_path / "missing.json")
    response = client.get("/api/portfolio/market/research/news", headers=ME)
    assert response.status_code == 404


def test_turkish_number_format():
    assert news_research.num(-0.4855, sign=True) == "−0,49"
    assert news_research.num(0.525, sign=True) == "+0,53"
    assert news_research.num(12345.6, 1) == "12.345,6"
    assert news_research.pct(-11.14) == "−%11,1" and news_research.pct(-0.04) == "%0,0"
    assert news_research.p_text(0.0004) == "< 0,001" and news_research.p_text(0.0257) == "0,03"
