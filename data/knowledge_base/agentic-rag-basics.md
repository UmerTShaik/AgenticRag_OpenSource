# Agentic RAG Basics

Agentic RAG extends traditional retrieval-augmented generation by allowing the system to plan, retrieve evidence, use tools, validate information, and decide whether enough evidence exists before answering.

A production system should not use the full agent path for every request. Simple greetings or fact lookups may use direct routing or simple retrieval, while complex enterprise questions may use multi-step retrieval and tool execution.

The most common architecture separates ingestion from runtime. Ingestion extracts, parses, chunks, enriches metadata, embeds, and indexes content. Runtime focuses on routing, retrieval, reranking, evidence assembly, and grounded response generation.
