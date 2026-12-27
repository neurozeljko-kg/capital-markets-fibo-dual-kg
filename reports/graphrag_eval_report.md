# Retrieval Evaluation: Vector-Only RAG vs. Ontology-Guided Hybrid GraphRAG

- **Questions Evaluated:** 20 multi-hop capital markets queries
- **Baseline:** TF-IDF cosine similarity (`top_k=3`) over raw credit agreements + flat entity cards (no graph traversal or SWRL inference)
- **Hybrid GraphRAG:** Vector seeds + entity/SKOS linking + partitioned named-graph traversal (`ontology` / `gold` / `audit:cycles` / `quarantine`)

> **Scope Note:** Deterministic specification benchmark over the synthetic CMKG corpus and corpus-specific queries — measures multi-hop structural recall and provenance grounding rather than open-world LLM fluency.

## Summary Metrics

| Metric | Vector-Only Baseline | Hybrid GraphRAG | Delta |
| :--- | :---: | :---: | :---: |
| Mean Required Fact Recall | 18.4% | **100.0%** | +81.6 pp |
| Exact Multi-Hop Hit Rate | 0/20 (0.0%) | **20/20 (100.0%)** | +20 |
| Provenance Citation Rate | 65.0% | **100.0%** | +35.0 pp |

## Per-Question Breakdown

| ID | Category | Vector Recall | Hybrid Recall | Vector Exact | Hybrid Exact |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `GR-01` | 4-Layer UBO | 0% | 100% | MISS | **PASS** |
| `GR-02` | Multi-Hop Ownership | 25% | 100% | MISS | **PASS** |
| `GR-03` | Sanction Contagion | 20% | 100% | MISS | **PASS** |
| `GR-04` | Sanction Ownership | 0% | 100% | MISS | **PASS** |
| `GR-05` | SWRL Risk Aggregation | 0% | 100% | MISS | **PASS** |
| `GR-06` | Covenant Breach Exposure | 0% | 100% | MISS | **PASS** |
| `GR-07` | Group Aggregation | 0% | 100% | MISS | **PASS** |
| `GR-08` | Group Aggregation | 0% | 100% | MISS | **PASS** |
| `GR-09` | Dual-Class Voting | 0% | 100% | MISS | **PASS** |
| `GR-10` | Circular Cycle Audit | 0% | 100% | MISS | **PASS** |
| `GR-11` | Audit Scope Exposure | 33% | 100% | MISS | **PASS** |
| `GR-12` | Quarantine Isolation | 0% | 100% | MISS | **PASS** |
| `GR-13` | Dissolved Borrower | 0% | 100% | MISS | **PASS** |
| `GR-14` | NLP Covenant Gate | 33% | 100% | MISS | **PASS** |
| `GR-15` | Covenant Provenance | 75% | 100% | MISS | **PASS** |
| `GR-16` | Covenant Provenance | 25% | 100% | MISS | **PASS** |
| `GR-17` | Guarantor Blast Radius | 40% | 100% | MISS | **PASS** |
| `GR-18` | SKOS Hierarchy Rollup | 33% | 100% | MISS | **PASS** |
| `GR-19` | MDM Survivorship | 50% | 100% | MISS | **PASS** |
| `GR-20` | SKOS & Zero sameAs | 33% | 100% | MISS | **PASS** |
