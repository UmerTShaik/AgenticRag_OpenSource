# Implementation Guide

This project is designed to help you learn how Agentic RAG is built without forcing you to jump straight into a heavy production stack.

## What This Starter Includes

- a `FastAPI` application
- a deterministic orchestrator
- a local ingestion pipeline
- a lightweight retriever
- grounded responses with citations

## How The Pieces Map To Production

### `app/ingestion`

This is where document loading and chunking happen. In production, this would likely become:

- document parsers
- OCR or PDF extraction
- metadata enrichment workers
- embedding pipelines
- scheduled re-index jobs

### `app/retrieval`

The lexical retriever exists only to make the demo easy to understand. In production, replace it with:

- vector search using `Qdrant`
- hybrid retrieval
- reranking
- metadata filtering
- tenant-aware ACL logic

### `app/agents`

The orchestrator demonstrates routing and stop conditions. In production, this becomes:

- graph orchestration with `LangGraph`
- tool execution policies
- retries and timeout budgets
- model-based routers
- human-in-the-loop checkpoints where needed

### `app/services`

This layer wires the system together and acts like the application service boundary. It is a good place for:

- caching
- telemetry
- prompt versioning
- response post-processing

## Suggested Next Build Steps

1. Replace lexical retrieval with embeddings plus a vector database.
2. Add reranking before context assembly.
3. Introduce citation validation rules.
4. Add authentication and metadata filters.
5. Add telemetry and evaluation.
6. Move ingestion to a scheduled pipeline.

## Suggested Interview Story

When discussing this starter in an interview, say:

"I built the starter with the same architectural seams I would use in production, even though the implementation is intentionally lightweight. That lets me explain both the learning version and the scaled enterprise version clearly."
