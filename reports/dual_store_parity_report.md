# Dual-Store Parity Report (SPARQL 1.1 vs. Neo4j Cypher)

- **Execution Mode:** Live Neo4j 5 Bolt (`neo4j:5-community`)
- **Queries Matched:** **25 / 25**
- **Cypher Lint Errors:** 0

| Query | SPARQL Rows | Cypher / LPG Rows | Exact Ordered Parity |
| :--- | :---: | :---: | :---: |
| `cq_01_direct_shareholders` | 30 | 30 | **PASS** |
| `cq_02_four_layer_ubo_chain` | 1 | 1 | **PASS** |
| `cq_03_all_natural_person_ubos` | 27 | 27 | **PASS** |
| `cq_04_effective_stakes_over_25_pct` | 27 | 27 | **PASS** |
| `cq_05_dual_class_voting_vs_capital` | 4 | 4 | **PASS** |
| `cq_06_hidden_circular_ownership` | 3 | 3 | **PASS** |
| `cq_07_group_exposure_eur` | 4 | 4 | **PASS** |
| `cq_08_group_exposure_incl_audit` | 5 | 5 | **PASS** |
| `cq_09_collateral_coverage_by_facility` | 13 | 13 | **PASS** |
| `cq_10_exposure_by_jurisdiction` | 5 | 5 | **PASS** |
| `cq_11_exposure_by_currency` | 4 | 4 | **PASS** |
| `cq_12_spv_vs_holdco_exposure` | 3 | 3 | **PASS** |
| `cq_13_sanctioned_entities_and_persons` | 2 | 2 | **PASS** |
| `cq_14_sanction_contagion_risk` | 2 | 2 | **PASS** |
| `cq_15_guarantor_blast_radius` | 6 | 6 | **PASS** |
| `cq_16_path_to_sanctioned_party` | 2 | 2 | **PASS** |
| `cq_17_high_risk_counterparties` | 4 | 4 | **PASS** |
| `cq_18_eu_jurisdiction_rollups` | 9 | 9 | **PASS** |
| `cq_19_all_accepted_covenants` | 7 | 7 | **PASS** |
| `cq_20_breached_facilities_by_exposure` | 2 | 2 | **PASS** |
| `cq_21_covenant_provenance_lineage` | 2 | 2 | **PASS** |
| `cq_22_quarantined_anomalies_audit` | 3 | 3 | **PASS** |
| `cq_23_zero_sameas_mdm_audit` | 0 | 0 | **PASS** |
| `cq_24_mdm_conflicts_and_external_ids` | 14 | 14 | **PASS** |
| `cq_25_skos_spv_disambiguation` | 4 | 4 | **PASS** |
