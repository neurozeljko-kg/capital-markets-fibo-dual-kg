# Query Optimization Benchmark (Slow vs. Optimized)

- **Engine:** rdflib SPARQL 1.1 over cmkg_store.nq (3,490 quads)
- **Timing Method:** 1 warmup + median of 5 iterations

## SPARQL 1.1 Optimization Results

| ID | Benchmark Query | Slow (ms) | Optimized (ms) | Speedup | Rows (Slow / Opt) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `BM-01` | 3-Layer UBO Ownership Path (NP_01 -> LE_03) | 4068.28 | 6.46 | **629.76x** | 1 / 1 |
| `BM-02` | Active Facility & Borrower Group Join | 27.27 | 7.78 | **3.51x** | 4 / 4 |
| `BM-03` | SKOS SPV Synonym Resolution | 12.92 | 10.46 | **1.24x** | 2 / 2 |

## Neo4j Cypher Optimization Results

| ID | Benchmark Query | Slow (ms) | Optimized (ms) | Speedup | Rows (Slow / Opt) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `BM-01` | 3-Layer UBO Ownership Path (NP_01 -> LE_03) | 96.89 | 118.76 | **0.82x** | 1 / 1 |
| `BM-02` | Active Facility & Borrower Group Join | 124.98 | 117.55 | **1.06x** | 4 / 4 |
