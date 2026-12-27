# ADR-06: Medallion Lakehouse Ingestion & Ontology-Guided Hybrid GraphRAG

## Status
Accepted (v1.0.0)

## Context
Flat vector chunking struggles on capital markets questions requiring multi-hop ownership math, currency-normalized group aggregation, SWRL risk propagation, or partition-scoped quarantine awareness. At the same time, feeding raw banking tables straight into RDF contaminates the knowledge graph with invalid LEIs, oversubscribed equity totals, and dissolved borrowers.

## Decision
1. **Medallion Lakehouse (`lakehouse/`):** Stage raw SQL/CSV inputs into Bronze Parquet (`DuckDB`), isolate data-quality anomalies in Silver (`23` clean / `2` quarantined entities; `14` clean / `1` quarantined facility), run ER/MDM survivorship, and materialize Gold exposure/entity Parquet tables before RDF compilation.
2. **Unstructured Ingestion Gate (`covenant_extractor.py`):** Every extracted covenant passes entity/facility resolution and `pyshacl` (`FIN-07`, `FIN-12`) before entering Gold; failed candidates (`COV_Q1`–`COV_Q3`) are persisted in `covenant_quarantine.json`.
3. **Hybrid GraphRAG (`retrieval/hybrid_graphrag.py`):** Combine TF-IDF vector seed chunks with deterministic entity/SKOS linking and partitioned named-graph traversal, returning grounded facts alongside document/graph provenance URIs.

## Consequences
- **Positive:** Over the 20-question multi-hop benchmark (`reports/graphrag_eval_report.md`), Hybrid GraphRAG achieved `100.0%` mean required fact recall vs. `18.4%` for the Vector-Only TF-IDF baseline.
- **Trade-off:** The evaluation measures deterministic structural recall over a synthetic corpus; production deployment should pair this graph retriever with dense neural embeddings, an upstream calibrated LLM/NER extractor, and JWT-scoped API authorization.