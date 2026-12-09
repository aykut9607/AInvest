"""GET /ai/explain-alerts (the Notification Service's alerts, phrased by the coach) and the assistant's exchange rates
(the Market Data Service through the gateway)."""

import pytest
from fastapi.testclient import TestClient

from api.deps import get_chat_model, get_user_data
from main import app
from services.alert_explainer import NO_ALERTS, NO_PROFILE, UNAVAILABLE, explain_alerts, fact_lines
from services.assistant import ask, currencies_in, keyword_intents
from tests.conftest import (
    BALANCED_PROFILE,
    EUR_TRY,
    LATEST_IQ,
    PAYMENT_ALERT,
    SHORTFALL_ALERT,
    USD_TRY,
    FakeModel,
    FakeUserData,
    alerts_summary,
)


# --- explain-alerts ---------------------------------------------------------------------------------------------------
def _user(*alerts, **kwargs) -> FakeUserData:
    return FakeUserData(profile=BALANCED_PROFILE, notification_alerts=alerts_summary(*alerts), **kwargs)


def test_fact_lines_are_labelled_and_formatted_by_code():
    lines = fact_lines(SHORTFALL_ALERT)
    assert lines[0] == "Uyarı: Nakit yetmeme riski (önem: kritik)"
    assert "- Eksik kalan tutar: 4.612,9 TL" in lines and "- Tarih: 15 Aralık 2026" in lines
    assert "- Harcamalar planın üstünde: evet" in lines and "- Kalan gün: 8" in lines
    # free text of the alert (the payment label, categories) and unlabelled facts never reach the model
    assert not any("Kira" in line or "RENT" in line or "PAYMENT" in line for line in lines)


def test_alerts_are_explained_with_numbers_from_the_facts():
    model = FakeModel("En acil konu 15 Aralık 2026 tarihindeki ödemen: 4.612,9 TL eksik kalıyor. "
                      "Harcamalarını planına çekmeye çalış.")
    response = explain_alerts(_user(PAYMENT_ALERT, SHORTFALL_ALERT), model)
    assert not response.fallback_used and response.model == "fake-model" and response.alert_count == 2
    assert response.persona == "coach" and response.numbers_verified
    _, user = model.calls[0]
    # the critical alert comes first in the data block
    assert user.index("Nakit yetmeme riski") < user.index("Yaklaşan ödeme")
    assert "Uyarı sayısı: 2" in user


def test_an_invented_number_falls_back_to_the_alerts_own_sentences():
    response = explain_alerts(_user(PAYMENT_ALERT, SHORTFALL_ALERT), FakeModel("Ayda 5.000 TL açık veriyorsun."))
    assert response.fallback_reason == "UNVERIFIED_NUMBERS" and response.alert_count == 2
    assert response.explanation.startswith("Şu an 2 uyarın var. Bu tempoyla ödeme riskte: Kira: Son 30 günde")
    assert "Yaklaşan ödeme: Elektrik: 3 gün sonra (10 Aralık) Elektrik ödemen var: 900 TL." in response.explanation


def test_no_alerts_is_a_short_deterministic_sentence():
    model = FakeModel("x")
    response = explain_alerts(_user(), model)
    assert response.alert_count == 0 and response.explanation == NO_ALERTS
    assert response.fallback_reason == "NO_DATA" and model.calls == []


def test_no_profile_in_the_notification_service():
    response = explain_alerts(FakeUserData(), FakeModel("x"))
    assert response.explanation == NO_PROFILE and response.alert_count == 0


def test_notification_service_down_is_a_deterministic_answer_not_an_error():
    model = FakeModel("x")
    response = explain_alerts(_user(SHORTFALL_ALERT, notification_down=True), model)
    assert response.explanation == UNAVAILABLE and response.fallback_reason == "DATA_UNAVAILABLE"
    assert response.alert_count == 0 and model.calls == []


def test_explain_alerts_endpoint_shape():
    model = FakeModel("Elektrik ödemen 10 Aralık 2026 tarihinde; 900 TL. Nakdin bu ödemeyi karşılıyor.")
    app.dependency_overrides[get_chat_model] = lambda: model
    app.dependency_overrides[get_user_data] = lambda: _user(PAYMENT_ALERT)
    try:
        body = TestClient(app).get("/ai/explain-alerts").json()
    finally:
        app.dependency_overrides.clear()
    assert set(body) == {"explanation", "disclaimer", "persona", "model", "numbersVerified", "fallbackUsed",
                         "fallbackReason", "alertCount"}
    assert body["persona"] == "coach" and body["alertCount"] == 1 and body["fallbackUsed"] is False


def test_assistant_warnings_include_the_notification_alerts():
    data = _user(SHORTFALL_ALERT, latest_iq=LATEST_IQ)
    response = ask("Kiramı ödeyebilir miyim, bir risk var mı?", "router", data, None, None)
    assert "4.613 TL eksik kalıyor" in response.answer          # the Notification Service's own sentence
    assert "Acil durum fonun" in response.answer                # and the IQ alert of this service


def test_assistant_warnings_without_the_notification_service():
    data = _user(SHORTFALL_ALERT, notification_down=True)
    response = ask("Bir risk var mı?", "router", data, None, None)
    assert response.fallback_reason == "LLM_UNAVAILABLE" and "Acil durum fonun" in response.answer


# --- exchange rates ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("question, intent", [
    ("Dolar kaç?", "FX_RATE"),
    ("Euro ne kadar oldu?", "FX_RATE"),
    ("Dolar kuru ne?", "FX_RATE"),
    ("Kur ne kadar?", "FX_RATE"),
    ("BTC kaç dolar?", "MARKET_PRICE"),
    ("Altın kaç TL oldu?", "MARKET_PRICE"),
])
def test_fx_keywords(question, intent):
    assert intent in keyword_intents(question)
    if intent == "MARKET_PRICE":
        assert "FX_RATE" not in keyword_intents(question)


def test_the_currency_comes_from_the_question():
    assert currencies_in("Dolar kaç?") == ["USD"]
    assert currencies_in("Euro ne kadar?") == ["EUR"]
    assert currencies_in("Dolar ve euro kaç?") == ["USD", "EUR"]
    assert currencies_in("Kur ne kadar?") == ["USD"]


def test_dollar_rate_from_the_market_data_service():
    data = FakeUserData(fx_rates={"USD": USD_TRY})
    model = FakeModel("1 dolar şu an 34,2512 TL.", intents=["FX_RATE"])
    response = ask("Dolar kaç?", "router", data, model, None)
    assert not response.fallback_used and response.intents == ["FX_RATE"]
    assert data.fx_calls == [("USD", "TRY")]
    _, user = model.calls[0]
    assert "Döviz kuru: 1 dolar = 34,2512 TL (kurun yayımlandığı gün: 4 Aralık 2026)" in user


def test_a_rounded_rate_is_a_computation_and_falls_back_to_the_data():
    data = FakeUserData(fx_rates={"EUR": EUR_TRY})
    response = ask("Euro ne kadar?", "router", data, FakeModel("1 euro 36,5 TL.", intents=["FX_RATE"]), None)
    assert response.fallback_reason == "UNVERIFIED_NUMBERS"
    assert "1 euro = 36,1 TL" in response.answer


@pytest.mark.parametrize("mode", ["router", "tools"])
def test_no_rate_says_so(mode):
    model = FakeModel("1 dolar 35 TL.", intents=["FX_RATE"], script=[
        {"content": "", "tool_calls": [{"function": {"name": "get_fx_rate", "arguments": {"currency": "USD"}}}]},
        {"content": "1 dolar 35 TL."}])
    response = ask("Dolar kaç?", mode, FakeUserData(), model if mode == "router" else None,
                   model if mode == "tools" else None)
    assert "Şu an kura ulaşamıyorum" in response.answer and "35" not in response.answer


def test_tools_mode_reads_the_rate_with_its_own_tool():
    model = FakeModel(script=[
        {"content": "", "tool_calls": [{"function": {"name": "get_fx_rate", "arguments": {"currency": "EUR"}}}]},
        {"content": "1 euro şu an 36,1 TL."}])
    data = FakeUserData(fx_rates={"EUR": EUR_TRY})
    response = ask("Euro kaç?", "tools", data, None, model)
    assert not response.fallback_used and response.intents == ["FX_RATE"] and data.fx_calls == [("EUR", "TRY")]


def test_crypto_is_still_declined_without_a_price(balanced_user):
    model = FakeModel("BTC 95.000 dolar.", intents=["MARKET_PRICE"])
    response = ask("BTC kaç dolar?", "router", balanced_user, model, None)
    assert response.fallback_reason == "UNSUPPORTED" and "dolar ve euro kurunu sorabilirsin" in response.answer
