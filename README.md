<div align="center">

<h1>Capital Markets FIBO Dual-KG (<code>CMKG</code>)</h1>

<h3><em>FIBO MIREOT · DuckDB Medallion Lakehouse · Two-Stage ER &amp; MDM (Zero <code>owl:sameAs</code>) · Unstructured Covenant Gate<br/>DL-Safe SWRL · SHACL (<code>FIN-01</code>–<code>FIN-12</code>) · Live GraphDB / Oxigraph + Neo4j Aura Dual-Store Parity (<code>25/25</code>) · Hybrid GraphRAG</em></h3>

<br />

[![6-Stage CI](https://img.shields.io/github/actions/workflow/status/neurozeljko-kg/capital-markets-fibo-dual-kg/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=6-STAGE%20CI)](https://github.com/neurozeljko-kg/capital-markets-fibo-dual-kg/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B%20(3.12.7)-3776AB?style=for-the-badge&logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/Lakehouse-DuckDB%20%2B%20Parquet-FFF000?style=for-the-badge&logo=duckdb&logoColor=0A0F1E)
![GraphDB](https://img.shields.io/badge/RDF-GraphDB%2011.5%20%7C%20Oxigraph-0E8A92?style=for-the-badge&logo=ontotext&logoColor=white)
![Neo4j](https://img.shields.io/badge/Cypher-Neo4j%20Aura%20%2F%205-4581C3?style=for-the-badge&logo=neo4j&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI%20%2B%20Pydantic%20v2-009688?style=for-the-badge&logo=fastapi&logoColor=white)

<br />

![FIBO](https://img.shields.io/badge/FIBO%20MIREOT-35%20Classes%20%7C%2025%20Props-5B3E96?style=for-the-badge)
![OWL 2 DL](https://img.shields.io/badge/OWL%202%20DL-Prot%C3%A9g%C3%A9%20%2B%20HermiT-7C3AED?style=for-the-badge)
![SWRL](https://img.shields.io/badge/SWRL-7%20DL--Safe%20Rules-2563EB?style=for-the-badge)
![SHACL](https://img.shields.io/badge/SHACL-12%2F12%20Isolated%20Shapes-0891B2?style=for-the-badge)
![SKOS](https://img.shields.io/badge/SKOS-4%20Schemes%20%7C%20%40en%20%40de-4F46E5?style=for-the-badge)
![Mappings](https://img.shields.io/badge/Mappings-R2RML%20%7C%20YARRRML%20%7C%20SMS2-D97706?style=for-the-badge)
![Neptune](https://img.shields.io/badge/Cloud-AWS%20Neptune%20CSV-FF9900?style=for-the-badge&logo=amazonaws&logoColor=0A0F1E)

<br />

![Parity](https://img.shields.io/badge/Live%20Neo4j%20Parity-25%2F25%20Exact-10B981?style=flat-square)
![ER F1](https://img.shields.io/badge/Entity%20Resolution-P%3D1.0%20%7C%20R%3D1.0%20%7C%20F1%3D1.0-10B981?style=flat-square)
![No SameAs](https://img.shields.io/badge/owl%3AsameAs%20Policy-0%20Links%20Enforced-059669?style=flat-square)
![GraphRAG](https://img.shields.io/badge/Hybrid%20GraphRAG-100.0%25%20vs%2018.4%25%20Recall-10B981?style=flat-square)
![Speedup](https://img.shields.io/badge/BM--01%20Speedup-629.76x-F59E0B?style=flat-square)
![Freshness](https://img.shields.io/badge/KG%20Freshness-PASS%20(6.58d%20%2F%2030d)-10B981?style=flat-square)
![Pytest](https://img.shields.io/badge/Pytest-6%2F6%20Passed-10B981?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-D4A017?style=flat-square)

<br />

<img src="docs/images/05_neo4j_aura_ubo_and_sanction.png" alt="Live Neo4j AuraDB Free Query output displaying the 4-layer cross-border UBO chain and sanction contagion path" width="100%" />

<sub><em>Live <strong>Neo4j AuraDB Free</strong> (<code>Instance01</code>) Query verification: 4-layer cross-border UBO chain (<code>NP_01 → LE_01 → LE_02 → LE_03 → LE_04</code>) and sanction contagion path (<code>NP_09 → LE_10 ← FAC_05 → LE_09</code>) projected deterministically from <code>data/graphs/cmkg_store.nq</code> — 9 nodes, 7 relationships, multi-label SWRL risk tags intact.</em></sub>

<br /><br />

<a href="#-executive-snapshot"><b>Snapshot</b></a> ·
<a href="#-live-tool-evidence-protégé--graphdb-1153--neo4j-aura"><b>Live Evidence</b></a> ·
<a href="#-engineering-thesis"><b>Thesis</b></a> ·
<a href="#-system-architecture"><b>Architecture</b></a> ·
<a href="#-medallion-lakehouse--group-exposure"><b>Lakehouse &amp; Exposure</b></a> ·
<a href="#-data-governance-ermdm-covenants--shacl"><b>Governance &amp; SHACL</b></a> ·
<a href="#-fibo-mireot-ontology-skos--dl-safe-swrl"><b>FIBO &amp; SWRL</b></a> ·
<a href="#-dual-store-parity--query-optimization"><b>Parity &amp; Benchmarks</b></a> ·
<a href="#-hybrid-graphrag-vs-vector-only-evaluation"><b>GraphRAG</b></a> ·
<a href="#-fastapi-control-plane--enterprise-portability"><b>API &amp; Adapters</b></a> ·
<a href="#-6-stage-ci-pipeline--adrs"><b>CI &amp; ADRs</b></a> ·
<a href="#-explicit-non-goals--production-boundaries"><b>Non-Goals</b></a> ·
<a href="#-quickstart"><b>Quickstart</b></a>

</div>

---

## 📊 Executive Snapshot

Every metric below comes directly from automated verification scripts, live tool executions, and checked-in audit reports inside [`reports/`](reports/):

| Verified Dimension | Measured Result | Enforcing Artifact / Evidence |
| :--- | :---: | :--- |
| **Partitioned RDF Store** | **`3,490` quads** (`4` named graphs) | [`data/graphs/cmkg_store.nq`](data/graphs/cmkg_store.nq) (`ontology=1,039`, `gold=2,137`, `audit:cycles=193`, `quarantine=121`) |
| **FIBO MIREOT Subset** | **`35` classes / `25` properties** | [`ontology/fibo_mireot.ttl`](ontology/fibo_mireot.ttl) (`35/35` with `rdfs:isDefinedBy`, no remote transitive imports) |
| **OWL 2 DL Consistency** | **Consistent · `5/5` neg. rejected** | [`ontology/catalog-v001.xml`](ontology/catalog-v001.xml) · Protégé + HermiT (`neg_01`–`neg_05` in CI Stage 2) |
| **Entity Resolution & MDM** | **`P=1.0 / R=1.0 / F1=1.0`** (`14` conflicts, `0` `owl:sameAs`) | [`ingestion/entity_resolution/`](ingestion/entity_resolution/) · [`reports/entity_resolution_report.md`](reports/entity_resolution_report.md) |
| **Unstructured Covenant Gate** | **`7` accepted / `3` quarantined** (`10` candidates) | [`ingestion/unstructured/covenant_extractor.py`](ingestion/unstructured/covenant_extractor.py) + `pySHACL` (`FIN-07`, `FIN-12`) |
| **SHACL / SHACL-SPARQL Suite** | **`5/5` valid · `12/12` isolated violations** | [`rules/shapes.shacl.ttl`](rules/shapes.shacl.ttl) (`0` Gold violations; `3` `[FIN-03]` hits in `audit:cycles`) |
| **Dual-Store Parity (`SPARQL == Cypher`)** | **`25 / 25` exact ordered (`live_neo4j`)** | Neo4j Aura (`310` nodes, `802` edges) · [`reports/dual_store_parity_report.md`](reports/dual_store_parity_report.md) |
| **SPARQL Optimization (`BM-01`)** | **`4,068.28 ms → 6.46 ms` (`629.76x`)** | [`queries/benchmark_queries.py`](queries/benchmark_queries.py) · [`reports/query_optimization_benchmark.md`](reports/query_optimization_benchmark.md) |
| **Hybrid GraphRAG Recall (`20` Qs)** | **`100.0%` vs `18.4%` Vector-Only (`+81.6 pp`)** | [`retrieval/eval_graphrag.py`](retrieval/eval_graphrag.py) · [`reports/graphrag_eval_report.md`](reports/graphrag_eval_report.md) |
| **KG Quality & Freshness Gate** | **`PASS`** (`max age 6.58d <= 30d` SLA) | [`retrieval/kg_quality_evaluator.py`](retrieval/kg_quality_evaluator.py) · [`reports/kg_quality_freshness_report.md`](reports/kg_quality_freshness_report.md) |
| **Automated Test Suite** | **`6 / 6` passed (`pytest`, `13.83s`)** | [`tests/test_*.py`](tests/) (parity, ER, Hybrid GraphRAG, unstructured covenant gate) |

---

## 📸 Live Tool Evidence (Protégé · GraphDB 11.5.3 · Neo4j Aura)

All 7 screenshots in [`docs/images/`](docs/images/) were captured directly from real desktop and cloud graph engines loaded with this repository's actual artifacts — no synthetic mockups or AI-generated illustrations.

### 1. Protégé Desktop + HermiT Reasoner (`OWL 2 DL` Contradiction Proof)

| `tests/owl-negative/neg_01_legal_entity_as_ubo.ttl` — HermiT Inconsistent Ontology Explanation |
| :---: |
| <img src="docs/images/01_protege_neg01_hermit_explanation.png" alt="Protégé HermiT explanation rejecting LegalEntity playing UltimateBeneficialOwnerRole" width="96%" /> |
| <sub><strong>Verified contradiction (5 axioms):</strong> <code>InvalidUBORole isPlayedBy ShellHoldCo</code>, <code>UltimateBeneficialOwnerRole SubClassOf isPlayedBy only NaturalPerson</code>, <code>LegalEntity DisjointWith NaturalPerson</code>, <code>InvalidUBORole Type UltimateBeneficialOwnerRole</code>, and <code>ShellHoldCo Type LegalEntity</code>. Offline imports resolved via <code>tests/owl-negative/catalog-v001.xml</code>.</sub> |

### 2. Ontotext GraphDB 11.5.3 (`RDF4J 5.3.1-jakarta` — Partitions · Cycle · SPARQL 1.1)

| Named-Graph Partitioning (`Explore → Graphs overview`) | Hidden Circular Ownership (`Explore → Visual graph`) |
| :---: | :---: |
| <img src="docs/images/02_graphdb_graphs_overview.png" alt="GraphDB Graphs overview showing 4 physically separated named graphs plus default graph" width="100%" /> | <img src="docs/images/03_graphdb_visual_graph_cycle.png" alt="GraphDB Visual graph showing circular ownership cycle Orion to Cygnus to Vega to Orion" width="100%" /> |
| <sub><strong>4 isolated named graphs</strong> imported from <code>cmkg_store.nq</code> (<code>From data</code>): <code>urn:cmkg:graph:ontology:v1.0</code>, <code>gold:v1.0</code>, <code>quarantine:v1.0</code>, and <code>audit:cycles:v1.0</code> (plus empty default graph).</sub> | <sub><strong>Isolated <code>FIN-03</code> cycle</strong> inside <code>audit:cycles:v1.0</code>: <em>Orion Asset Management AG → Cygnus Offshore Holdings Ltd → Vega Structured Finance S.a r.l. → Orion Asset Management AG</em> via <code>holds equity in</code>.</sub> |

| 4-Layer Cross-Border UBO Trace (`SPARQL Query & Update` — `cq_02_four_layer_ubo_chain.rq`) |
| :---: |
| <img src="docs/images/04_graphdb_sparql_cq02_ubo.jpg" alt="GraphDB SPARQL query cq_02 returning effectivePct 31.4 in 0.1s" width="96%" /> |
| <sub><strong>Executed in <code>0.1s</code>:</strong> <code>cmkg:Person_NP_01</code> (<em>Dr. Heinrich Vogel</em>) → <code>Entity_LE_01</code> → <code>Entity_LE_02</code> → <code>Entity_LE_03</code> → <code>Entity_LE_04</code> (<em>RheinWerk Industrial GmbH</em>) = <strong><code>"31.4"^^xsd:decimal</code></strong> effective stake (<code>0.80 × 0.80 × 0.625 × 0.785</code>), scoped strictly to <code>GRAPH &lt;urn:cmkg:graph:gold:v1.0&gt;</code>.</sub> |

### 3. Neo4j AuraDB Free — Live Cloud Verification (`Instance01` · `310` nodes · `802` edges)

| Gold Group Exposure (`Table` — `cq_07_group_exposure_eur.cypher`) | Combined Risk Cluster (`Graph` — Breaches + Contagion + Cycle) |
| :---: | :---: |
| <img src="docs/images/06_neo4j_aura_cypher_cq07.png" alt="Neo4j Aura Cypher cq_07 returning EUR-normalized group exposure for 4 Gold corporate groups" width="100%" /> | <img src="docs/images/07_neo4j_aura_risk_cluster.png" alt="Neo4j Aura combined risk cluster showing covenant breaches, sanction contagion, and circular ownership cycle" width="100%" /> |
| <sub><strong>Exact SPARQL == Live Cypher parity:</strong> <code>Group_GRP_04</code> <strong><code>74055000.0</code></strong> (4 fac), <code>Group_GRP_03</code> <strong><code>54200000.0</code></strong> (3 fac), <code>Group_GRP_01</code> <strong><code>52000000.0</code></strong> (3 fac), <code>Group_GRP_02</code> <strong><code>42500000.0</code></strong> (3 fac). Quarantined <code>FAC_15</code> and audit <code>GRP_05</code> excluded by <code>graphScope: 'gold'</code>.</sub> | <sub><strong>3 simultaneous risk topologies in one Aura query:</strong> both breached <code>NetDebtToEBITDA</code> covenants (<em>Meridian Container</em> &amp; <em>Alpine BioFuels</em>), sanction contagion (<em>Viktor Morozov → Volga Trade ← NordStern SPV → NordStern Funding</em>), and the 3-entity ownership cycle (bottom).</sub> |

---

## 🎯 Engineering Thesis

Institutional credit risk, AML/KYC, and counterparty governance routinely break down inside flat relational schemas and naive vector-only RAG pipelines because financial risk **propagates across graph structure**:

1. **Multi-layer cross-border ownership:** Ultimate Beneficial Ownership (UBO) requires multiplying fractional equity stakes across holding companies and SPVs spanning multiple jurisdictions (`CH → LU → IE → DE`).
2. **Hidden structural anomalies:** Circular shareholding loops (`Entity_X → Entity_Y → Entity_Z → Entity_X`), oversubscribed equity registers (`> 100%`), and active credit lines on dissolved borrowers pollute portfolio aggregates unless isolated upstream.
3. **Unstructured covenant obligations:** Maintenance covenants (`Net Debt / EBITDA <= 3.50x`) live inside free-text credit agreements and must pass entity resolution, provenance, and confidence gates before escalating risk.
4. **Epistemic identity collapse:** Reconciling noisy CRM/Bloomberg feeds with `owl:sameAs` silently merges conflicting attributes (`ACTIVE` vs. `IN_LIQUIDATION`) and erases source lineage.
5. **Dual-engine drift:** Compliance reporting written in RDF/SPARQL often diverges from operational traversal APIs written in Neo4j/Cypher unless both stores project from one canonical artifact and pass automated ordered-parity checks.

**`capital-markets-fibo-dual-kg`** addresses all five problems deterministically using open W3C and EDM Council standards — **FIBO (MIREOT)**, **R2RML / YARRRML / Stardog SMS2**, **SKOS (`@en`/`@de`)**, **PROV-O**, **OWL 2 DL**, **DL-safe SWRL**, **SHACL / SHACL-SPARQL**, **SPARQL 1.1 (`GraphDB` / `Oxigraph`)**, and **Cypher (`Neo4j 5` / `AuraDB`)** — over a **DuckDB/Parquet Medallion Lakehouse**, **probabilistic ER/MDM survivorship**, and an **ontology-guided Hybrid GraphRAG FastAPI service**.

---

## 🏗️ System Architecture

### End-to-End Ingestion, Governance & Serving Pipeline

```mermaid
flowchart LR
    SQL["schema.sql + seed_data.sql<br/>(25 LE, 12 NP, 35 Holdings, 15 Fac)"] --> BRZ["Bronze Parquet<br/>(DuckDB)"]
    CRM["messy_crm_feed.csv<br/>(18 CRM / Bloomberg rows)"] --> BRZ
    BRZ --> SLV["Silver SQL Quality Split<br/>(23 clean / 2 quar LE; 14 / 1 Fac)"]
    SLV --> ER["2-Stage ER &amp; MDM Survivorship<br/>(LEI/BIC + Monge-Elkan / Soft Jaccard)"]
    ER --> GLD["Gold Parquet + Golden Records<br/>(5 groups, 14 MDM conflicts)"]
    DOCS["5 Credit Agreements (.txt)<br/>(10 candidate covenants)"] --> NLP["covenant_extractor.py<br/>+ pySHACL Gate (FIN-07 / FIN-12)"]
    NLP -->|"7 accepted"| NQ["cmkg_store.nq<br/>(3,490 quads · 4 named graphs)"]
    NLP -->|"3 rejected"| CQUAR["covenant_quarantine.json<br/>(COV_Q1, COV_Q2, COV_Q3)"]
    GLD --> NQ
    NQ --> RDF["GraphDB 11.5 / Oxigraph<br/>(SPARQL 1.1)"]
    NQ --> PRJ["rdf_to_neo4j.py<br/>(310 nodes · 802 edges)"]
    PRJ --> NEO["Neo4j 5 / AuraDB<br/>(Cypher)"]
    PRJ --> NEP["Amazon Neptune Bulk CSV<br/>(vertices.csv, edges.csv)"]
    RDF --> API["FastAPI Control Plane<br/>(UBO · Exposure · Hybrid GraphRAG)"]
```

### Physical Named-Graph Isolation (`data/graphs/cmkg_store.nq` — `3,490` Quads)

```mermaid
flowchart TB
    ONT["urn:cmkg:graph:ontology:v1.0<br/>1,039 triples<br/>FIBO MIREOT · Core T-Box · Alignment · SKOS (@en/@de) · SWRL"]
    GOLD["urn:cmkg:graph:gold:v1.0<br/>2,137 triples<br/>Clean MDM Golden Records · SWRL Inferences · 0 SHACL Violations"]
    CYC["urn:cmkg:graph:audit:cycles:v1.0<br/>193 triples<br/>LE_21 → LE_22 → LE_23 → LE_21 · FAC_14 · 3 FIN-03 Violations"]
    QUAR["urn:cmkg:graph:quarantine:v1.0<br/>121 triples<br/>LE_24 (112% Equity) · LE_25 (INVALID-LEI-999) · FAC_15 (Dissolved)"]
    ONT -. "T-Box &amp; SWRL" .-> GOLD
    ONT -. "FIN-03 Audit" .-> CYC
    ONT -. "Quarantine Boundary" .-> QUAR
```

---

## 🏦 Medallion Lakehouse & Group Exposure

Raw relational tables ([`schema.sql`](ingestion/structured/schema.sql), [`seed_data.sql`](ingestion/structured/seed_data.sql)) and noisy external feeds ([`messy_crm_feed.csv`](ingestion/entity_resolution/messy_crm_feed.csv)) flow through **DuckDB / Parquet** ANSI SQL stages ([`lakehouse/build_medallion.py`](lakehouse/build_medallion.py), [`lakehouse/medallion_sql/`](lakehouse/medallion_sql/)) before RDF compilation:

| Layer | Materialized Artifacts (`data/lakehouse/`) | Counts &amp; Anomaly Isolation |
| :--- | :--- | :--- |
| **Bronze Parquet** | `corporate_groups`, `legal_entities`, `natural_persons`, `equity_holdings`, `credit_facilities`, `collaterals`, `messy_crm_feed` | `5` groups · `25` LE · `12` NP · `35` holdings · `15` facilities · `10` collaterals · `18` CRM rows |
| **Silver Clean / Quarantine** | `legal_entities_{clean,quarantine}`, `credit_facilities_{clean,quarantine}`, `equity_holdings_clean` | **`23` clean / `2` quar LE** (`LE_24`: `112%` equity, `LE_25`: `INVALID-LEI-999`) · **`14` clean / `1` quar Fac** (`FAC_15`: `Dissolved` borrower) |
| **Gold Parquet &amp; JSON** | `group_credit_exposure.parquet`, `golden_entities.{parquet,json}`, `er_mdm_summary.json` | `5` group exposure rows · `23` golden entity records · consumed by `build_rdf_store.py` |

### Portfolio Exposure &amp; Collateral Coverage (EUR Normalized)

| Corporate Group | Fac. | Exposure (EUR Eq.) | Relative Share | Collateral % | Partition &amp; Key Risk Motif |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **`GRP_04`** — Meridian Maritime Group | `4` | **`€74,055,000.00`** | `████████████` | `75.08%` | `gold:v1.0` · **`FAC_10` covenant breach (`4.65x > 4.00x`)** |
| **`GRP_03`** — Alpine BioEnergy Group | `3` | **`€54,200,000.00`** | `█████████░░░` | `65.79%` | `gold:v1.0` · **`FAC_07` covenant breach (`4.20x > 3.50x`)** · dual-class voting |
| **`GRP_01`** — RheinWerk Industrial Group | `3` | **`€52,000,000.00`** | `████████░░░░` | `73.08%` | `gold:v1.0` · **4-layer UBO `31.40%`** (`LE_24` `112%` quarantined) |
| **`GRP_02`** — NordStern Logistics Group | `3` | **`€42,500,000.00`** | `███████░░░░░` | `58.82%` | `gold:v1.0` · **Sanctioned guarantor `LE_10` → `LE_09` contagion** |
| **`GRP_05`** — Cygnus Structured Group | `1` | **`€9,540,000.00`** | `██░░░░░░░░░░` | `0.00%` | `audit:cycles:v1.0` · `FAC_14` (`CHF 9.0M`) · 3-entity loop |

**Exact FX normalization:** `EUR = 1.00`, `USD = 0.92`, `GBP = 1.17`, `CHF = 1.06`.
* **Gold-only portfolio (`13` active facilities):** **`€222,755,000.00`** (`€222.76M`) — breakdown: `EUR 159.5M` (`8` fac, `€159.50M`), `USD 38.0M` (`2` fac, `€34.96M`), `CHF 14.0M` (`1` fac, `€14.84M`), `GBP 11.5M` (`2` fac, `€13.455M`).
* **Including `audit:cycles` (`14` active facilities):** **`€232,295,000.00`** (`€232.30M`).
* **Excluded from both:** quarantined `FAC_15` (`€6.0M` on dissolved borrower `LE_25`).

---

## 🛡️ Data Governance: ER/MDM, Covenants &amp; SHACL

### 1. Two-Stage Entity Resolution &amp; MDM Survivorship (Zero `owl:sameAs`)

[`ingestion/entity_resolution/resolver.py`](ingestion/entity_resolution/resolver.py) reconciles `18` noisy CRM and Bloomberg rows ([`messy_crm_feed.csv`](ingestion/entity_resolution/messy_crm_feed.csv)) against Silver canonical entities **without emitting a single `owl:sameAs` link**.

* **Stage 1 — Deterministic Exact Keys:** ISO 17442 `LEI` (`confidence = 1.00`) or ISO 9362 `BIC` (`confidence = 0.99`).
* **Stage 2 — Jurisdiction-Blocked Probabilistic Score:**

$$S(a, b) = 0.40 \cdot \mathrm{SymMongeElkan}(a, b) + 0.45 \cdot \mathrm{SoftJaccard}_{\mathrm{JW} \ge 0.90}(a, b) + 0.15 \cdot \mathbb{I}[\mathrm{jurisdiction}(a) = \mathrm{jurisdiction}(b)]$$

| Disposition Bucket | Threshold Rule | Records | Representative Cases |
| :--- | :---: | :---: | :--- |
| **`AUTO_MERGE_DETERMINISTIC`** | Exact `LEI` / `BIC` | **`5`** (`27.8%`) | Exact key matches against GLEIF/BIC register |
| **`AUTO_MERGE_PROBABILISTIC`** | $S \ge 0.88$ | **`7`** (`38.9%`) | Typos (`Captial` ↔ `Capital`), plurals (`Line` ↔ `Lines`), Roman `I` ↔ `1`, suffix drift |
| **`HUMAN_REVIEW`** | $0.50 \le S < 0.88$ | **`3`** (`16.7%`) | `CRM_013`, `CRM_014`, `CRM_015` (distinct brand subsidiaries) |
| **`NO_MATCH_NEW_ENTITY`** | $S < 0.50$ | **`3`** (`16.7%`) | `CRM_016`, `CRM_017`, `CRM_018` |

* **MDM Survivorship ([`survivorship.py`](ingestion/entity_resolution/survivorship.py)):** Priority order `GLEIF / OFAC_EU_List / KYC_Registry (1) > CoreBanking (2) > Bloomberg (3) > CRM_Legacy (4)` with timestamp tie-breaking. Records **`14` `cmkg:MDMConflictRecord` audit nodes** (for example, `LE_04`: `GLEIF` `ACTIVE` overrides `CRM_Legacy` `IN_LIQUIDATION`).
* **Evaluated metrics:** `Precision = 1.0`, `Recall = 1.0`, `F1 = 1.0` over the synthetic evaluation feed (`cq_23_zero_sameas_mdm_audit` returns `0` rows).

### 2. Unstructured Covenant Extraction &amp; `pySHACL` Pre-Write Gate

All `5` synthetic credit agreements ([`ingestion/unstructured/raw_docs/`](ingestion/unstructured/raw_docs/)) pass entity/facility resolution and **`pySHACL` (`FIN-07`, `FIN-12`)** before entering Gold ([`covenant_extractor.py`](ingestion/unstructured/covenant_extractor.py)):

| Source Document | ID | Metric &amp; Threshold | Observed | Conf. | Gate Decision &amp; Effect |
| :--- | :---: | :--- | :---: | :---: | :--- |
| `doc_01_rheinwerk_fac01.txt` | `COV_01` | `NetDebtToEBITDA <= 3.50` | `2.85` | `0.96` | **Accepted** (Compliant) |
| `doc_01_rheinwerk_fac01.txt` | `COV_02` | `InterestCoverage >= 3.00` | `4.10` | `0.95` | **Accepted** (Compliant) |
| `doc_02_nordstern_spv_fac05.txt` | `COV_03` | `DebtServiceCoverage >= 1.25` | `1.40` | `0.93` | **Accepted** (Compliant) |
| `doc_02_nordstern_spv_fac05.txt` | **`COV_Q1`** | `LiquidityBufferRatio >= 1.10` | `1.05` | **`0.62`** | **Quarantined** (`FIN-07`: confidence `< 0.80`) |
| `doc_03_alpine_biofuels_fac07.txt` | **`COV_04`** | `NetDebtToEBITDA <= 3.50` | **`4.20`** | `0.97` | **Accepted** (**BREACHED** → `SWRL-03` → `LE_12`) |
| `doc_03_alpine_biofuels_fac07.txt` | `COV_05` | `InterestCoverage >= 2.50` | `2.90` | `0.94` | **Accepted** (Compliant) |
| `doc_04_meridian_container_fac10.txt` | **`COV_06`** | `NetDebtToEBITDA <= 4.00` | **`4.65`** | `0.95` | **Accepted** (**BREACHED** → `SWRL-03` → `LE_16`) |
| `doc_04_meridian_container_fac10.txt` | **`COV_Q2`** | `FAC_99` / *Phantom Shipping Ltd* | `2.50` | `0.91` | **Quarantined** (Unresolved entity/facility) |
| `doc_05_vega_spv_fac14.txt` | `COV_07` | `LeverageRatio <= 3.25` | `2.95` | `0.92` | **Accepted** (Compliant → `audit:cycles`) |
| `doc_05_vega_spv_fac14.txt` | **`COV_Q3`** | `LeverageRatio <= -1.50` | `2.10` | `0.89` | **Quarantined** (`FIN-07`: negative threshold) |

### 3. Complete SHACL Validation Matrix ([`rules/shapes.shacl.ttl`](rules/shapes.shacl.ttl) — `12` Shapes, `160` Triples)

| Rule ID | Kind | Enforced Constraint | Isolated Negative Fixture (`tests/shacl-invalid/`) | Hits (`sh:Violation`) |
| :--- | :---: | :--- | :--- | :---: |
| **`FIN-01`** | `SHACL-SPARQL` | Sum of active `ownershipPercentage` per `LegalEntity` `≤ 100.0%` | `inv_01_fin01_ownership_over_100.ttl` | `1` |
| **`FIN-02`** | `SHACL Core` | Exactly one ISO 17442 LEI matching `^[0-9A-Z]{18}[0-9]{2}$` | `inv_02_fin02_invalid_lei.ttl` | `1` |
| **`FIN-03`** | `SHACL-SPARQL` | Circular ownership detection via `cmkg:holdsEquityIn+` | `inv_03_fin03_circular_ownership.ttl` | `3` |
| **`FIN-04`** | `SHACL-SPARQL` | No `Active` `CreditFacility` on a `Dissolved` borrower | `inv_04_fin04_dissolved_borrower.ttl` | `1` |
| **`FIN-05`** | `SHACL Core` | ISO 4217 currency whitelist (`EUR`, `USD`, `GBP`, `CHF`) | `inv_05_fin05_invalid_currency.ttl` | `1` |
| **`FIN-06`** | `SHACL-SPARQL` | Chronology: `effectiveDate ≤ terminationDate / hasMaturityDate` | `inv_06_fin06_chronological_violation.ttl` | `1` |
| **`FIN-07`** | `SHACL Core` | Covenant `prov:wasDerivedFrom` IRI, conf `≥ 0.80`, threshold `> 0` | `inv_07_fin07_covenant_low_confidence.ttl` | `1` |
| **`FIN-08`** | `SHACL Core` | `ownershipPercentage` &amp; `votingRightsPercentage` strictly in `(0, 100]` | `inv_08_fin08_percentage_out_of_bounds.ttl` | `2` |
| **`FIN-09`** | `SHACL-SPARQL` | Facilities `> 5,000,000` require `Collateral` or `Guarantor` | `inv_09_fin09_unsecured_high_value_facility.ttl` | `1` |
| **`FIN-10`** | `SHACL-SPARQL` | `UltimateBeneficialOwnerRole` played exclusively by `NaturalPerson` | `inv_10_fin10_legal_entity_ubo.ttl` | `1` |
| **`FIN-11`** | `SHACL-SPARQL` | MDM Golden Record: priority + `≥1 ExternalIdentifier` + `0 owl:sameAs` | `inv_11_fin11_mdm_golden_sameas.ttl` | `1` |
| **`FIN-12`** | `SHACL Core` | Mandatory `prov:generatedAtTime` (`xsd:dateTime`) + `sourceSystem` | `inv_12_fin12_missing_freshness_provenance.ttl` | `2` |

*Valid suite (`tests/shacl-valid/`): **`5 / 5` `Conforms: True`** (`val_01`–`val_05`). Full report: [`reports/shacl_validation_report.md`](reports/shacl_validation_report.md).*

---

## 🧩 FIBO MIREOT Ontology, SKOS &amp; DL-Safe SWRL

| Module | Triples | Contents &amp; Modeling Discipline |
| :--- | :---: | :--- |
| [`ontology/fibo_mireot.ttl`](ontology/fibo_mireot.ttl) | `285` | Exact **`35` FIBO classes** (`FND 15`, `BE 10`, `FBC 9`, `LOAN 1`; all `35` carry `rdfs:isDefinedBy`) + **`18` object &amp; `7` data properties**; offline self-contained subset |
| [`ontology/core.ttl`](ontology/core.ttl) | `303` | Autonomous Entity vs. Role pattern, n-ary `EquityHolding` (capital vs. voting rights &amp; temporal validity), `ExternalIdentifier`, `MDMConflictRecord`, `AllDisjointClasses`, `FunctionalProperty` (`leiValue`), `IrreflexiveProperty` (`holdsEquityIn`), `TransitiveProperty` (`indirectlyControls`) |
| [`ontology/alignment.ttl`](ontology/alignment.ttl) | `78` | Offline MIREOT alignment to `Dublin Core Terms`, `schema.org` (`Organization`, `Person`, `LoanOrCredit`, `DigitalDocument`), and `PROV-O` |
| [`ontology/taxonomy.skos.ttl`](ontology/taxonomy.skos.ttl) | `198` | **`4` ConceptSchemes**, **`21` bilingual (`@en`/`@de`) concepts**, `0` `prefLabel` collisions (Jurisdictions, Instrument Types, Entity/SPV Disambiguation, Lifecycle Statuses) |
| [`ontology/catalog-v001.xml`](ontology/catalog-v001.xml) | `8` mappings | Offline IRI resolution for Protégé &amp; `ROBOT` (`tests/owl-negative/catalog-v001.xml` adds `8` test mappings) |

<details>
<summary><b>Expand: 7 DL-Safe SWRL Rules (<code>rules/risk_rules.swrl.ttl</code> — 180 triples) &amp; 5 OWL 2 DL Negative Fixtures</b></summary>

<br />

| Rule | Antecedent → Consequent | Materialized Gold Output |
| :--- | :--- | :--- |
| `SWRL-01` | `controls(?a, ?b) ∧ controls(?b, ?c) → indirectlyControls(?a, ?c)` | **`16` indirect control edges** |
| `SWRL-02a` | `CreditFacility(?f) ∧ hasBorrower(?f, ?b) ∧ hasGuarantor(?f, ?g) ∧ SanctionedParty(?g) → SanctionContagionRisk(?b)` | `Entity_LE_09` |
| `SWRL-02b` | `controls(?o, ?b) ∧ SanctionedParty(?o) → SanctionContagionRisk(?b)` | `Entity_LE_10` |
| `SWRL-02c` | `indirectlyControls(?o, ?b) ∧ SanctionedParty(?o) → SanctionContagionRisk(?b)` | Evaluated across control chain |
| `SWRL-03` | `BreachedCovenant(?c) ∧ appliesToFacility(?c, ?f) → BreachedFacility(?f)` | `Facility_FAC_07`, `Facility_FAC_10` |
| `SWRL-04a` | `BreachedFacility(?f) ∧ hasBorrower(?f, ?b) → HighRiskCounterparty(?b)` | `Entity_LE_12`, `Entity_LE_16` |
| `SWRL-04b` | `SanctionContagionRisk(?b) → HighRiskCounterparty(?b)` | `Entity_LE_09`, `Entity_LE_10` |

**OWL 2 DL Negative Consistency Suite (`tests/owl-negative/` — HermiT rejects all 5 in CI Stage 2; `neg_01` visually proven above in Protégé):**

| Fixture | Triples | Axiom Contradiction Tested |
| :--- | :---: | :--- |
| `neg_01_legal_entity_as_ubo.ttl` | `7` | `LegalEntity` playing `UltimateBeneficialOwnerRole` (`allValuesFrom NaturalPerson` + disjointness) |
| `neg_02_self_ownership.ttl` | `5` | `SelfOwningCorp cmkg:holdsEquityIn SelfOwningCorp` (`owl:IrreflexiveProperty`) |
| `neg_03_duplicate_lei_functional.ttl` | `6` | Two distinct `leiValue` literals on one entity (`owl:FunctionalProperty`) |
| `neg_04_collateral_as_natural_person.ttl` | `5` | `Collateral owl:disjointWith NaturalPerson` |
| `neg_05_facility_without_currency.ttl` | `9` | Explicit `maxQualifiedCardinality 0 Currency` vs. `minQualifiedCardinality 1 Currency` (OWA-safe test) |

*Note on EDM Council naming:* `fibo-fnd-aap-ppl:NaturalPerson` is explicitly documented in `rdfs:comment` as the project MIREOT label corresponding to EDM Council FIBO's `People/Person` class.

</details>

---

## ⚡ Dual-Store Parity &amp; Query Optimization

* **Deterministic LPG Projection ([`rdf_to_neo4j.py`](ingestion/dual_store_sync/rdf_to_neo4j.py)):** Projects `cmkg_store.nq` into **`310` Neo4j nodes &amp; `802` edges** (`21` domain labels, `23` relationship types), preserving `graphScope` on nodes and edges so named-graph partitioning holds across Cypher queries.
* **Live Cloud Verification (`live_neo4j`):** All **`25 / 25` SPARQL ↔ Cypher** competency queries verified for exact ordered parity against a live **Neo4j AuraDB Free** instance (`Instance01`). Testing directly against Aura also caught and fixed `6` Neo4j 5+ index DDL statements (`CREATE INDEX ... REQUIRE` → `CREATE INDEX ... ON (...)`) across [`rdf_to_neo4j.py`](ingestion/dual_store_sync/rdf_to_neo4j.py) and [`data/graphs/neo4j_constraints.cypher`](data/graphs/neo4j_constraints.cypher), and raised the remote driver `connection_timeout` from `2.0s` to `15.0s`.
* **SPARQL 1.1 Query-Plan Optimization (`rdflib`, 1 warmup + median of 5 runs over `3,490` quads):**

| ID | Benchmark Query | Slow (ms) | Optimized (ms) | Speedup | Rows | Key Optimization Applied |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`BM-01`** | 3-Layer UBO Ownership Path (`NP_01 → LE_03`) | `4,068.28` | **`6.46`** | **`629.76x`** | `1` | Dropped unanchored `rdf:type` pre-joins; bound start/end anchors |
| **`BM-02`** | Active Facility &amp; Borrower Group Join | `27.27` | **`7.78`** | **`3.51x`** | `4` | Scoped `GRAPH` block + pushed status filter early |
| **`BM-03`** | SKOS SPV Synonym Resolution | `12.92` | **`10.46`** | **`1.24x`** | `2` | Scoped lookup outside nested cross-graph pattern |

*Cross-engine portability note:* placing `VALUES` clauses and cross-variable `FILTER (STR(...) = STR(...))` predicates outside `GRAPH { ... }` blocks preserves consistent SPARQL 1.1 bottom-up evaluation across `rdflib`, `Oxigraph`, `GraphDB`, and `Apache Jena`. Live Neo4j Aura Cypher benchmark timings are stored in [`reports/query_optimization_benchmark.md`](reports/query_optimization_benchmark.md); CI Stage 4 runs live `ghcr.io/oxigraph/oxigraph:latest` and live `neo4j:5-community` together (`CMKG_REQUIRE_NEO4J=1`).

<details>
<summary><b>Expand: Full 25-Query Competency Catalog (<code>queries/sparql/</code> ↔ <code>queries/cypher/</code>)</b></summary>

<br />

| CQ | Domain | Query Pair Stem | Rows (`SPARQL == Live Neo4j`) |
| :---: | :--- | :--- | :---: |
| `CQ-01` | UBO &amp; Ownership | `cq_01_direct_shareholders` | `30 == 30` |
| `CQ-02` | UBO &amp; Ownership | `cq_02_four_layer_ubo_chain` (`31.4%`) | `1 == 1` |
| `CQ-03` | UBO &amp; Ownership | `cq_03_all_natural_person_ubos` | `27 == 27` |
| `CQ-04` | UBO &amp; Ownership | `cq_04_effective_stakes_over_25_pct` | `27 == 27` |
| `CQ-05` | UBO &amp; Ownership | `cq_05_dual_class_voting_vs_capital` | `4 == 4` |
| `CQ-06` | Audit Cycles | `cq_06_hidden_circular_ownership` | `3 == 3` |
| `CQ-07` | Exposure | `cq_07_group_exposure_eur` (Gold only) | `4 == 4` |
| `CQ-08` | Exposure | `cq_08_group_exposure_incl_audit` | `5 == 5` |
| `CQ-09` | Exposure | `cq_09_collateral_coverage_by_facility` | `13 == 13` |
| `CQ-10` | Exposure | `cq_10_exposure_by_jurisdiction` | `5 == 5` |
| `CQ-11` | Exposure | `cq_11_exposure_by_currency` | `4 == 4` |
| `CQ-12` | Exposure | `cq_12_spv_vs_holdco_exposure` | `3 == 3` |
| `CQ-13` | Sanctions &amp; Risk | `cq_13_sanctioned_entities_and_persons` | `2 == 2` |
| `CQ-14` | Sanctions &amp; Risk | `cq_14_sanction_contagion_risk` | `2 == 2` |
| `CQ-15` | Sanctions &amp; Risk | `cq_15_guarantor_blast_radius` | `6 == 6` |
| `CQ-16` | Sanctions &amp; Risk | `cq_16_path_to_sanctioned_party` | `2 == 2` |
| `CQ-17` | Sanctions &amp; Risk | `cq_17_high_risk_counterparties` | `4 == 4` |
| `CQ-18` | SKOS Hierarchy | `cq_18_eu_jurisdiction_rollups` | `9 == 9` |
| `CQ-19` | Covenants | `cq_19_all_accepted_covenants` | `7 == 7` |
| `CQ-20` | Covenants | `cq_20_breached_facilities_by_exposure` | `2 == 2` |
| `CQ-21` | Provenance | `cq_21_covenant_provenance_lineage` | `2 == 2` |
| `CQ-22` | Quarantine | `cq_22_quarantined_anomalies_audit` | `3 == 3` |
| `CQ-23` | MDM Governance | `cq_23_zero_sameas_mdm_audit` | `0 == 0` |
| `CQ-24` | MDM Governance | `cq_24_mdm_conflicts_and_external_ids` | `14 == 14` |
| `CQ-25` | SKOS Disambig. | `cq_25_skos_spv_disambiguation` | `4 == 4` |

</details>

---

## 🤖 Hybrid GraphRAG vs. Vector-Only Evaluation

[`retrieval/eval_graphrag.py`](retrieval/eval_graphrag.py) compares a flat **TF-IDF cosine baseline (`top_k=3`)** against **`HybridGraphRAGEngine`** (vector seeds + entity/SKOS linking + partitioned named-graph traversal + SWRL inferences + URI citations) across `20` multi-hop capital markets questions:

| Retrieval Strategy | Recall Bar | Mean Fact Recall | Why It Performs This Way |
| :--- | :--- | :---: | :--- |
| **Vector-Only Baseline** (TF-IDF, `top_k=3`) | `███░░░░░░░░░░░░░` | **`18.4%`** | Flat text chunks lack ownership edges, FX summation, SWRL contagion &amp; quarantine boundaries |
| **Hybrid GraphRAG** (`HybridGraphRAGEngine`) | `████████████████` | **`100.0%`** (**`+81.6 pp`**) | Deterministic traversal over named graphs + materialized SWRL risk tags + PROV-O URI citations |

| Failure Class for Flat Chunks | How Hybrid GraphRAG Resolves It |
| :--- | :--- |
| **4-layer UBO math** | Recursive `EquityHolding` traversal → exact `31.40%` effective stake |
| **Sanction contagion** | Follows `SWRL-02` `SanctionContagionRisk` (`NP_09 → LE_10 ← FAC_05 → LE_09`) |
| **Multi-currency group totals** | Graph aggregation with normalized FX rates (`€74.06M` `GRP_04`) |
| **Cycle &amp; quarantine leakage** | Scopes queries away from `audit:cycles` and `quarantine` unless explicitly requested |
| **Covenant provenance** | Returns `PROV-O` document URI, character offsets &amp; confidence gate state |
| **SKOS synonym confusion** | Resolves `@en`/`@de` `altLabel`/`hiddenLabel` terms (e.g., *funding vehicle* vs. *HoldCo*) |

* **KG Quality &amp; Freshness Gate ([`retrieval/kg_quality_evaluator.py`](retrieval/kg_quality_evaluator.py)):** **`PASS`** — max data age **`6.58d`** (`<= 30d` SLA), `100.0%` provenance coverage, `100.0%` bilingual `@en`/`@de` SKOS coverage (`21/21`), `0` `owl:sameAs` links, `F1=1.0` ER.
* Full reports: [`reports/graphrag_eval_report.md`](reports/graphrag_eval_report.md) · [`reports/kg_quality_freshness_report.md`](reports/kg_quality_freshness_report.md).

---

## 🚀 FastAPI Control Plane &amp; Enterprise Portability

### REST Endpoints ([`service/api.py`](service/api.py))

| Method | Endpoint | Purpose |
| :---: | :--- | :--- |
| `GET` | `/health` | Service liveness check (`status`, `version`) |
| `GET` | `/v1/ubo-trace/{entity_id}?max_depth=5` | Backward ownership chains &amp; exact effective stakes to `NaturalPerson` UBOs (`404` on unknown ID) |
| `GET` | `/v1/group-exposure?include_audit=false` | EUR-normalized exposure &amp; collateral coverage (`4` Gold groups or `5` incl. `audit:cycles`) |
| `POST` | `/v1/hybrid-search` | Ontology-guided Hybrid GraphRAG (`{"question": "...", "top_k": 3}`) returning facts &amp; URI citations |
| `GET` | `/v1/kg-health` | Live KG quality, coverage, freshness SLA &amp; `owl:sameAs` gate telemetry |

```bash
curl -s http://localhost:8000/v1/ubo-trace/LE_04 | python -m json.tool
curl -s -X POST http://localhost:8000/v1/hybrid-search \
  -H "Content-Type: application/json" \
  -d '{"question": "Which active credit facility triggers sanction contagion via FAC_05?", "top_k": 3}'
```

### Multi-Vendor Mapping &amp; Cloud Export Adapters

| Adapter Path | Standard / Target | Materialized Artifact |
| :--- | :--- | :--- |
| [`ingestion/structured/r2rml_mapping.ttl`](ingestion/structured/r2rml_mapping.ttl) | W3C R2RML (Relational → FIBO RDF) | `178` triples (`6` `rr:TriplesMap` specs) |
| [`ingestion/structured/mapping.yarrrml.yaml`](ingestion/structured/mapping.yarrrml.yaml) | YARRRML (Parquet Lakehouse → RDF) | `6` declarative mappings |
| [`ingestion/structured/stardog_virtual_graph.sms`](ingestion/structured/stardog_virtual_graph.sms) | Stardog SMS2 Virtual Graph | `2` SQL → FIBO mappings |
| [`ingestion/dual_store_sync/neptune_bulk_export.py`](ingestion/dual_store_sync/neptune_bulk_export.py) | Amazon Neptune Bulk Loader CSV | `310` vertices, `802` edges (`data/neptune_export/`) |

---

## ✅ 6-Stage CI Pipeline &amp; ADRs

```mermaid
flowchart LR
    S1["Stage 1<br/>Apache Jena riot<br/>+ check_phase1"] --> S2["Stage 2<br/>ROBOT + HermiT<br/>(Core, SWRL, 5 neg)"]
    S2 --> S3["Stage 3<br/>Lakehouse, ER/MDM<br/>&amp; 12/12 SHACL"]
    S3 --> S4["Stage 4<br/>Live Oxigraph<br/>+ Live Neo4j 5<br/>(25/25 Parity)"]
    S4 --> S5["Stage 5<br/>pytest -v<br/>(ER, Gate, GraphRAG, API)"]
    S5 --> S6["Stage 6<br/>7 Reports +<br/>Neptune CSV Artifact"]
```

| ADR | Architectural Decision |
| :---: | :--- |
| [`ADR-01`](adrs/ADR-01-fibo-mireot-modularization.md) | Offline MIREOT Modularization of FIBO (`35` classes / `25` properties) |
| [`ADR-02`](adrs/ADR-02-autonomous-entity-vs-role-pattern.md) | Autonomous Entity vs. Role Pattern &amp; N-ary Temporal Ownership |
| [`ADR-03`](adrs/ADR-03-probabilistic-entity-resolution-without-sameas.md) | Two-Stage ER &amp; MDM Survivorship Without `owl:sameAs` |
| [`ADR-04`](adrs/ADR-04-rdf-to-lpg-dual-store-and-neptune-mapping.md) | Deterministic RDF-to-LPG Projection, Dual-Store Parity &amp; Neptune Portability |
| [`ADR-05`](adrs/ADR-05-sparql-vs-cypher-ubo-recursion.md) | SPARQL 1.1 vs. Cypher Strategy for UBO Recursion &amp; Optimization |
| [`ADR-06`](adrs/ADR-06-hybrid-graphrag-and-medallion-lakehouse.md) | Medallion Lakehouse Ingestion &amp; Ontology-Guided Hybrid GraphRAG |

---

## ⚠️ Explicit Non-Goals &amp; Production Boundaries

This repository is a deterministic **reference blueprint / architecture accelerator (`v1.0.0`)**, not a drop-in production banking deployment:

* **Synthetic specification benchmarks:** The `100.0%` Hybrid GraphRAG fact recall and `F1 = 1.0` ER scores are measured over a curated synthetic corpus and benchmark suite — they validate multi-hop structural correctness and pipeline wiring, not open-world LLM reasoning or uncalibrated NER accuracy.
* **Extractor &amp; retrieval components:** `covenant_extractor.py` parses tagged clauses in synthetic credit agreements, and `vector_baseline.py` uses TF-IDF rather than dense neural embeddings; production systems would typically place calibrated LLM/NER extraction and dense vector indexing behind the same `pySHACL` ingestion gate.
* **Security &amp; distributed operations:** Authentication/JWT RBAC, TLS/mTLS, distributed CDC writes, and OpenTelemetry tracing are intentionally outside `v1.0.0` scope.

---

## 💻 Quickstart

### 1. Local Python Verification (No Docker Required)

```bash
pip install -e ".[dev]"
python scripts/check_phase1.py
python scripts/verify_phase2a.py
python scripts/verify_phase2b.py
python scripts/verify_phase2c.py
python scripts/verify_phase3a.py
python scripts/verify_phase3b.py   # set CMKG_REQUIRE_NEO4J=1 + CMKG_NEO4J_* for live Aura/Neo4j 5
```

> **Tip:** Run `python scripts/verify_phase4a.py` with `CMKG_NEO4J_URI`, `CMKG_NEO4J_USER`, and `CMKG_NEO4J_PASSWORD` set if you want to keep `live_neo4j` parity status inside `reports/dual_store_parity_report.md` and `reports/query_optimization_benchmark.md` (running it offline switches those reports back to `lpg_snapshot_mirror`).

### 2. Run Against Neo4j AuraDB Free (Cloud, Zero Local Storage)

```bash
export CMKG_NEO4J_URI="neo4j+s://<instance-id>.databases.neo4j.io"
export CMKG_NEO4J_USER="<username>"
export CMKG_NEO4J_PASSWORD="<password>"

python -c "import os; from ingestion.dual_store_sync.rdf_to_neo4j import load_into_neo4j; print(load_into_neo4j(uri=os.environ['CMKG_NEO4J_URI'], user=os.environ['CMKG_NEO4J_USER'], password=os.environ['CMKG_NEO4J_PASSWORD']))"
CMKG_REQUIRE_NEO4J=1 python scripts/verify_phase3b.py
```

### 3. Full Container Stack (Oxigraph + Neo4j 5 + FastAPI)

```bash
docker compose up --build -d
# FastAPI Swagger UI : http://localhost:8000/docs
# Neo4j Browser      : http://localhost:7474  (neo4j / cmkg_local_dev)
# Oxigraph SPARQL    : http://localhost:7878
```

### 4. Repository Layout

<details>
<summary><b>Expand: Verified File Tree</b></summary>

```text
capital-markets-fibo-dual-kg/
├── .github/workflows/ci.yml               # 6-stage CI (Jena riot, HermiT/SWRL, Oxigraph, Neo4j 5)
├── .gitignore
├── Dockerfile
├── LICENSE                                # MIT
├── docker-compose.yml                     # Oxigraph + Neo4j 5 + FastAPI
├── pyproject.toml
├── adrs/
│   ├── ADR-01-fibo-mireot-modularization.md
│   ├── ADR-02-autonomous-entity-vs-role-pattern.md
│   ├── ADR-03-probabilistic-entity-resolution-without-sameas.md
│   ├── ADR-04-rdf-to-lpg-dual-store-and-neptune-mapping.md
│   ├── ADR-05-sparql-vs-cypher-ubo-recursion.md
│   └── ADR-06-hybrid-graphrag-and-medallion-lakehouse.md
├── data/
│   ├── graphs/                            # cmkg_store.nq, covenant_quarantine.json, neo4j_constraints.cypher, neo4j_lpg_snapshot.json
│   ├── lakehouse/{bronze,silver,gold}/    # DuckDB Parquet tables + golden_entities.json + er_mdm_summary.json
│   └── neptune_export/                    # vertices.csv, edges.csv (AWS Neptune Bulk Loader)
├── docs/images/                           # 7 live screenshots (Protégé, GraphDB 11.5.3, Neo4j Aura)
├── ingestion/
│   ├── dual_store_sync/                   # neptune_bulk_export.py, parity_engine.py, rdf_to_neo4j.py
│   ├── entity_resolution/                 # messy_crm_feed.csv, resolver.py, survivorship.py
│   ├── structured/                        # schema.sql, seed_data.sql, r2rml, yarrrml, stardog SMS2, build_rdf_store.py
│   └── unstructured/                      # covenant_extractor.py + raw_docs/doc_01..doc_05
├── lakehouse/                             # build_medallion.py + medallion_sql/{silver_entities,gold_credit_exposure}.sql
├── ontology/                              # alignment.ttl, catalog-v001.xml, core.ttl, fibo_mireot.ttl, taxonomy.skos.ttl
├── queries/
│   ├── benchmark_queries.py
│   ├── cypher/                            # cq_01..cq_25.cypher
│   └── sparql/                            # cq_01..cq_25.rq
├── reports/                               # 7 generated audit, parity, benchmark & evaluation reports
├── retrieval/                             # vector_baseline.py, hybrid_graphrag.py, eval_graphrag.py, kg_quality_evaluator.py
├── rules/                                 # risk_rules.swrl.ttl (7 rules) + shapes.shacl.ttl (FIN-01..12)
├── scripts/                               # check_phase1, generate_reports, verify_phase2a/2b/2c/3a/3b/4a
├── service/                               # api.py (FastAPI + Pydantic v2)
└── tests/
    ├── owl-negative/                      # catalog-v001.xml + neg_01..neg_05.ttl
    ├── shacl-valid/                       # val_01..val_05.ttl
    ├── shacl-invalid/                     # inv_01..inv_12.ttl
    └── test_*.py                          # parity, entity resolution, hybrid GraphRAG, unstructured gate
```

</details>

---

<div align="center">

<sub>Built by <strong>Željko Popov</strong> · Part of the <a href="https://github.com/neurozeljko-kg"><code>neurozeljko-kg</code></a> Knowledge Graph &amp; Ontology Architecture Portfolio · Licensed under <a href="LICENSE">MIT</a></sub>

</div>
