import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ingestion import chunk_text


def test_chunk_text_respects_chunk_size():
    text = " ".join([f"Sentence number {i}." for i in range(100)])
    chunks = chunk_text(text, chunk_size=200, chunk_overlap=30)

    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk) <= 200 + 30  # allow slack for the overlap prefix


def test_chunk_text_empty_input():
    assert chunk_text("", chunk_size=200, chunk_overlap=30) == []


def test_chunk_text_overlap_shares_content():
    text = " ".join([f"Sentence number {i} has some content here." for i in range(50)])
    chunks = chunk_text(text, chunk_size=150, chunk_overlap=40)

    assert len(chunks) > 1
    # each chunk after the first should start with a tail of the previous one
    for i in range(1, len(chunks)):
        prev_tail = chunks[i - 1][-40:].split(" ", 1)[-1]
        assert prev_tail[:10] in chunks[i]


def test_chunk_overlap_must_be_smaller_than_chunk_size():
    import pytest

    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=100, chunk_overlap=100)
