from fastapi import APIRouter

from app.models.schemas import QueryRequest, QueryResponse
from app.services.bootstrap import get_rag_service


router = APIRouter(prefix="/api/v1", tags=["agentic-rag"])


@router.get("/health")
def health() -> dict[str, str]:
    # Health routes should stay simple and dependency-light.
    # A common pitfall is making health checks call databases or models,
    # which can make the whole service look unhealthy for the wrong reason.
    return {"status": "ok"}


@router.post("/query", response_model=QueryResponse)
def query(payload: QueryRequest) -> QueryResponse:
    # The route does not contain business logic by design.
    # Pitfall: putting retrieval, prompts, or model logic directly in the API
    # layer makes testing and future refactoring much harder.
    service = get_rag_service()
    return service.answer(payload)
