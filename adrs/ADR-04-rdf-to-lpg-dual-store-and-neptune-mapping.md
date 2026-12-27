# ADR-04: Deterministic RDF-to-LPG Projection, Dual-Store Parity & Neptune Portability

## Status
Accepted (v1.0.0)

## Context
Regulatory governance and OWL/SHACL/SWRL compliance naturally fit W3C RDF triple/quad stores (`Oxigraph`, `GraphDB`, `Stardog`), while low-latency interactive traversals and operational engineering teams frequently rely on Labeled Property Graphs (`Neo4j`, `Amazon Neptune`).

## Decision
1. **Single Source of Truth:** `data/graphs/cmkg_store.nq` (`3,490` quads across `ontology`, `gold`, `audit:cycles`, and `quarantine`) is the authoritative release artifact.
2. **Deterministic Projection (`rdf_to_neo4j.py`):** Projects typed RDF nodes and relationships into `310` LPG nodes and `802` edges (`21` domain labels, `23` relationship types), preserving `graphScope` on every node and edge so partition boundaries remain enforceable in Cypher.
3. **Portability Exports:** `stardog_virtual_graph.sms` exposes the SQL schema to Stardog Virtual Graphs, and `neptune_bulk_export.py` writes Amazon Neptune CSV loader files (`vertices.csv`, `edges.csv`).
4. **Automated Parity Contract:** `parity_engine.py` and `test_dual_store_parity.py` verify identical ordered result sets for all `25` competency queries between SPARQL 1.1 and Neo4j Cypher / LPG snapshot mirror.

## Consequences
- **Positive:** Eliminates silent drift between semantic compliance reporting and operational graph APIs; supports vendor portability across Oxigraph, Neo4j, Stardog, and Neptune.
- **Trade-off:** Read-side dual-store projection runs as a versioned batch sync rather than distributed two-phase online commits.