# ADR-02: Autonomous Entity vs. Role Pattern & N-ary Temporal Ownership

## Status
Accepted (v1.0.0)

## Context
Modeling `Borrower`, `Guarantor`, `Shareholder`, or `UltimateBeneficialOwner` as subclasses of `LegalEntity` or `NaturalPerson` conflates persistent identity with transient contractual context. Similarly, binary edges alone cannot store share class, voting vs. capital percentages, or validity dates.

## Decision
1. **Strict Disjointness:** `fibo-be-le-lp:LegalEntity`, `fibo-fnd-aap-ppl:NaturalPerson`, and `fibo-fnd-pty-rl:Role` are declared pairwise disjoint (reinforced by `owl:AllDisjointClasses` across core classes).
2. **Contextual Roles:** Parties play explicit role instances (`BorrowerRole`, `LenderRole`, `GuarantorRole`, `ShareholderRole`, `UltimateBeneficialOwnerRole`) via `fibo-fnd-pty-rl:playsRole` / `isPlayedBy` and `cmkg:inContextOf`.
3. **UBO Restriction:** `UltimateBeneficialOwnerRole` restricts `isPlayedBy` with `owl:allValuesFrom NaturalPerson` in OWL 2 DL and is additionally enforced by SHACL `FIN-10` under closed-world validation.
4. **N-ary Reified Ownership:** `cmkg:EquityHolding` captures `hasHolder`, `holdsShareInEntity`, `ownershipPercentage`, `votingRightsPercentage`, `shareClass`, `effectiveDate`, and `terminationDate`, while direct `cmkg:holdsEquityIn` (`owl:IrreflexiveProperty`) supports fast path traversals and cycle detection (`FIN-03`).

## Consequences
- **Positive:** Dual-class voting discrepancies (`NP_03`: `60%` capital vs. `75%` voting) and temporal terminations are represented accurately without polluting party identities.
- **Trade-off:** Ownership queries traverse an extra hop through `EquityHolding` compared to direct weighted edges, mitigated by explicit anchoring and index constraints in Neo4j/SPARQL.