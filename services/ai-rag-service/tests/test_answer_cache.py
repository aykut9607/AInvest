"""Coach speed: Ollama keep_alive on the coach model only, and the cache of checked answers."""

import httpx
import pytest

from adapters import llm as llm_module
from adapters.llm import OllamaChatModel
from core.answer_cache import ANSWERS, AnswerCache, answer_key
from core.number_check import allowed_from
from services.checked import generate_checked
from tests.conftest import FakeModel


class CachingFake(FakeModel):
    """FakeModel that opts in to the cache, like OllamaChatModel built by get_chat_model."""

    answer_cache_seconds = 60


@pytest.fixture(autouse=True)
def empty_cache():
    ANSWERS.clear()
    yield
    ANSWERS.clear()


def run(model, user="Skor 55, nakit yedeği zayıf.", allowed=("55",)):
    return generate_checked(model, "sistem", user, allowed_from(*allowed), lambda: "şablon")


def test_a_checked_answer_is_reused_for_the_same_prompt():
    model = CachingFake(reply="Skorun 55; nakit yedeğin zayıf.")
    first, second = run(model), run(model)
    assert first.text == second.text == "Skorun 55; nakit yedeğin zayıf."
    assert second.model == "fake-model" and not second.fallback_used
    assert len(model.calls) == 1


def test_other_data_is_a_new_prompt():
    model = CachingFake(reply="Skorun 55.")
    run(model, user="Skor 55, nakit yedeği zayıf.")
    run(model, user="Skor 55, nakit yedeği güçlü.")
    assert len(model.calls) == 2


def test_a_template_answer_is_not_stored():
    down = CachingFake(error=True)
    assert run(down).fallback_reason == "LLM_UNAVAILABLE"
    up = CachingFake(reply="Skorun 55.")
    assert run(up).text == "Skorun 55."
    assert len(up.calls) == 1


def test_a_rejected_answer_is_not_stored():
    model = CachingFake(reply="Skorun 99.")  # 99 is not in the data
    assert run(model).fallback_reason == "UNVERIFIED_NUMBERS"
    assert run(model).fallback_reason == "UNVERIFIED_NUMBERS"
    assert len(model.calls) == 2


def test_models_without_the_opt_in_are_never_cached():
    model = FakeModel(reply="Skorun 55.")
    run(model), run(model)
    assert len(model.calls) == 2 and len(ANSWERS) == 0


def test_entries_expire_and_the_oldest_is_dropped_first():
    now = [0.0]
    cache = AnswerCache(max_entries=2, clock=lambda: now[0])
    cache.put("a", "A", 10)
    cache.put("b", "B", 10)
    cache.get("a")              # a is now the most recent
    cache.put("c", "C", 10)     # b is dropped
    assert (cache.get("a"), cache.get("b"), cache.get("c")) == ("A", None, "C")
    now[0] = 10.0
    assert cache.get("a") is None and len(cache) == 1
    cache.put("d", "D", 0)      # ttl 0 = not stored
    assert cache.get("d") is None


def test_key_separates_its_parts():
    assert answer_key("m", "ab", "c", None) != answer_key("m", "a", "bc", None)
    assert answer_key("m", "s", "u", 6) != answer_key("m", "s", "u", None)


def _captured_body(monkeypatch, model: OllamaChatModel) -> dict:
    sent = {}

    def fake_post(url, json, timeout):
        sent.update(json)
        return httpx.Response(200, json={"message": {"content": "ok"}}, request=httpx.Request("POST", url))

    monkeypatch.setattr(llm_module.httpx, "post", fake_post)
    model.chat("s", "u")
    return sent


def test_keep_alive_is_sent_only_when_set(monkeypatch):
    coach = OllamaChatModel("http://ollama", "gemma3:4b", 5, keep_alive="30m")
    assert _captured_body(monkeypatch, coach)["keep_alive"] == "30m"
    tools = OllamaChatModel("http://ollama", "llama3.1:8b", 5)
    assert "keep_alive" not in _captured_body(monkeypatch, tools)


def test_the_coach_model_gets_keep_alive_and_the_cache_the_tools_model_neither(monkeypatch):
    from api import deps
    from core.config import get_settings

    monkeypatch.setenv("LLM_ENABLED", "true")
    monkeypatch.setenv("LLM_KEEP_ALIVE", "30m")
    monkeypatch.setenv("ANSWER_CACHE_SECONDS", "600")
    get_settings.cache_clear()
    try:
        coach, tools = deps.get_chat_model(), deps.get_tools_model()
        assert coach._keep_alive == "30m" and coach.answer_cache_seconds == 600
        assert tools._keep_alive is None and tools.answer_cache_seconds == 0
    finally:
        get_settings.cache_clear()
