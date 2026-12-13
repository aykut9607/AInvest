"""RAG against the real pieces: PostgreSQL + pgvector (HNSW) and Ollama's embedding model.

Runs only with AINVEST_INTEGRATION_TESTS=1 (like the .NET Testcontainers tests), with the postgres container up and
the model pulled (ollama pull embeddinggemma). Uses its own table, rag_documents_it, so the service's index is not
touched; the test drops that table at the end.

    $env:AINVEST_INTEGRATION_TESTS="1"; $env:AI_DB_PASSWORD="..."; .\\venv\\Scripts\\python.exe -m pytest tests/test_rag_integration.py
"""

import os

import psycopg
import pytest

from core.config import get_settings
from rag import retriever
from rag.embeddings import OllamaEmbedder
from rag.indexer import sync_index_with_schema
from rag.retriever import SemanticSearch, search
from rag.store import PgVectorStore

pytestmark = pytest.mark.skipif(os.getenv("AINVEST_INTEGRATION_TESTS") != "1",
                                reason="needs postgres + Ollama; set AINVEST_INTEGRATION_TESTS=1")

TABLE = "rag_documents_it"


@pytest.fixture
def store():
    settings = get_settings()
    store = PgVectorStore(settings.ai_db_url, settings.ai_db_password, table=TABLE)
    yield store
    with psycopg.connect(settings.ai_db_url, password=settings.ai_db_password or None, autocommit=True) as c:
        c.execute(f"DROP TABLE IF EXISTS {TABLE}")
    retriever.configure(None)


def test_index_search_and_hnsw_on_real_pgvector(store):
    settings = get_settings()
    embedder = OllamaEmbedder(settings.ollama_base_url, settings.embedding_model, 30.0)

    first = sync_index_with_schema(store, embedder)
    assert first.added == store.count() > 30
    assert sync_index_with_schema(store, embedder).unchanged == first.added   # nothing re-embedded

    with psycopg.connect(settings.ai_db_url, password=settings.ai_db_password or None) as c:
        indexes = [r[0] for r in c.execute("SELECT indexdef FROM pg_indexes WHERE tablename = %s", (TABLE,))]
    assert any("USING hnsw" in i and "vector_cosine_ops" in i for i in indexes)

    retriever.configure(SemanticSearch(store, embedder, settings.rag_min_similarity, settings.rag_keyword_floor))
    # worded without the entries' keywords
    assert search("Zor günler için kaç aylık birikimim olmalı?", version="v3")[0].id == "emergency-fund"
    assert search("Parolamı hatırlamıyorum, hesabıma nasıl girerim?", version="v3")[0].id == "password-reset"
    assert search("Kedim neden mama yemiyor?", version="v3") == []
    # the version filter runs inside the index scan
    assert all("v2" in e.versions for e in search("Puanım hangi bilgilere bakılarak çıkarılıyor?", limit=5))
