from functools import lru_cache

from app.agents.orchestrator import AgentOrchestrator
from app.core.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    KNOWLEDGE_BASE_DIR,
)
from app.ingestion.chunker import TextChunker
from app.ingestion.loader import MarkdownKnowledgeLoader
from app.services.answering import AnswerComposer
from app.services.rag_service import RagService
from app.retrieval.lexical import LexicalRetriever


@lru_cache
def get_rag_service() -> RagService:
    # Bootstrapping happens once and is cached for reuse across requests.
    # Pitfall: rebuilding the knowledge base on every request adds avoidable
    # latency and makes runtime behavior harder to reason about.
    loader = MarkdownKnowledgeLoader(KNOWLEDGE_BASE_DIR)
    documents = loader.load()

    chunker = TextChunker(
        chunk_size=DEFAULT_CHUNK_SIZE,
        overlap=DEFAULT_CHUNK_OVERLAP,
    )
    chunks = []
    for document in documents:
        chunks.extend(chunker.split(document.doc_id, document.title, document.text))

    # The important design choice here is the seam, not the toy implementation.
    # Later, we can replace this retriever with Qdrant + embeddings without
    # changing the API layer or orchestrator contract.
    retriever = LexicalRetriever(chunks=chunks)
    composer = AnswerComposer()
    orchestrator = AgentOrchestrator(retriever=retriever, composer=composer)
    return RagService(orchestrator=orchestrator)
