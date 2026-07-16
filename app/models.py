from typing import Optional

from pydantic import BaseModel


class Citation(BaseModel):
    source_file: str
    page: int
    excerpt: str
    score: float


class AskRequest(BaseModel):
    question: str
    top_k: Optional[int] = None


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
