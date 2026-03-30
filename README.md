# Agentic RAG Starter

This repository is a small, study-friendly Agentic RAG starter built with open-source tools and clean architectural boundaries.

The implementation is intentionally simple so you can understand it quickly:

- ingestion reads local Markdown files
- retrieval uses an in-memory lexical scorer
- orchestration routes between direct answers, retrieval, and clarification
- API exposes a single chat-style endpoint

The code is shaped so you can later replace the simple components with production services such as:

- `Qdrant` for vector search
- `Sentence Transformers` for embeddings
- `bge-reranker` or cross-encoders for reranking
- `vLLM` for model serving
- `LangGraph` for richer orchestration

## Project Layout

```text
app/
  api/        FastAPI routes
  core/       configuration and shared helpers
  models/     request/response schemas
  agents/     orchestration logic
  ingestion/  document loading and chunking
  retrieval/  retrieval and ranking
  services/   answer generation and knowledge base bootstrapping
data/
  knowledge_base/ sample knowledge documents
docs/
  implementation-guide.md
tests/
  test_agentic_rag.py
```

## Run Locally

```bash
python -m uvicorn app.main:app --reload
```

Then call:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Agentic RAG and when should I use it?"}'
```

## Why This Is Useful For Interviews

This project demonstrates:

- separation of ingestion and runtime paths
- an orchestrator with explicit routing
- traceable citations
- easy extension toward production-grade OSS components

Read [docs/implementation-guide.md](/Users/Umer.Tariq.Shaik/Documents/Links/AgenticRAG/docs/implementation-guide.md) after you review the code.
