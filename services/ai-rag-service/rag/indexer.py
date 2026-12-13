"""Keeps rag_documents equal to the FAQ in rag/faq.py: embeds new and changed entries, removes deleted ones.

The FAQ lives in code (reviewed in PRs like the rules it describes), the table is derived from it. Each row carries a
hash of the text, the embedding model and the prompt format, so a run embeds only what changed; a run with nothing
changed only reads the hashes. Runs in the background when the service starts (RAG_ENABLED=true), or by hand:

    .\\venv\\Scripts\\python.exe -m rag.indexer
"""

import hashlib
import logging
from dataclasses import dataclass

from rag.embeddings import PROMPT_FORMAT, Embedder
from rag.faq import FAQ, FaqEntry
from rag.store import StoredDocument, VectorStore

log = logging.getLogger("ai.rag.indexer")


@dataclass(frozen=True)
class IndexReport:
    added: int
    updated: int
    removed: int
    unchanged: int


def document_key(entry: FaqEntry) -> str:
    return f"{entry.id}@{'+'.join(entry.versions)}"


def documents(model: str, entries: tuple[FaqEntry, ...] = FAQ) -> list[StoredDocument]:
    result = []
    for entry in entries:
        digest = hashlib.sha256("\n".join((model, PROMPT_FORMAT, entry.question, entry.answer)).encode()).hexdigest()
        result.append(StoredDocument(document_key(entry), entry.id, entry.versions, entry.question, entry.answer,
                                     digest))
    return result


def sync_index(store: VectorStore, embedder: Embedder, entries: tuple[FaqEntry, ...] = FAQ) -> IndexReport:
    """Syncs an existing table (see sync_index_with_schema)."""
    wanted = documents(embedder.model, entries)
    keys = [d.key for d in wanted]
    if len(set(keys)) != len(keys):
        raise ValueError("two FAQ entries share an id and the same versions")

    stored = store.hashes()
    changed = [d for d in wanted if stored.get(d.key) != d.content_hash]
    removed = sorted(set(stored) - set(keys))

    if changed:
        vectors = embedder.embed_documents([(d.title, d.content) for d in changed])
        store.upsert(changed, vectors, embedder.model)
    store.delete(removed)

    added = sum(1 for d in changed if d.key not in stored)
    return IndexReport(added=added, updated=len(changed) - added, removed=len(removed),
                       unchanged=len(wanted) - len(changed))


def main() -> None:
    from core.config import get_settings
    from rag.embeddings import OllamaEmbedder
    from rag.store import PgVectorStore

    logging.basicConfig(level=logging.INFO)
    settings = get_settings()
    embedder = OllamaEmbedder(settings.ollama_base_url, settings.embedding_model, settings.embedding_timeout_seconds)
    store = PgVectorStore(settings.ai_db_url, settings.ai_db_password)
    report = sync_index_with_schema(store, embedder)
    print(f"rag_documents: {report.added} added, {report.updated} updated, {report.removed} removed, "
          f"{report.unchanged} unchanged ({store.count()} rows, model {embedder.model})")


def sync_index_with_schema(store: VectorStore, embedder: Embedder) -> IndexReport:
    """Creates the table when it does not exist (its size from one probe embedding), then syncs."""
    store.ensure_schema(len(embedder.embed_query("boyut")))
    return sync_index(store, embedder)


if __name__ == "__main__":
    main()
