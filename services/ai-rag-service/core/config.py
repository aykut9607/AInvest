import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

SERVICE_ROOT = Path(__file__).resolve().parent.parent


def load_dotenv(path: Path = SERVICE_ROOT / ".env") -> None:
    """Reads KEY=value lines from the git-ignored .env next to main.py. Variables already set in the environment win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


@dataclass(frozen=True)
class Settings:
    ollama_base_url: str
    # writes the coach explanations and, in router mode, the assistant answers
    ollama_model: str
    llm_timeout_seconds: float
    # how long Ollama keeps the coach model in RAM after a call ("30m"; "" = Ollama's default of 5 min). The tools
    # model (8B) is never held longer: two models held together would not fit next to the services on 16 GB
    llm_keep_alive: str
    # seconds an answer that passed the checks is reused for the same prompt (same data -> same text); 0 = off
    answer_cache_seconds: float
    # false -> never call a model, always use the deterministic templates (no GPU / no Ollama)
    llm_enabled: bool
    # all user data is read through the edge gateway with the user's own token (CLAUDE.md 8.1), never from a database
    gateway_base_url: str
    gateway_timeout_seconds: float
    # "router": code picks the data, the model only phrases it; "tools": the model calls the tools itself
    assistant_mode: str
    # tools mode needs a model with tool calling in Ollama (gemma3 has none; llama3.1, mistral and qwen2.5 do)
    assistant_tools_model: str
    # tools mode loads a second, larger model (8B) next to the 4B one: on a 16 GB machine that is the server's
    # decision, never the client's. Off -> every question runs in router mode, whatever ASSISTANT_MODE or the
    # request's "mode" says
    assistant_tools_enabled: bool
    # "gateway" (default): the caller's proposal from the Portfolio Service; "sample": the example of
    # contracts/schemas/portfolio-proposal.draft.schema.json, for working without that service
    portfolio_source: str
    # worked examples in the coach and assistant prompts (few-shot); off = the bare rules, for the comparison
    prompt_examples: bool
    # Kafka (Faz 4): consume financial-iq.calculated.v1, publish ai.insight.generated/failed.v1; off by default
    kafka_enabled: bool
    kafka_bootstrap_servers: str
    kafka_group_id: str
    # RAG (rag/): FAQ search by meaning (pgvector + HNSW in ai_db) next to the keyword search; off by default, so
    # tests, CI and the compose smoke test need neither the database nor the embedding model
    rag_enabled: bool
    # this service's own database (CLAUDE.md 3); the password comes separately, from AI_DB_PASSWORD (.env)
    ai_db_url: str
    ai_db_password: str
    embedding_model: str
    embedding_timeout_seconds: float
    # a vector hit below this cosine similarity is ignored (scripts/rag_eval.py chose it on labelled questions)
    rag_min_similarity: float
    # with the vector side up, a keyword hit counts only above this similarity (filters off-topic stem matches)
    rag_keyword_floor: float


@lru_cache
def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        # 127.0.0.1, not localhost: on Windows "localhost" tries IPv6 (::1) first and Ollama and the .NET gateway
        # listen on IPv4 only, so every call waited ~2 s for the fallback (measured 13 Dec: 2,470 ms -> 420 ms)
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "gemma3:4b"),
        llm_timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS", "60")),
        llm_keep_alive=os.getenv("LLM_KEEP_ALIVE", "30m").strip(),
        answer_cache_seconds=float(os.getenv("ANSWER_CACHE_SECONDS", "43200")),
        llm_enabled=os.getenv("LLM_ENABLED", "true").lower() == "true",
        gateway_base_url=os.getenv("GATEWAY_BASE_URL", "http://127.0.0.1:5000"),
        gateway_timeout_seconds=float(os.getenv("GATEWAY_TIMEOUT_SECONDS", "5")),
        assistant_mode=os.getenv("ASSISTANT_MODE", "router"),
        assistant_tools_model=os.getenv("ASSISTANT_TOOLS_MODEL", "llama3.1:8b"),
        assistant_tools_enabled=os.getenv("ASSISTANT_TOOLS_ENABLED", "false").lower() == "true",
        portfolio_source=os.getenv("PORTFOLIO_SOURCE", "gateway"),
        prompt_examples=os.getenv("PROMPT_EXAMPLES", "true").lower() == "true",
        kafka_enabled=os.getenv("KAFKA_ENABLED", "false").lower() == "true",
        kafka_bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
        kafka_group_id=os.getenv("KAFKA_GROUP_ID", "ai-rag-service"),
        rag_enabled=os.getenv("RAG_ENABLED", "false").lower() == "true",
        ai_db_url=os.getenv("AI_DB_URL", "postgresql://ainvest@127.0.0.1:5432/ai_db"),
        ai_db_password=os.getenv("AI_DB_PASSWORD", ""),
        embedding_model=os.getenv("EMBEDDING_MODEL", "embeddinggemma"),
        embedding_timeout_seconds=float(os.getenv("EMBEDDING_TIMEOUT_SECONDS", "3")),
        rag_min_similarity=float(os.getenv("RAG_MIN_SIMILARITY", "0.40")),
        rag_keyword_floor=float(os.getenv("RAG_KEYWORD_FLOOR", "0.25")),
    )
