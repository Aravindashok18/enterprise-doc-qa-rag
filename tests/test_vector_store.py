import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ingestion import Chunk
from app.vector_store import FaissIndex

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def _sample_chunks() -> list[Chunk]:
    return [
        Chunk("doc-a", "doc-a.pdf", 1, 0, "Employees accrue 18 days of paid vacation per year."),
        Chunk("doc-b", "doc-b.pdf", 1, 0, "Remote employees must maintain a 25 Mbps internet connection."),
        Chunk("doc-c", "doc-c.pdf", 1, 0, "Client meal expenses are capped at $75 per person."),
    ]


def test_search_returns_most_relevant_chunk():
    index = FaissIndex(EMBEDDING_MODEL)
    index.build(_sample_chunks())

    results = index.search("How much vacation time do employees get?", top_k=1)

    assert len(results) == 1
    top_chunk, score = results[0]
    assert top_chunk.doc_id == "doc-a"
    assert score > 0


def test_save_and_load_round_trip(tmp_path):
    index = FaissIndex(EMBEDDING_MODEL)
    index.build(_sample_chunks())
    index.save(tmp_path)

    loaded = FaissIndex.load(tmp_path, EMBEDDING_MODEL)
    results = loaded.search("expense limit for a client meal", top_k=1)

    assert results[0][0].doc_id == "doc-c"


def test_search_on_empty_index_returns_empty_list():
    index = FaissIndex(EMBEDDING_MODEL)
    index.build([])

    assert index.search("anything", top_k=3) == []
