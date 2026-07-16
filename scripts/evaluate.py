"""Grid-search chunk_size / top_k and measure retrieval accuracy.

Retrieval accuracy for a question = 1 if any retrieved chunk (a) comes from
the expected source document and (b) contains all of the expected keywords,
else 0. This only exercises the embedding + FAISS retrieval step, so it needs
no Anthropic API key and is fully reproducible offline.

Usage: python scripts/evaluate.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings
from app.ingestion import load_and_chunk_directory
from app.vector_store import FaissIndex

EVAL_SET_PATH = Path(__file__).resolve().parent.parent / "eval" / "qa_eval_set.json"
RESULTS_PATH = Path(__file__).resolve().parent.parent / "eval" / "results.json"

CHUNK_SIZES = [300, 500, 800, 1200]
TOP_KS = [1, 2, 3, 5]
CHUNK_OVERLAP_RATIO = 0.15


def load_eval_set() -> list[dict]:
    with open(EVAL_SET_PATH) as f:
        return json.load(f)


def score_config(chunk_size: int, top_k: int, eval_set: list[dict]) -> dict:
    overlap = int(chunk_size * CHUNK_OVERLAP_RATIO)
    chunks = load_and_chunk_directory(settings.policies_dir, chunk_size, overlap)

    index = FaissIndex(settings.embedding_model)
    index.build(chunks)

    correct = 0
    for item in eval_set:
        results = index.search(item["question"], top_k)
        hit = any(
            chunk.doc_id == item["expected_doc"]
            and all(kw.lower() in chunk.text.lower() for kw in item["expected_keywords"])
            for chunk, _score in results
        )
        correct += int(hit)

    accuracy = correct / len(eval_set)
    return {
        "chunk_size": chunk_size,
        "chunk_overlap": overlap,
        "top_k": top_k,
        "num_chunks": len(chunks),
        "accuracy": round(accuracy, 4),
        "correct": correct,
        "total": len(eval_set),
    }


def main() -> None:
    eval_set = load_eval_set()
    print(f"Loaded {len(eval_set)} eval questions")

    all_results = []
    start = time.time()
    for chunk_size in CHUNK_SIZES:
        for top_k in TOP_KS:
            result = score_config(chunk_size, top_k, eval_set)
            all_results.append(result)
            print(
                f"chunk_size={chunk_size:5d} top_k={top_k:2d} "
                f"-> accuracy={result['accuracy']*100:5.1f}% "
                f"({result['correct']}/{result['total']}, {result['num_chunks']} chunks)"
            )
    elapsed = time.time() - start

    all_results.sort(key=lambda r: r["accuracy"], reverse=True)
    best = all_results[0]
    worst = min(all_results, key=lambda r: r["accuracy"])

    summary = {
        "eval_size": len(eval_set),
        "runtime_seconds": round(elapsed, 1),
        "worst_config": worst,
        "best_config": best,
        "all_results": all_results,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\nWorst config: {worst}")
    print(f"Best config:  {best}")
    print(f"Full results written to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
