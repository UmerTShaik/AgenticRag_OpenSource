from app.models.schemas import Citation, QueryRequest, QueryResponse
from app.retrieval.lexical import LexicalRetriever
from app.services.answering import AnswerComposer


class AgentOrchestrator:
    """
    A small deterministic orchestrator that mimics an agentic flow.

    In production, this is where you would plug in LangGraph, LlamaIndex
    workflows, tool policies, retries, and model-based routing.
    """

    def __init__(self, retriever: LexicalRetriever, composer: AnswerComposer) -> None:
        self.retriever = retriever
        self.composer = composer

    def run(self, request: QueryRequest) -> QueryResponse:
        # `trace` is a lightweight stand-in for richer observability.
        # A real system would also emit structured logs, spans, and metrics.
        trace: list[str] = []
        question = request.question.strip()

        route = self._classify(question)
        trace.append(f"intent_route={route}")

        if route == "clarify":
            trace.append("clarification_requested=true")
            return QueryResponse(
                route=route,
                answer=(
                    "Please add a bit more detail so I can retrieve the right evidence. "
                    "Try including a topic, system name, policy area, or business goal."
                ),
                citations=[],
                trace=trace,
            )

        if route == "direct":
            trace.append("retrieval_skipped=true")
            return QueryResponse(
                route=route,
                answer=self.composer.compose_direct_answer(question),
                citations=[],
                trace=trace,
            )

        results = self.retriever.search(question)
        trace.append(f"retrieved_chunks={len(results)}")

        if not results:
            # Explicit fallbacks are important.
            # Pitfall: many RAG systems fabricate an answer even when retrieval
            # failed, which hides the real issue and weakens trust.
            trace.append("fallback=no_results")
            return QueryResponse(
                route="fallback",
                answer=(
                    "I could not find grounded evidence in the current knowledge base. "
                    "Add more source documents or refine the question."
                ),
                citations=[],
                trace=trace,
            )

        answer = self.composer.compose_grounded_answer(question, results)
        citations = [
            Citation(
                doc_id=result.doc_id,
                title=result.title,
                chunk_id=result.chunk_id,
                score=result.score,
            )
            for result in results
        ]
        trace.append("response_grounded=true")
        return QueryResponse(
            route=route,
            answer=answer,
            citations=citations,
            trace=trace,
        )

    def _classify(self, question: str) -> str:
        # This rule-based classifier is intentionally simple for teaching.
        # In production you would likely use a richer router that considers
        # intent, user context, tool needs, and latency budgets.
        lowered = question.lower()
        if len(lowered.split()) <= 2:
            return "clarify"
        if any(token in lowered for token in {"hello", "hi", "thanks"}):
            return "direct"
        return "retrieve"
