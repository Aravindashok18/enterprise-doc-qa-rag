"""Retrieval-augmented answer generation using the Claude API."""
from __future__ import annotations

import anthropic

from app.config import settings
from app.models import AskResponse, Citation
from app.vector_store import FaissIndex

SYSTEM_PROMPT = (
    "You are a policy assistant. Answer the user's question using ONLY the "
    "provided excerpts from company policy documents. If the excerpts do not "
    "contain the answer, say so explicitly instead of guessing. Keep answers "
    "concise and reference which policy the information came from."
)


def _build_context(citations: list[Citation]) -> str:
    blocks = []
    for i, c in enumerate(citations, start=1):
        blocks.append(f"[{i}] ({c.source_file}, page {c.page}): {c.excerpt}")
    return "\n\n".join(blocks)


class RagChain:
    def __init__(self, index: FaissIndex, client: anthropic.Anthropic | None = None):
        self.index = index
        self.client = client or anthropic.Anthropic(api_key=settings.anthropic_api_key)

    def ask(self, question: str, top_k: int | None = None) -> AskResponse:
        top_k = top_k or settings.top_k
        results = self.index.search(question, top_k)

        citations = [
            Citation(
                source_file=chunk.source_file,
                page=chunk.page,
                excerpt=chunk.text,
                score=score,
            )
            for chunk, score in results
        ]

        if not citations:
            return AskResponse(
                answer="No matching policy content was found for this question.",
                citations=[],
            )

        context = _build_context(citations)
        user_message = (
            f"Policy excerpts:\n\n{context}\n\nQuestion: {question}"
        )

        response = self.client.messages.create(
            model=settings.claude_model,
            max_tokens=500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        answer_text = "".join(
            block.text for block in response.content if block.type == "text"
        )

        return AskResponse(answer=answer_text, citations=citations)
