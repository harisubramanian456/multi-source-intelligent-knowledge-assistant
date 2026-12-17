
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Question asked by the user"
    )


class SourceResponse(BaseModel):

    source_id: str
    file_name: str
    source: str
    section: str
    page: int | None = None
    rerank_score: float | None = None


class ChatResponse(BaseModel):

    answer: str
    sources: list[SourceResponse]
