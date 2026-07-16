"""CLI: chunk every policy PDF in data/policies and build the FAISS index."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings
from app.ingestion import load_and_chunk_directory
from app.vector_store import FaissIndex


def main() -> None:
    chunks = load_and_chunk_directory(
        settings.policies_dir, settings.chunk_size, settings.chunk_overlap
    )
    print(f"Loaded {len(chunks)} chunks from {settings.policies_dir}")

    index = FaissIndex(settings.embedding_model)
    index.build(chunks)
    index.save(settings.index_dir)
    print(f"Saved FAISS index to {settings.index_dir}")


if __name__ == "__main__":
    main()
