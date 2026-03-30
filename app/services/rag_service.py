from app.agents.orchestrator import AgentOrchestrator
from app.models.schemas import QueryRequest, QueryResponse


class RagService:
    def __init__(self, orchestrator: AgentOrchestrator) -> None:
        self.orchestrator = orchestrator

    def answer(self, payload: QueryRequest) -> QueryResponse:
        # This service boundary keeps the API layer thin and gives us a stable
        # place to add caching, telemetry, auth context, and prompt versioning.
        return self.orchestrator.run(payload)
