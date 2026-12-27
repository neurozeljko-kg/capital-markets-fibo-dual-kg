# ADR-01: Offline MIREOT Modularization of FIBO

## Status
Accepted (v1.0.0)

## Context
Full EDM Council FIBO pulls hundreds of transitive OWL imports over HTTP. In automated CI pipelines, Protégé offline review, and restricted banking environments, remote import chains cause flaky builds, multi-minute HermiT reasoning timeouts, and unrequested vocabulary sprawl.

## Decision
Extract a self-contained **MIREOT** subset into `ontology/fibo_mireot.ttl`:
- **35 classes** and **25 properties** (`18` object, `7` data) spanning `FND`, `BE`, `FBC`, and `LOAN`.
- Original `spec.edmcouncil.org` IRIs and `rdfs:isDefinedBy` provenance links are preserved verbatim.
- `ontology/catalog-v001.xml` and `tests/owl-negative/catalog-v001.xml` map every local `owl:imports` IRI for deterministic offline resolution in Protégé and `ROBOT`.
- Project label `fibo-fnd-aap-ppl:NaturalPerson` is explicitly documented via `rdfs:comment` as corresponding to EDM Council FIBO's `People/Person` class for alignment transparency.

## Consequences
- **Positive:** Zero network dependency in CI/Protégé; fast HermiT consistency checks; narrow, auditable T-Box surface.
- **Trade-off:** Introducing new FIBO domains (e.g., `DER` derivatives or `SEC` equities) requires deliberate MIREOT additions rather than automatic import inheritance.