"""RAG (rag/): the indexer, the hybrid search and its fallbacks, with an in-memory store and a fake embedder.

The real pieces (Ollama's embedding model, PostgreSQL + pgvector) are covered by test_rag_integration.py, which runs
only with AINVEST_INTEGRATION_TESTS=1, and measured by scripts/rag_eval.py.
"""

import math

import pytest

from rag import retriever
from rag.embeddings import EmbeddingUnavailable, document_text, query_text
from rag.faq import FAQ, FaqEntry
from rag.indexer import document_key, documents, sync_index
from rag.retriever import SemanticSearch, fuse, keyword_ranking, search
from rag.store import Hit, StoredDocument, StoreUnavailable


class FakeEmbedder:
    """Deterministic vectors: one dimension per known word, so texts sharing words point the same way."""

    def __init__(self, model: str = "fake-embed", error: bool = False):
        self.model = model
        self.error = error
        self.document_calls: list[list[tuple[str, str]]] = []
        self.query_calls: list[str] = []
        self.vocabulary = ["fon", "acil", "birikim", "borç", "kira", "kur", "şifre", "portföy"]

    def _vector(self, text: str) -> list[float]:
        lowered = text.lower()
        return [1.0 if word in lowered else 0.0 for word in self.vocabulary] + [0.1]

    def embed_documents(self, docs: list[tuple[str, str]]) -> list[list[float]]:
        if self.error:
            raise EmbeddingUnavailable("connection refused")
        self.document_calls.append(docs)
        return [self._vector(title + " " + text) for title, text in docs]

    def embed_query(self, query: str) -> list[float]:
        if self.error:
            raise EmbeddingUnavailable("connection refused")
        self.query_calls.append(query)
        return self._vector(query)


class MemoryStore:
    """The VectorStore protocol over a dict, with exact cosine search (what HNSW approximates)."""

    def __init__(self, error: bool = False):
        self.rows: dict[str, tuple[StoredDocument, list[float], str]] = {}
        self.error = error
        self.schema_dimensions: int | None = None
        self.searches = 0

    def _check(self):
        if self.error:
            raise StoreUnavailable("connection refused")

    def ensure_schema(self, dimensions: int) -> None:
        self._check()
        self.schema_dimensions = dimensions

    def hashes(self) -> dict[str, str]:
        self._check()
        return {key: row[0].content_hash for key, row in self.rows.items()}

    def upsert(self, docs, vectors, model) -> None:
        self._check()
        for doc, vector in zip(docs, vectors, strict=True):
            self.rows[doc.key] = (doc, vector, model)

    def delete(self, keys) -> None:
        self._check()
        for key in keys:
            self.rows.pop(key, None)

    def search(self, vector, version, model, limit) -> list[Hit]:
        self._check()
        self.searches += 1

        def cosine(a, b):
            return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))

        hits = [Hit(key, cosine(vector, v)) for key, (doc, v, m) in self.rows.items()
                if version in doc.versions and m == model]
        return sorted(hits, key=lambda h: -h.similarity)[:limit]

    def count(self) -> int:
        return len(self.rows)


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture(autouse=True)
def no_semantic():
    """Every test starts with the vector side off, like the service with RAG_ENABLED=false."""
    retriever.configure(None)
    yield
    retriever.configure(None)


def entry(id_: str, question: str, answer: str, versions=("v2", "v3")) -> FaqEntry:
    return FaqEntry(id_, question, answer, (), versions)


# --- indexer ---------------------------------------------------------------------------------------------------------

def test_every_faq_entry_has_its_own_key():
    keys = [document_key(e) for e in FAQ]
    assert len(set(keys)) == len(keys)
    assert "how-calculated@v3" in keys and "privacy@v2+v3" in keys


def test_first_sync_embeds_everything_then_nothing_until_a_text_changes():
    store, embedder = MemoryStore(), FakeEmbedder()
    first = sync_index(store, embedder)
    assert (first.added, first.updated, first.removed, first.unchanged) == (len(FAQ), 0, 0, 0)
    assert store.count() == len(FAQ)

    again = sync_index(store, embedder)
    assert (again.added, again.updated, again.unchanged) == (0, 0, len(FAQ))
    assert len(embedder.document_calls) == 1  # nothing embedded the second time

    changed = (entry("privacy", "Verilerim nereye gidiyor?", "Yeni cevap."),) + tuple(
        e for e in FAQ if e.id != "privacy")
    report = sync_index(store, embedder, changed)
    assert (report.added, report.updated) == (0, 1)
    assert embedder.document_calls[-1] == [("Verilerim nereye gidiyor?", "Yeni cevap.")]


def test_a_removed_entry_leaves_the_table_and_a_new_model_re_embeds_all():
    store = MemoryStore()
    sync_index(store, FakeEmbedder())
    fewer = tuple(e for e in FAQ if e.id != "privacy")
    assert sync_index(store, FakeEmbedder(), fewer).removed == 1
    assert "privacy@v2+v3" not in store.rows

    report = sync_index(store, FakeEmbedder(model="other-embed"), fewer)
    assert report.updated == len(fewer)
    assert {row[2] for row in store.rows.values()} == {"other-embed"}


def test_two_entries_with_the_same_id_and_versions_are_refused():
    twice = (entry("a", "Soru?", "Cevap."), entry("a", "Başka soru?", "Başka cevap."))
    with pytest.raises(ValueError):
        sync_index(MemoryStore(), FakeEmbedder(), twice)


def test_the_hash_covers_the_text_and_the_model():
    one = documents("m1", (entry("a", "Soru?", "Cevap."),))[0]
    assert one == documents("m1", (entry("a", "Soru?", "Cevap."),))[0]
    assert one.content_hash != documents("m2", (entry("a", "Soru?", "Cevap."),))[0].content_hash
    assert one.content_hash != documents("m1", (entry("a", "Soru?", "Cevap!"),))[0].content_hash


def test_embeddinggemma_gets_its_task_prefixes_other_models_the_bare_text():
    assert query_text("embeddinggemma:latest", "kur?") == "task: search result | query: kur?"
    assert document_text("embeddinggemma", "Başlık", "Metin") == "title: Başlık | text: Metin"
    assert query_text("bge-m3", "kur?") == "kur?"


# --- search ----------------------------------------------------------------------------------------------------------

def test_without_rag_search_is_the_keyword_ranking():
    assert retriever.rag_state() == "off"
    assert search("Acil durum fonu nedir?")[0].id == "emergency-fund"
    assert search("zxcv qwer") == []


def test_fusion_rewards_an_entry_both_methods_found():
    a, b, c = (entry(x, x, x) for x in "abc")
    assert [e.id for e in fuse([[a, b], [b, c]], 3)] == ["b", "a", "c"]
    assert [e.id for e in fuse([[a], []], 3)] == ["a"]


def semantic_over_faq(min_similarity=0.5, **kwargs) -> tuple[SemanticSearch, MemoryStore, FakeEmbedder, Clock]:
    store, embedder, clock = MemoryStore(), FakeEmbedder(), Clock()
    sync_index(store, embedder)
    semantic = SemanticSearch(store, embedder, min_similarity, clock=clock, **kwargs)
    return semantic, store, embedder, clock


class FixedStore(MemoryStore):
    """Answers every search with the same hits: tests what search() does with the vector side's answer."""

    def __init__(self, hits: list[Hit]):
        super().__init__()
        self.hits = hits

    def search(self, vector, version, model, limit) -> list[Hit]:
        self.searches += 1
        return self.hits[:limit]


def test_hybrid_finds_an_entry_the_keywords_miss():
    question = "Kenara ayırdığım para kaç ay yeter?"  # none of the emergency fund entry's words ("acil", "fon")
    assert "emergency-fund" not in [e.id for e in keyword_ranking(question, "v3")[:2]]
    retriever.configure(SemanticSearch(FixedStore([Hit("emergency-fund@v3", 0.71)]), FakeEmbedder(), 0.5))
    assert search(question, version="v3")[0].id == "emergency-fund"


def test_vector_hits_below_the_threshold_do_not_count():
    retriever.configure(SemanticSearch(FixedStore([Hit("privacy@v2+v3", 0.31)]), FakeEmbedder(), 0.5))
    assert search("hava bugün nasıl", version="v3") == []
    # ...but a keyword hit still counts on its own
    assert search("Verilerim nereye gidiyor?", version="v3")[0].id == "privacy"


def test_with_the_vector_side_up_a_keyword_hit_needs_some_similarity():
    question = "En iyi lahmacun nerede yenir?"  # "nerede" shares the stem of the FX entry's keyword "nereden"
    assert [e.id for e in keyword_ranking(question, "v3")][:1] == ["fx-source"]
    retriever.configure(SemanticSearch(FixedStore([Hit("fx-source@v2+v3", 0.19)]), FakeEmbedder(), 0.4, 0.25))
    assert search(question, version="v3") == []


def test_search_keeps_the_users_scoring_version():
    semantic, *_ = semantic_over_faq(min_similarity=0.0)
    retriever.configure(semantic)
    found = search("Finansal IQ nasıl hesaplanıyor?", limit=5, version="v3")
    assert found and all("v3" in e.versions for e in found)


@pytest.mark.parametrize("broken", ["store", "embedder"])
def test_a_dead_dependency_falls_back_to_keywords_and_is_not_retried_at_once(broken):
    semantic, store, embedder, clock = semantic_over_faq()
    store.error = broken == "store"
    embedder.error = broken == "embedder"
    retriever.configure(semantic)

    assert search("Acil durum fonu nedir?")[0].id == "emergency-fund"   # keywords answered
    calls = (store.searches, len(embedder.query_calls))
    search("Acil durum fonu nedir?")
    assert (store.searches, len(embedder.query_calls)) == calls          # not tried while it is marked down

    store.error = embedder.error = False
    clock.now += retriever.RETRY_AFTER_SECONDS + 1
    assert semantic.scored("acil fon", "v3") is not None                 # tried again after the pause


def test_start_up_indexing_sets_the_health_state():
    store, embedder = MemoryStore(), FakeEmbedder()
    semantic = SemanticSearch(store, embedder, 0.5)
    retriever.configure(semantic)
    assert retriever.rag_state() == "indexing"
    semantic.index()
    assert retriever.rag_state() == "ready"
    assert store.schema_dimensions == len(embedder.vocabulary) + 1

    down = SemanticSearch(MemoryStore(error=True), FakeEmbedder(), 0.5)
    down.index()
    assert down.state == "unavailable"


def test_health_reports_rag_off_by_default():
    from fastapi.testclient import TestClient

    from main import app
    assert TestClient(app).get("/health").json()["rag"] == "off"


# --- the assistant's routing ----------------------------------------------------------------------------------------

def test_a_question_no_intent_claims_goes_to_the_faq_when_rag_finds_it():
    from services.assistant import keyword_intents, router_intents
    from tests.conftest import FakeModel

    question = "Faturamı unutmamam için kaç gün önce haber verilir?"
    assert keyword_intents(question) == ["OTHER"]                       # RAG off: unchanged

    retriever.configure(SemanticSearch(FixedStore([Hit("payment-reminders@v2+v3", 0.62)]), FakeEmbedder(), 0.4, 0.25))
    assert keyword_intents(question) == ["FAQ"]
    assert router_intents(question, FakeModel(intents=["OTHER"])) == ["FAQ"]
    assert search(question, version="v3")[0].id == "payment-reminders"

    # nothing above the threshold: still OTHER
    retriever.configure(SemanticSearch(FixedStore([Hit("payment-reminders@v2+v3", 0.2)]), FakeEmbedder(), 0.4, 0.25))
    assert keyword_intents("Bana bir şiir yazar mısın?") == ["OTHER"]


def test_the_template_answer_of_an_faq_question_is_the_best_answer_itself():
    from services.assistant import deterministic_answer

    class NoData:
        def latest_iq(self):
            return None

    text, intents = deterministic_answer("Verilerim nereye gidiyor?", NoData())
    assert intents == ["FAQ"]
    assert text.startswith("Finansal verilerin AInvest") and "Soru:" not in text
