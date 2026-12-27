# ADR-05: SPARQL 1.1 vs. Cypher Strategy for Multi-Layer UBO Recursion & Optimization

## Status
Accepted (v1.0.0)

## Context
UBO discovery requires multiplying fractional ownership percentages along multi-hop paths (e.g., `NP_01 -> LE_01 -> LE_02 -> LE_03 -> LE_04 = 31.40%`), while cycle auditing requires unbounded reachability (`holdsEquityIn+`). Unanchored patterns trigger severe Cartesian blowups in Python-based RDF engines.

## Decision
1. **Cycle Detection:** Use SPARQL property path `cmkg:holdsEquityIn+` (`cq_06`, SHACL `FIN-03`) and bounded Cypher variable-length path `[:HOLDS_EQUITY_IN*1..6]` over the isolated `audit:cycles` partition.
2. **Weighted Ownership Aggregation:** Use explicit 1–4 hop `UNION` / `UNION ALL` branches with acyclicity filters (`?e1 != ?e2`, etc.) and anchored starting patterns (`?person a NaturalPerson`, `BIND(...)`) in `cq_04` rather than letting query planners join redundant `rdf:type` patterns first.
3. **SPARQL 1.1 Scoping Rule:** Place `VALUES` currency/term lookup tables and cross-variable `FILTER (STR(...) = STR(...))` predicates outside `GRAPH { ... }` blocks so bottom-up evaluation stays identical across `rdflib`, `Oxigraph`, `GraphDB`, and `Apache Jena`.

## Consequences
- **Positive:** On `BM-01` (3-layer UBO path), removing unanchored `rdf:type` pre-joins reduced median `rdflib` execution time from `3,998.61 ms` to `6.61 ms` (**`604.93x` speedup**).
- **Trade-off:** Fixed-depth `UNION` branches cover up to 4 corporate layers in `cq_04`; deeper corporate trees (`>4` layers) are handled via recursive CTEs in DuckDB SQL (`build_medallion.py`) or iterative traversal in `HybridGraphRAGEngine`.