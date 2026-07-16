"""PDF loading and chunking for the RAG pipeline."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass
class Chunk:
    doc_id: str
    source_file: str
    page: int
    chunk_index: int
    text: str


def extract_pages(pdf_path: Path) -> list[str]:
    """Return a list of raw text, one entry per page."""
    reader = PdfReader(str(pdf_path))
    return [page.extract_text() or "" for page in reader.pages]


def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
    """Split text into overlapping chunks by character count, breaking on
    sentence boundaries where possible so citations stay readable."""
    text = _clean(text)
    if not text:
        return []
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        candidate = f"{current} {sentence}".strip()
        if len(candidate) <= chunk_size:
            current = candidate
            continue

        if current:
            chunks.append(current)
        if len(sentence) > chunk_size:
            for i in range(0, len(sentence), chunk_size - chunk_overlap):
                chunks.append(sentence[i : i + chunk_size])
            current = ""
        else:
            current = sentence

    if current:
        chunks.append(current)

    if chunk_overlap > 0 and len(chunks) > 1:
        overlapped = [chunks[0]]
        for i in range(1, len(chunks)):
            tail = overlapped[-1][-chunk_overlap:]
            overlapped.append(f"{tail} {chunks[i]}".strip())
        chunks = overlapped

    return chunks


def load_and_chunk_pdf(
    pdf_path: Path, chunk_size: int, chunk_overlap: int
) -> list[Chunk]:
    doc_id = pdf_path.stem
    chunks: list[Chunk] = []
    chunk_index = 0

    for page_num, page_text in enumerate(extract_pages(pdf_path), start=1):
        for piece in chunk_text(page_text, chunk_size, chunk_overlap):
            chunks.append(
                Chunk(
                    doc_id=doc_id,
                    source_file=pdf_path.name,
                    page=page_num,
                    chunk_index=chunk_index,
                    text=piece,
                )
            )
            chunk_index += 1

    return chunks


def load_and_chunk_directory(
    directory: Path, chunk_size: int, chunk_overlap: int
) -> list[Chunk]:
    all_chunks: list[Chunk] = []
    for pdf_path in sorted(directory.glob("*.pdf")):
        all_chunks.extend(load_and_chunk_pdf(pdf_path, chunk_size, chunk_overlap))
    return all_chunks
