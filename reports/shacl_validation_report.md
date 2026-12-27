# SHACL Validation Report (`FIN-01` – `FIN-12`)

- **Gold + Ontology Store Conformance:** **PASS (0 violations)**
- **Shapes Count:** 12 (`FIN-01`..`FIN-12`, SHACL Core + SHACL-SPARQL)

## Valid Fixtures (`tests/shacl-valid/`)

| Fixture | Conforms |
| :--- | :---: |
| `val_01_valid_entity_and_mdm.ttl` | **True** |
| `val_02_valid_secured_facility.ttl` | **True** |
| `val_03_valid_small_unsecured_facility.ttl` | **True** |
| `val_04_valid_covenant_provenance.ttl` | **True** |
| `val_05_valid_natural_person_ubo.ttl` | **True** |

## Isolated Negative Fixtures (`tests/shacl-invalid/`)

| Fixture | Expected Rule | Violations | Isolated & `sh:Violation` |
| :--- | :---: | :---: | :---: |
| `inv_01_fin01_ownership_over_100.ttl` | `[FIN-01]` | 1 | **PASS** |
| `inv_02_fin02_invalid_lei.ttl` | `[FIN-02]` | 1 | **PASS** |
| `inv_03_fin03_circular_ownership.ttl` | `[FIN-03]` | 3 | **PASS** |
| `inv_04_fin04_dissolved_borrower.ttl` | `[FIN-04]` | 1 | **PASS** |
| `inv_05_fin05_invalid_currency.ttl` | `[FIN-05]` | 1 | **PASS** |
| `inv_06_fin06_chronological_violation.ttl` | `[FIN-06]` | 1 | **PASS** |
| `inv_07_fin07_covenant_low_confidence.ttl` | `[FIN-07]` | 1 | **PASS** |
| `inv_08_fin08_percentage_out_of_bounds.ttl` | `[FIN-08]` | 2 | **PASS** |
| `inv_09_fin09_unsecured_high_value_facility.ttl` | `[FIN-09]` | 1 | **PASS** |
| `inv_10_fin10_legal_entity_ubo.ttl` | `[FIN-10]` | 1 | **PASS** |
| `inv_11_fin11_mdm_golden_sameas.ttl` | `[FIN-11]` | 1 | **PASS** |
| `inv_12_fin12_missing_freshness_provenance.ttl` | `[FIN-12]` | 2 | **PASS** |
