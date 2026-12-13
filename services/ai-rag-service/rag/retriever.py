"""FAQ retrieval: keyword overlap, and with RAG_ENABLED=true a hybrid of that and pgvector similarity.

Hybrid = reciprocal rank fusion (RRF): each method ranks the entries on its own and an entry scores
sum(1 / (60 + rank)) over the methods that found it. The two fail differently: keywords miss a question worded
without the FAQ's words ("birikimim kaç ay yeter" for the emergency fund), the vector search ranks something for
every question, even an unrelated one. So a vector hit only counts above a similarity threshold (RAG_MIN_SIMILARITY),
and a keyword hit only when its similarity clears a lower floor (RAG_KEYWORD_FLOOR): a shared stem alone made the
keyword search answer 3 of 10 off-topic questions ("nerede" shares a stem with "nereden"). Both values were chosen on
the labelled questions of scripts/rag_eval.py.

search() keeps its signature and its answer type; callers (services/assistant.py) do not know which method ran.
When the embedding model or the database is down the keyword ranking answers alone, and the vector side is not tried
again for RETRY_AFTER_SECONDS, so a dead dependency does not add its timeout to every question.
"""

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from core.domain import DEFAULT_SCORING_VERSION
from core.text import stem, words
from rag.embeddings import Embedder, EmbeddingUnavailable
from rag.faq import FAQ, FaqEntry
from rag.indexer import document_key
from rag.store import StoreUnavailable, VectorStore

log = logging.getLogger("ai.rag")

# words that appear in nearly every question and would make everything match
_STOP = {"ben", "benim", "bana", "bir", "bu", "şu", "ne", "mi", "mı", "mu", "mü", "ve", "ile", "için", "nasıl",
         "neden", "kadar", "var", "yok", "olarak", "olan", "da", "de"}

RRF_K = 60
RETRY_AFTER_SECONDS = 30.0


def _stems(text: str) -> set[str]:
    return {stem(w) for w in words(text) if w not in _STOP and len(w) > 1}


_INDEX = [(entry, _stems(entry.question) | {stem(k) for k in entry.keywords}) for entry in FAQ]
_BY_KEY = {document_key(entry): entry for entry in FAQ}


def keyword_ranking(query: str, version: str) -> list[FaqEntry]:
    """Entries sharing at least one stem with the query, most shared first (ties keep the FAQ's order)."""
    wanted = _stems(query)
    scored = [(len(wanted & terms), entry) for entry, terms in _INDEX if version in entry.versions]
    return [entry for overlap, entry in sorted((s for s in scored if s[0] > 0), key=lambda s: -s[0])]


def hybrid(scored: list[tuple[FaqEntry, float]], keywords: list[FaqEntry], min_similarity: float,
           keyword_floor: float, limit: int) -> list[FaqEntry]:
    """The fusion search() runs: scored = every entry of the version with its similarity, most similar first."""
    similarity = {document_key(e): s for e, s in scored}
    vector = [e for e, s in scored if s >= min_similarity]
    kept = [e for e in keywords if similarity.get(document_key(e), 0.0) >= keyword_floor]
    return fuse([vector, kept], limit)


def fuse(rankings: list[list[FaqEntry]], limit: int) -> list[FaqEntry]:
    """Reciprocal rank fusion of several rankings (each best first)."""
    scores: dict[str, float] = {}
    entries: dict[str, FaqEntry] = {}
    for ranking in rankings:
        for rank, entry in enumerate(ranking, start=1):
            key = document_key(entry)
            scores[key] = scores.get(key, 0.0) + 1.0 / (RRF_K + rank)
            entries[key] = entry
    # sorted() is stable: equal scores keep the order the first ranking gave
    return [entries[key] for key in sorted(scores, key=lambda k: -scores[k])][:limit]


@dataclass
class SemanticSearch:
    store: VectorStore
    embedder: Embedder
    min_similarity: float
    keyword_floor: float = 0.0
    clock: Callable[[], float] = time.monotonic
    # "off" never shows here; "indexing" until the start-up sync ends, then "ready" or "unavailable"
    state: str = "indexing"
    _down_until: float = field(default=0.0, repr=False)

    def scored(self, query: str, version: str) -> list[tuple[FaqEntry, float]] | None:
        """Every entry of the version with its cosine similarity, most similar first; None when unavailable."""
        if self.clock() < self._down_until:
            return None
        try:
            # every row (a few dozen): the keyword side needs the similarity of its own hits too
            hits = self.store.search(self.embedder.embed_query(query), version, self.embedder.model, 200)
        except (EmbeddingUnavailable, StoreUnavailable) as error:
            log.warning("vector search unavailable for %.0f s, keywords only: %s", RETRY_AFTER_SECONDS, error)
            self._down_until = self.clock() + RETRY_AFTER_SECONDS
            return None
        return [(_BY_KEY[h.key], h.similarity) for h in hits if h.key in _BY_KEY]

    def index(self) -> None:
        """The start-up sync (rag/indexer.py); runs in a background thread so the service answers meanwhile."""
        from rag.indexer import sync_index_with_schema
        try:
            report = sync_index_with_schema(self.store, self.embedder)
            log.info("rag index: %s", report)
            self.state = "ready"
        except (EmbeddingUnavailable, StoreUnavailable) as error:
            # questions still try the vector side (the database may come up later) and fall back to keywords
            log.warning("rag index not built, FAQ search uses keywords until it is: %s", error)
            self.state = "unavailable"


_semantic: SemanticSearch | None = None
_lock = threading.Lock()


def configure(semantic: SemanticSearch | None) -> None:
    """Called once at start-up (main.py) when RAG_ENABLED=true; None turns the vector side off (tests)."""
    global _semantic
    with _lock:
        _semantic = semantic


def semantic() -> SemanticSearch | None:
    return _semantic


def rag_state() -> str:
    return _semantic.state if _semantic else "off"


def search(query: str, limit: int = 2, version: str = DEFAULT_SCORING_VERSION) -> list[FaqEntry]:
    """Best entries for the query among those true for the user's scoring version."""
    keywords = keyword_ranking(query, version)
    scored = _semantic.scored(query, version) if _semantic else None
    if scored is None:
        return keywords[:limit]
    return hybrid(scored, keywords, _semantic.min_similarity, _semantic.keyword_floor, limit)


def faq_answers(query: str) -> bool:
    """True when the vector side is on and the hybrid search finds an entry: the assistant then treats a question
    no intent claimed as an FAQ question. False whenever only keywords would answer."""
    if _semantic is None:
        return False
    scored = _semantic.scored(query, DEFAULT_SCORING_VERSION)
    if scored is None:
        return False
    keywords = keyword_ranking(query, DEFAULT_SCORING_VERSION)
    return bool(hybrid(scored, keywords, _semantic.min_similarity, _semantic.keyword_floor, 1))
