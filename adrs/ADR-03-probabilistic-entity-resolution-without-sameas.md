# ADR-03: Two-Stage Entity Resolution & MDM Survivorship Without `owl:sameAs`

## Status
Accepted (v1.0.0)

## Context
Financial counterparty records arrive from authoritative registries (`GLEIF`, `OFAC_EU_List`, `CoreBanking`) alongside noisy secondary feeds (`CRM_Legacy`, `Bloomberg`). Using `owl:sameAs` to reconcile duplicates merges conflicting attributes (e.g., `ACTIVE` vs. `IN_LIQUIDATION`), destroys source provenance, and risks reasoning explosions across transitive chains.

## Decision
Implement a two-stage pipeline in `ingestion/entity_resolution/`:
1. **Stage 1 — Deterministic Matching:** Exact key match on ISO 17442 `LEI` (`confidence=1.0`) or `BIC` (`confidence=0.99`).
2. **Stage 2 — Blocked Probabilistic Matching:** Jurisdiction-blocked scoring combining **Symmetric Monge-Elkan** (`0.40`), **Soft Token Jaccard** with token Jaro-Winkler `>= 0.90` (`0.45`), and jurisdiction agreement (`0.15`), routing records into:
   - `>= 0.88` → `AUTO_MERGE_PROBABILISTIC`
   - `0.50–0.87` → `HUMAN_REVIEW`
   - `< 0.50` → `NO_MATCH_NEW_ENTITY`
3. **MDM Survivorship & External Identifiers:** Secondary IDs attach to one canonical Golden Record URI as `cmkg:ExternalIdentifier` nodes carrying `erMatchConfidence` and `erMatchMethod`. Disagreements are resolved by `SOURCE_PRIORITY` (`GLEIF=1`, `CoreBanking=2`, `Bloomberg=3`, `CRM_Legacy=4`) and persisted as `cmkg:MDMConflictRecord` audit nodes.
4. **Hard Guardrail:** SHACL `FIN-11` rejects any Golden Record carrying an `owl:sameAs` link (`cq_23` asserts `0` occurrences in Gold + Audit).

## Consequences
- **Positive:** Achieves `P=1.0 / R=1.0 / F1=1.0` (`12` auto-merged, `3` human review, `3` unmatched) and audits `14` cross-source attribute conflicts while preserving reversible lineage.
- **Trade-off:** Threshold calibration (`0.88` / `0.50`) must be re-evaluated periodically when onboarding larger multilingual registries (e.g., via Splink blocking at millions of rows).