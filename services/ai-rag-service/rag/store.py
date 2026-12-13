"""The vector store: table rag_documents in ai_db (PostgreSQL + pgvector), searched through an HNSW index.

ai_db is this service's own database (CLAUDE.md 3: a service never connects to another service's database); the
pgvector extension is created there by infra/docker/postgres/init-multi-db.sh. The schema is created by
ensure_schema() with IF NOT EXISTS statements, so the indexer can run on an empty database and again on every start.

HNSW (approximate nearest neighbours) answers in about log(n) steps where an exact scan reads every row. With a few
dozen documents both read everything; the index is there so the same code holds when the knowledge base grows.
Cosine distance (<=>): the embeddings are compared by direction, not length.
"""

import re
from dataclasses import dataclass
from typing import Protocol

import psycopg

SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS {table} (
    key             text PRIMARY KEY,         -- entry id and the scoring versions it is true for: how-calculated@v3
    doc_id          text NOT NULL,            -- the FAQ entry id, the same for every version of one question
    versions        text[] NOT NULL,          -- scoring versions the text is true for (search filters on it)
    title           text NOT NULL,
    content         text NOT NULL,
    content_hash    text NOT NULL,            -- sha256 of model + prompt format + title + content: re-embed on change
    embedding_model text NOT NULL,
    embedding       vector({dim}) NOT NULL,
    updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS {table}_embedding_hnsw ON {table} USING hnsw (embedding vector_cosine_ops);
"""


class StoreUnavailable(Exception):
    """The database could not be reached or refused the query; search falls back to keywords."""


@dataclass(frozen=True)
class StoredDocument:
    key: str
    doc_id: str
    versions: tuple[str, ...]
    title: str
    content: str
    content_hash: str


@dataclass(frozen=True)
class Hit:
    key: str
    similarity: float


class VectorStore(Protocol):
    def ensure_schema(self, dimensions: int) -> None: ...

    def hashes(self) -> dict[str, str]: ...

    def upsert(self, documents: list[StoredDocument], vectors: list[list[float]], model: str) -> None: ...

    def delete(self, keys: list[str]) -> None: ...

    def search(self, vector: list[float], version: str, model: str, limit: int) -> list[Hit]: ...

    def count(self) -> int: ...


def _literal(vector: list[float]) -> str:
    # pgvector's text form; avoids a client-side adapter package for one column type
    return "[" + ",".join(f"{x:.7g}" for x in vector) + "]"


class PgVectorStore:
    def __init__(self, url: str, password: str = "", connect_timeout_seconds: int = 2, table: str = "rag_documents"):
        # another table only for the integration test, which must not touch the service's index
        if not re.fullmatch(r"[a-z_][a-z0-9_]{0,40}", table):
            raise ValueError("table name")
        self._table = table
        self._url = url
        # kept out of the URL so the URL can be logged and shown
        self._password = password or None
        self._timeout = connect_timeout_seconds

    def _connect(self) -> psycopg.Connection:
        # a connection per call: a handful of queries per question, and nothing to go stale between requests
        try:
            return psycopg.connect(self._url, password=self._password, connect_timeout=self._timeout,
                                   autocommit=True)
        except psycopg.Error as error:
            raise StoreUnavailable(f"{type(error).__name__}: {error}") from error

    def _run(self, work):
        try:
            with self._connect() as connection:
                return work(connection)
        except psycopg.Error as error:
            raise StoreUnavailable(f"{type(error).__name__}: {error}") from error

    def ensure_schema(self, dimensions: int) -> None:
        def work(connection):
            connection.execute(SCHEMA.format(table=self._table, dim=int(dimensions)))
            row = connection.execute(
                "SELECT atttypmod FROM pg_attribute WHERE attrelid = %s::regclass AND attname = 'embedding'",
                (self._table,)).fetchone()
            if row and row[0] != dimensions:
                # a different embedding model with another size: the old vectors cannot be compared with new ones
                raise StoreUnavailable(
                    f"{self._table}.embedding has {row[0]} dimensions, the model gives {dimensions}; "
                    f"drop the table (DROP TABLE {self._table}) and index again")
        self._run(work)

    def hashes(self) -> dict[str, str]:
        return self._run(lambda c: dict(c.execute(f"SELECT key, content_hash FROM {self._table}").fetchall()))

    def upsert(self, documents: list[StoredDocument], vectors: list[list[float]], model: str) -> None:
        def work(connection):
            with connection.transaction():
                for document, vector in zip(documents, vectors, strict=True):
                    connection.execute(
                        f"INSERT INTO {self._table} (key, doc_id, versions, title, content, content_hash, "
                        "embedding_model, embedding, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s::vector, now()) "
                        "ON CONFLICT (key) DO UPDATE SET doc_id = EXCLUDED.doc_id, versions = EXCLUDED.versions, "
                        "title = EXCLUDED.title, content = EXCLUDED.content, content_hash = EXCLUDED.content_hash, "
                        "embedding_model = EXCLUDED.embedding_model, embedding = EXCLUDED.embedding, updated_at = now()",
                        (document.key, document.doc_id, list(document.versions), document.title, document.content,
                         document.content_hash, model, _literal(vector)))
        self._run(work)

    def delete(self, keys: list[str]) -> None:
        if keys:
            self._run(lambda c: c.execute(f"DELETE FROM {self._table} WHERE key = ANY(%s)", (keys,)))

    def search(self, vector: list[float], version: str, model: str, limit: int) -> list[Hit]:
        def work(connection):
            literal = _literal(vector)
            with connection.transaction():
                # the version filter is applied to the index's candidates; ef_search above the table size keeps
                # every matching row in reach (pgvector's default is 40)
                connection.execute("SET LOCAL hnsw.ef_search = 100")
                rows = connection.execute(
                    f"SELECT key, 1 - (embedding <=> %s::vector) FROM {self._table} "
                    "WHERE %s = ANY(versions) AND embedding_model = %s "
                    "ORDER BY embedding <=> %s::vector LIMIT %s",
                    (literal, version, model, literal, limit)).fetchall()
            return [Hit(key, float(similarity)) for key, similarity in rows]
        return self._run(work)

    def count(self) -> int:
        return self._run(lambda c: c.execute(f"SELECT count(*) FROM {self._table}").fetchone()[0])
