# Open Source Stack

An open-source Agentic RAG stack can use FastAPI for APIs, LangGraph for orchestration, vLLM for model serving, Sentence Transformers for embeddings, Qdrant for vector retrieval, PostgreSQL for metadata, MinIO for object storage, and OpenTelemetry with Prometheus and Grafana for monitoring.

In a starter implementation, these production services can be represented by lighter local components as long as the boundaries remain clear. The important design skill is preserving the seams where each production component can later be swapped in.
