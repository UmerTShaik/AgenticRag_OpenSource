from pydantic import BaseModel, Field


# Request and response schemas are the contract between callers and the system.
# Pitfall: returning ad hoc dicts makes APIs harder to validate, document, and
# evolve safely over time.
class QueryRequest(BaseModel):
    question: str = Field(min_length=3, description="The user's question.")


class Citation(BaseModel):
    # Citations are first-class data because grounded systems should expose
    # where an answer came from, not just the generated text.
    doc_id: str
    title: str
    chunk_id: str
    score: float


class QueryResponse(BaseModel):
    # `route` and `trace` help explain the system's reasoning path.
    # In production these fields are valuable for debugging and evaluation.
    route: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    trace: list[str] = Field(default_factory=list)
