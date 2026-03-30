# Agentic RAG Design Guide

This guide focuses on the design phase of an Agentic RAG system using only open-source tools, with emphasis on production architecture, common pitfalls, and practical fixes.

## What Agentic RAG Means

Agentic RAG is a Retrieval-Augmented Generation system where an orchestrated LLM can plan, retrieve, use tools, validate evidence, and decide whether it has enough information before answering.

Classic RAG flow:

```text
user query -> retrieve top-k -> stuff prompt -> answer
```

Agentic RAG flow:

```text
user query -> classify intent -> plan -> retrieve -> rerank -> maybe call tools -> validate evidence -> answer with citations -> log/evaluate
```

Production takeaway: do not make every request fully agentic. Use agentic behavior selectively, because latency, failure rate, and complexity increase quickly.

## Design Mindset

Best explanation: break it into two systems:

1. Knowledge system
2. Reasoning system

Knowledge system responsibilities:

- ingest documents
- normalize and clean content
- chunk content
- enrich metadata
- generate embeddings
- index into a vector database
- version content
- secure access

Reasoning system responsibilities:

- classify user intent
- decide whether retrieval is needed
- choose tools
- perform multi-step reasoning if needed
- validate evidence
- produce grounded answers with citations

## Recommended Open-Source Stack

- API layer: `FastAPI`
- Agent orchestration: `LangGraph` or `LlamaIndex Workflows`
- LLM serving: `vLLM`
- Embeddings: `Sentence Transformers`, `BGE`, or `E5`
- Reranker: open-source cross-encoder or `bge-reranker`
- Vector database: `Qdrant`
- Metadata/config store: `PostgreSQL`
- Object store for raw files: `MinIO`
- Ingestion workflow engine: `Airflow` or `Argo Workflows`
- Observability: `OpenTelemetry`, `Prometheus`, `Grafana`, `Loki`

This stack works well because it is modular, fully open source, and deployable in real-world environments.

## High-Level Runtime Architecture

```text
[Users/UI]
   |
   v
[FastAPI Gateway]
   |
   v
[Agent Orchestrator]
   |------> [Policy / Guardrails]
   |------> [Retriever Service]
   |             |--> [Qdrant]
   |             |--> [Reranker]
   |             |--> [Postgres metadata + ACL]
   |
   |------> [Tool adapters]
   |             |--> SQL
   |             |--> Search
   |             |--> Internal APIs
   |
   |------> [LLM via vLLM]
   |
   v
[Answer + citations + trace]
```

## High-Level Ingestion Architecture

```text
[Source systems]
   -> extract
   -> normalize
   -> parse
   -> chunk
   -> metadata enrich
   -> embed
   -> index in Qdrant
   -> store source + versions in MinIO/Postgres
```

## Important Architectural Principles

### 1. Separate control plane from data plane

Control plane:

- prompts
- orchestration rules
- policies
- evaluation config

Data plane:

- raw documents
- parsed chunks
- embeddings
- vector indexes
- telemetry

Why this matters:

- safer rollouts
- easier rollback
- better reproducibility

### 2. Treat retrieval as a pipeline

Do not model retrieval as a single vector database call. A real production retrieval pipeline should look more like:

```text
query rewrite -> hybrid retrieval -> ACL filtering -> dedupe -> rerank -> context assembly
```

### 3. Separate stateless and stateful services

Stateless:

- API service
- orchestration service
- reranker service
- embedding workers

Stateful:

- Qdrant
- PostgreSQL
- MinIO

This separation makes scaling and deployment much cleaner.

### 4. Make citations first-class

Each answer should be traceable to:

- document id
- chunk id
- document version
- timestamp
- retrieval score

Without this, debugging hallucinations or stale answers becomes difficult.

## Recommended Request Flow

1. Receive the user query.
2. Run intent classification.
3. Apply authentication and tenant scoping.
4. Rewrite the query for retrieval.
5. Execute hybrid search.
6. Apply metadata and ACL filters.
7. Rerank results.
8. Build evidence context.
9. Let the agent decide whether the evidence is sufficient.
10. Generate the final answer with citations.
11. Log the trace, metrics, and feedback events.

## Common Pitfalls and How to Fix Them

### 1. Poor chunking strategy

Problem:

- tables get broken
- bullets lose context
- sections split mid-thought

Fix:

- chunk by document structure first, token size second
- preserve headings and section boundaries
- use parent-child chunk relationships
- keep overlap moderate

### 2. Missing metadata design

Problem:

- no reliable filtering
- weak security boundaries
- poor relevance

Fix:

Define metadata at the start:

- `doc_id`
- `version`
- `tenant_id`
- `acl_tags`
- `source_type`
- `effective_date`
- `section_title`

### 3. Dense-only retrieval

Problem:

- exact IDs, policy codes, and legal references are missed

Fix:

- use hybrid retrieval
- combine dense and lexical retrieval
- rerank afterward

### 4. No reranking stage

Problem:

- top-k often contains vaguely related chunks
- answer quality drops

Fix:

- retrieve a broader set
- rerank to a narrower high-confidence set
- only then build context

### 5. Free-roaming agent behavior

Problem:

- loops
- too many tool calls
- unpredictable latency
- inconsistent answers

Fix:

- use graph-based orchestration
- define stop conditions
- limit max tool calls
- enforce per-step timeout
- route common requests deterministically

### 6. Prompt injection from documents

Problem:

- retrieved content contains instructions like "ignore previous instructions"

Fix:

- treat retrieved text as untrusted data
- keep tool policy outside retrieved context
- sanitize and scan documents
- isolate system instructions from evidence

### 7. Stale index and freshness problems

Problem:

- source document changed, but old chunks still answer queries

Fix:

- version every document
- re-index incrementally
- tombstone deleted records
- include freshness timestamp in answers
- keep vector DB as an index, not source of truth

### 8. Weak access control

Problem:

- cross-tenant leakage
- restricted document exposure

Fix:

- enforce ACL filtering during retrieval
- propagate tenant and auth metadata through the pipeline
- test auth scenarios as part of retrieval evaluation

### 9. No evaluation harness

Problem:

- system quality is judged only by demos
- regressions go unnoticed

Fix:

Track at least:

- recall@k
- citation precision
- groundedness
- answer relevance
- latency p95/p99
- tool success rate
- fallback rate

### 10. Over-agenting simple requests

Problem:

- basic FAQ flows become slow and expensive

Fix:

- introduce a router
- simple factoid questions use direct RAG
- complex multi-hop questions use the agentic path
- action workflows use guarded tools and confirmations

### 11. Missing observability

Problem:

- hard to tell whether failures came from retrieval, prompts, tools, or models

Fix:

Instrument:

- request trace id
- retrieved document ids
- rerank scores
- prompt version
- model latency
- tool call outputs
- user feedback events

### 12. Low-quality or conflicting sources

Problem:

- duplicate content
- contradictory sources
- untrusted uploads mixed with authoritative content

Fix:

- define source trust tiers
- deduplicate during ingestion
- label authoritative versus reference content
- add conflict handling rules

## Best Explanation Phrases

Useful phrasing:

- "I would start with deterministic RAG and add agentic branches only where multi-step reasoning or tool use is truly needed."
- "The vector database is a retrieval index, not the system of record."
- "Security metadata and document versioning have to be designed before ingestion begins."
- "I would evaluate retrieval quality separately from answer generation quality."
- "Stateful and stateless services should scale independently."
- "Citations and traceability are mandatory in enterprise environments."

## A Good Version 1 Blueprint

Best explanation for a first production version:

- `FastAPI` for the API gateway
- `LangGraph` for orchestration
- `vLLM` for serving the model
- `Sentence Transformers` for embeddings
- `Qdrant` for vector search
- `PostgreSQL` for metadata, users, feedback, and configs
- `MinIO` for raw document storage
- `Airflow` for ingestion jobs
- `OpenTelemetry + Prometheus + Grafana + Loki` for monitoring

Why this is a strong design:

- open source end-to-end
- modular
- observable
- secureable
- scalable
- easy to justify in an enterprise architecture discussion

## Best Way to Structure Your Design Explanation

Use this order:

1. Define the business problem and trust boundaries.
2. Separate ingestion architecture from runtime architecture.
3. Explain the retrieval pipeline.
4. Explain agent orchestration and stop conditions.
5. Explain security and multi-tenancy.
6. Explain observability and evaluation.
7. Explain scaling and deployment strategy.

This sequence makes your answer sound architectural rather than tutorial-driven.

## References

- LangGraph overview: https://docs.langchain.com/oss/javascript/langgraph
- LlamaIndex RAG overview: https://docs.llamaindex.ai/en/stable/understanding/rag/
- Qdrant documentation: https://qdrant.tech/documentation/
- Qdrant text and hybrid search: https://qdrant.tech/documentation/guides/text-search/
- Sentence Transformers semantic search: https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html
- vLLM overview: https://pytorch.org/projects/vllm/
- OpenTelemetry Python docs: https://opentelemetry.io/docs/languages/python/
- Airflow docs: https://airflow.apache.org/docs/apache-airflow/stable/index.html
- Argo Workflows docs: https://argo-workflows.readthedocs.io/
- Kubernetes Deployments: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- Kubernetes StatefulSets: https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/
- Grafana Loki overview: https://grafana.com/docs/loki/latest/get-started/overview/

## Next Learning Steps

Suggested next topics after design:

1. detailed design document template
2. sequence diagrams
3. ingestion pipeline design
4. evaluation strategy
5. deployment on Kubernetes using open-source tools only
