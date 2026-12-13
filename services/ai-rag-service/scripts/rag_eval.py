"""Measures the FAQ search: keyword overlap vs. vector similarity (pgvector) vs. the hybrid (RRF), on the labelled
questions of scripts/rag_questions.json, and chooses the similarity threshold RAG_MIN_SIMILARITY.

Needs the embedding model in Ollama and ai_db (docker compose up -d postgres); indexes the FAQ first, like the service:

    .\\venv\\Scripts\\python.exe -m scripts.rag_eval                 # embeddinggemma, table rag_documents
    .\\venv\\Scripts\\python.exe -m scripts.rag_eval --model bge-m3 --table rag_eval_bge

Metrics (the assistant puts the first 2 entries into the model's data, so k = 2):
  hit@1, hit@2  share of answerable questions whose answer is first / among the first 2
  MRR           mean of 1/rank of the first right entry (rank > 5 counts 0)
  off-topic     share of off-topic questions that still got an entry (lower is better)
"""

import argparse
import json
import time
from pathlib import Path

from core.config import get_settings
from rag.embeddings import OllamaEmbedder
from rag.faq import FaqEntry
from rag.indexer import sync_index_with_schema
from rag.retriever import _BY_KEY, fuse, hybrid, keyword_ranking
from rag.store import PgVectorStore

HERE = Path(__file__).resolve().parent
VERSION = "v3"
K = 2
THRESHOLDS = [round(0.25 + 0.05 * i, 2) for i in range(11)]  # 0.25 ... 0.75
FLOORS = [0.0, 0.2, 0.225, 0.25, 0.275, 0.3]


def metrics(results: list[tuple[list[str], list[FaqEntry]]]) -> dict:
    answerable = [(expect, found) for expect, found in results if expect]
    off_topic = [found for expect, found in results if not expect]

    def rank(expect, found):
        return next((i for i, e in enumerate(found[:5], start=1) if e.id in expect), None)

    ranks = [rank(expect, found) for expect, found in answerable]
    return {
        "hit@1": sum(1 for r in ranks if r == 1) / len(ranks),
        "hit@2": sum(1 for r in ranks if r and r <= K) / len(ranks),
        "mrr": sum(1 / r for r in ranks if r) / len(ranks),
        "off_topic_answered": sum(1 for found in off_topic if found[:K]) / max(len(off_topic), 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=None)
    parser.add_argument("--table", default="rag_documents")
    args = parser.parse_args()

    settings = get_settings()
    embedder = OllamaEmbedder(settings.ollama_base_url, args.model or settings.embedding_model, 30.0)
    store = PgVectorStore(settings.ai_db_url, settings.ai_db_password, table=args.table)
    print("index:", sync_index_with_schema(store, embedder))

    questions = json.loads((HERE / "rag_questions.json").read_text(encoding="utf-8"))["questions"]
    rows, embed_ms, search_ms = [], [], []
    for item in questions:
        started = time.perf_counter()
        vector = embedder.embed_query(item["q"])
        embed_ms.append((time.perf_counter() - started) * 1000)
        started = time.perf_counter()
        hits = store.search(vector, VERSION, embedder.model, 50)
        search_ms.append((time.perf_counter() - started) * 1000)
        rows.append((item, [(_BY_KEY[h.key], h.similarity) for h in hits if h.key in _BY_KEY],
                     keyword_ranking(item["q"], VERSION)))

    report = {"model": embedder.model, "questions": len(questions),
              "answerable": sum(1 for r in rows if r[0]["expect"]),
              "embed_ms_median": sorted(embed_ms)[len(embed_ms) // 2],
              "search_ms_median": sorted(search_ms)[len(search_ms) // 2],
              "keyword": metrics([(r[0]["expect"], r[2]) for r in rows]), "by_threshold": []}
    for t in THRESHOLDS:
        vector_only = [(r[0]["expect"], [e for e, sim in r[1] if sim >= t]) for r in rows]
        entry = {"threshold": t, "vector": metrics(vector_only), "hybrid_by_floor": {}}
        for floor in FLOORS:
            fused = [(r[0]["expect"], hybrid(r[1], r[2], t, floor, 5)) for r in rows]
            entry["hybrid_by_floor"][str(floor)] = metrics(fused)
        report["by_threshold"].append(entry)

    # the pair: best hybrid hit@2 minus off-topic answers, then hit@1; on a tie the higher threshold, and of the
    # floors that tie there the middle one (the most margin to both the off-topic and the right keyword hits)
    candidates = [(r["threshold"], float(f), m) for r in report["by_threshold"] for f, m in r["hybrid_by_floor"].items()]

    def score(c):
        return round(c[2]["hit@2"] - c[2]["off_topic_answered"], 6), round(c[2]["hit@1"], 6)

    top = max(score(c) for c in candidates)
    t = max(c[0] for c in candidates if score(c) == top)
    tied = sorted(c for c in candidates if c[0] == t and score(c) == top)
    _, floor, best = tied[len(tied) // 2]
    report["chosen"] = {"threshold": t, "keyword_floor": floor, "hybrid": best}

    def found(r):
        return hybrid(r[1], r[2], t, floor, K)

    report["misses"] = [
        {"q": r[0]["q"], "expect": r[0]["expect"], "hybrid": [e.id for e in found(r)],
         "top_similarity": round(r[1][0][1], 3) if r[1] else None}
        for r in rows
        if (r[0]["expect"] and not any(e.id in r[0]["expect"] for e in found(r))) or (not r[0]["expect"] and found(r))]

    def line(name, m):
        return (f"{name:<22} hit@1 {m['hit@1']:.2f}  hit@2 {m['hit@2']:.2f}  MRR {m['mrr']:.2f}  "
                f"off-topic answered {m['off_topic_answered']:.2f}")

    print(f"\n{report['answerable']} answerable + {report['questions'] - report['answerable']} off-topic questions, "
          f"model {embedder.model}; median embed {report['embed_ms_median']:.0f} ms, "
          f"search {report['search_ms_median']:.1f} ms")
    print(line("keyword", report["keyword"]))
    for r in report["by_threshold"]:
        print(line(f"vector >= {r['threshold']:.2f}", r["vector"]))
    print()
    for r in report["by_threshold"]:
        for f, m in r["hybrid_by_floor"].items():
            print(line(f"hybrid {r['threshold']:.2f} / kw {float(f):.3f}", m))
    print(f"\nchosen: threshold {t:.2f}, keyword floor {floor:.3f}  ->  " + line("hybrid", best))
    print(f"misses there: {len(report['misses'])}")
    for miss in report["misses"]:
        print(f"  {miss['q']!r}: expected {miss['expect']}, got {miss['hybrid']} (top sim {miss['top_similarity']})")

    out = HERE / f"rag_eval_{embedder.model.split(':')[0]}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nwritten: {out.relative_to(HERE.parent)}")


if __name__ == "__main__":
    main()
