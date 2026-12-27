# KG Quality, Coverage & Freshness Report

- **Overall Gate Status:** **PASS**
- **Reference Timestamp (UTC):** `2026-12-26T23:59:59+00:00`
- **Freshness SLA Threshold:** <= 30 days

| Dimension | Measured Value | Target / Gate | Status |
| :--- | :---: | :---: | :---: |
| Partitioned Store Size | 3490 quads (`ont=1039`, `gold=2137`, `cycles=193`, `quar=121`) | 4 named graphs | PASS |
| SHACL Gold Conformance (`FIN-01..12`) | True | `True` (0 violations) | PASS |
| Provenance Coverage (`prov:generatedAtTime` + `sourceSystem`) | 100.0% | 100.0% | PASS |
| Freshness Age (mean / max) | 4.56d / 6.58d | <= 30d | PASS |
| Entity Resolution (P / R / F1) | 1.0 / 1.0 / 1.0 | F1 >= 0.95 | PASS |
| MDM Golden Record ExtID Coverage | 100.0% (20 entities) | 100.0% | PASS |
| `owl:sameAs` Leakage (`gold` + `audit`) | 0 | 0 | PASS |
| MDM Survivorship Conflicts Audited | 14 | logged | PASS |
| Quarantine Isolation (LE / Fac / NLP Cov) | 2 / 1 / 3 | isolated | PASS |
| SKOS Bilingual (`@en`/`@de`) Coverage | 100.0% (21 concepts) | 100.0% | PASS |
