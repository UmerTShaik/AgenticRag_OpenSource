# Production Pitfalls

Common pitfalls in production Agentic RAG include poor chunking, missing metadata, weak access control, stale indexes, prompt injection, over-agenting, and lack of observability.

Good systems preserve document structure, enforce ACL filtering, version source content, log traces, and attach citations to every answer. Vector databases should be treated as retrieval indexes rather than the system of record.

Observability should include retrieval diagnostics, prompt versions, tool outcomes, and latency measurements. Evaluation should measure retrieval quality separately from generation quality.
