"""FAISS-backed vector store for semantic retrieval over policy chunks."""
from __future__ import annotations

import pickle
from dataclasses import asdict
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.ingestion import Chunk

_model_cache: dict[str, SentenceTransformer] = {}


def get_embedder(model_name: str) -> SentenceTransformer:
    if model_name not in _model_cache:
        _model_cache[model_name] = SentenceTransformer(model_name)
    return _model_cache[model_name]


class FaissIndex:
    """Wraps a FAISS flat inner-product index plus the chunk metadata needed
    to turn a retrieved vector back into a cited passage."""

    def __init__(self, embedding_model: str):
        self.embedding_model = embedding_model
        self.embedder = get_embedder(embedding_model)
        self.index: faiss.Index | None = None
        self.chunks: list[Chunk] = []

    def build(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        if not chunks:
            self.index = faiss.IndexFlatIP(self.embedder.get_sentence_embedding_dimension())
            return

        texts = [c.text for c in chunks]
        vectors = self.embedder.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        vectors = np.asarray(vectors, dtype="float32")

        dim = vectors.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(vectors)

    def search(self, query: str, top_k: int) -> list[tuple[Chunk, float]]:
        if self.index is None or self.index.ntotal == 0:
            return []
        query_vec = self.embedder.encode(
            [query], normalize_embeddings=True, show_progress_bar=False
        )
        query_vec = np.asarray(query_vec, dtype="float32")
        scores, indices = self.index.search(query_vec, min(top_k, self.index.ntotal))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append((self.chunks[idx], float(score)))
        return results

    def save(self, directory: Path) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(directory / "index.faiss"))
        with open(directory / "chunks.pkl", "wb") as f:
            pickle.dump([asdict(c) for c in self.chunks], f)

    @classmethod
    def load(cls, directory: Path, embedding_model: str) -> "FaissIndex":
        store = cls(embedding_model)
        store.index = faiss.read_index(str(directory / "index.faiss"))
        with open(directory / "chunks.pkl", "rb") as f:
            raw_chunks = pickle.load(f)
        store.chunks = [Chunk(**c) for c in raw_chunks]
        return store
