"""Text embeddings from a local Ollama model (/api/embed). No text leaves the machine, like the chat models.

The default model is EmbeddingGemma (768 dimensions, multilingual, Turkish included). It was trained with task
prefixes: a question is embedded as "task: search result | query: ..." and a document as "title: ... | text: ...",
which puts questions close to the answers that match them rather than to other questions. Other models get the bare
text. The prefixes are part of PROMPT_FORMAT, so changing them re-embeds every document (rag/indexer.py).
"""

from typing import Protocol

import httpx

PROMPT_FORMAT = "gemma-v1"


class EmbeddingUnavailable(Exception):
    """The embedding model could not be reached or answered with an error; search falls back to keywords."""


class Embedder(Protocol):
    model: str

    def embed_documents(self, documents: list[tuple[str, str]]) -> list[list[float]]: ...

    def embed_query(self, query: str) -> list[float]: ...


def _gemma(model: str) -> bool:
    return model.split(":")[0].lower() == "embeddinggemma"


def document_text(model: str, title: str, text: str) -> str:
    return f"title: {title} | text: {text}" if _gemma(model) else f"{title}\n{text}"


def query_text(model: str, query: str) -> str:
    return f"task: search result | query: {query}" if _gemma(model) else query


class OllamaEmbedder:
    def __init__(self, base_url: str, model: str, timeout_seconds: float):
        self.model = model
        self._url = base_url.rstrip("/") + "/api/embed"
        self._timeout = timeout_seconds
        # one pooled client: a new connection per question cost ~360 ms on Windows, a reused one ~60 ms in total.
        # httpx.Client is safe to share between the threads FastAPI runs sync endpoints in
        self._client = httpx.Client()

    def _embed(self, inputs: list[str], timeout: float) -> list[list[float]]:
        try:
            response = self._client.post(self._url, json={"model": self.model, "input": inputs}, timeout=timeout)
            response.raise_for_status()
            vectors = response.json().get("embeddings")
        except (httpx.HTTPError, ValueError) as error:
            raise EmbeddingUnavailable(f"{type(error).__name__}: {error}") from error
        if not isinstance(vectors, list) or len(vectors) != len(inputs):
            raise EmbeddingUnavailable("unexpected answer from /api/embed")
        return vectors

    def embed_documents(self, documents: list[tuple[str, str]]) -> list[list[float]]:
        # indexing runs once at start-up in the background: a cold model may take a while to load
        texts = [document_text(self.model, title, text) for title, text in documents]
        return self._embed(texts, max(self._timeout, 120.0))

    def embed_query(self, query: str) -> list[float]:
        # on the request path: a short timeout, the keyword search answers when the model is slow
        return self._embed([query_text(self.model, query)], self._timeout)[0]
