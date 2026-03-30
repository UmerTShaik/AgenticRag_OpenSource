from app.retrieval.lexical import RetrievalResult


class AnswerComposer:
    def compose_direct_answer(self, question: str) -> str:
        # Direct answers let the orchestrator bypass retrieval for low-value
        # cases. This is a useful pattern for latency and cost control.
        return (
            f"You asked: '{question}'. In a production Agentic RAG system, I would "
            "route greetings and low-value chat away from retrieval to save latency and cost."
        )

    def compose_grounded_answer(
        self, question: str, results: list[RetrievalResult]
    ) -> str:
        # We include evidence summaries in the answer so learners can see what
        # the retriever surfaced. A production response would usually format
        # citations more cleanly and separate them from the answer body.
        evidence = "\n".join(
            f"- {item.title} ({item.chunk_id}, score={item.score}): {item.text[:180]}..."
            for item in results
        )
        return (
            f"Question: {question}\n\n"
            "Grounded answer:\n"
            "Based on the highest-ranked evidence, Agentic RAG should be used when a "
            "system needs more than one-step retrieval, such as query routing, tool use, "
            "evidence validation, and selective reasoning before answering.\n\n"
            "Evidence used:\n"
            f"{evidence}"
        )
