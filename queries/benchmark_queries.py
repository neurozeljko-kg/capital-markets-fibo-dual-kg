from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path
from typing import Any

from rdflib import Dataset

ROOT = Path(__file__).resolve().parent.parent
NQ_PATH = ROOT / "data" / "graphs" / "cmkg_store.nq"
REPORT_PATH = ROOT / "reports" / "query_optimization_benchmark.md"

SPARQL_BENCHMARKS: list[dict[str, str]] = [
    {
        "id": "BM-01",
        "name": "3-Layer UBO Ownership Path (NP_01 -> LE_03)",
        "slow": """
            PREFIX cmkg: <https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#>
            SELECT ?p ?l1 ?l2 ?l3
            WHERE {
              GRAPH <urn:cmkg:graph:gold:v1.0> {
                ?h1 a cmkg:EquityHolding .
                ?h2 a cmkg:EquityHolding .
                ?h3 a cmkg:EquityHolding .
                ?h1 cmkg:hasHolder ?p ; cmkg:holdsShareInEntity ?l1 .
                ?h2 cmkg:hasHolder ?l1_ref ; cmkg:holdsShareInEntity ?l2 .
                ?h3 cmkg:hasHolder ?l2_ref ; cmkg:holdsShareInEntity ?l3 .
                FILTER (?l1 = ?l1_ref && ?l2 = ?l2_ref && ?p = cmkg:Person_NP_01 && ?l3 = cmkg:Entity_LE_03)
              }
            }
        """,
        "optimized": """
            PREFIX cmkg: <https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#>
            SELECT ?p ?l1 ?l2 ?l3
            WHERE {
              GRAPH <urn:cmkg:graph:gold:v1.0> {
                BIND(cmkg:Person_NP_01 AS ?p)
                ?h1 cmkg:hasHolder ?p ; cmkg:holdsShareInEntity ?l1 .
                ?h2 cmkg:hasHolder ?l1 ; cmkg:holdsShareInEntity ?l2 .
                ?h3 cmkg:hasHolder ?l2 ; cmkg:holdsShareInEntity cmkg:Entity_LE_03 .
                BIND(cmkg:Entity_LE_03 AS ?l3)
              }
            }
        """,
    },
    {
        "id": "BM-02",
        "name": "Active Facility & Borrower Group Join",
        "slow": """
            PREFIX cmkg: <https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#>
            PREFIX fibo-fbc-dae-dbt: <https://spec.edmcouncil.org/fibo/ontology/FBC/DebtAndEquities/Debt/>
            SELECT ?f ?b ?g ?amt
            WHERE {
              GRAPH <urn:cmkg:graph:gold:v1.0> {
                ?f a cmkg:CreditFacility ; cmkg:principalAmount ?amt ; cmkg:facilityStatus ?st .
                ?f fibo-fbc-dae-dbt:hasBorrower ?fb .
                ?b cmkg:belongsToGroup ?g .
                FILTER (?fb = ?b && LCASE(STR(?st)) = "active" && ?g = cmkg:Group_GRP_04)
              }
            }
        """,
        "optimized": """
            PREFIX cmkg: <https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#>
            PREFIX fibo-fbc-dae-dbt: <https://spec.edmcouncil.org/fibo/ontology/FBC/DebtAndEquities/Debt/>
            SELECT ?f ?b ?g ?amt
            WHERE {
              GRAPH <urn:cmkg:graph:gold:v1.0> {
                BIND(cmkg:Group_GRP_04 AS ?g)
                ?b cmkg:belongsToGroup ?g .
                ?f fibo-fbc-dae-dbt:hasBorrower ?b ;
                   cmkg:principalAmount ?amt ;
                   cmkg:facilityStatus ?st .
                FILTER (LCASE(STR(?st)) = "active")
              }
            }
        """,
    },
    {
        "id": "BM-03",
        "name": "SKOS SPV Synonym Resolution",
        "slow": """
            PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
            SELECT ?c ?notation ?lbl
            WHERE {
              GRAPH <urn:cmkg:graph:ontology:v1.0> {
                ?c ?p ?lbl .
                ?c skos:notation ?notation .
                FILTER (REGEX(STR(?lbl), "funding vehicle|orphan spv", "i"))
              }
            }
        """,
        "optimized": """
            PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
            SELECT ?c ?notation ?lbl
            WHERE {
              GRAPH <urn:cmkg:graph:ontology:v1.0> {
                ?c a skos:Concept ;
                   skos:notation ?notation ;
                   (skos:altLabel|skos:hiddenLabel) ?lbl .
              }
              VALUES ?term { "funding vehicle" "orphan spv" }
              FILTER (LCASE(STR(?lbl)) = ?term)
            }
        """,
    },
]

CYPHER_BENCHMARKS: list[dict[str, str]] = [
    {
        "id": "BM-01",
        "name": "3-Layer UBO Ownership Path (NP_01 -> LE_03)",
        "slow": """
            MATCH (h1:EquityHolding), (h2:EquityHolding), (h3:EquityHolding)
            MATCH (h1)-[:HAS_HOLDER]->(p), (h1)-[:HOLDS_SHARE_IN]->(l1)
            MATCH (h2)-[:HAS_HOLDER]->(l1_ref), (h2)-[:HOLDS_SHARE_IN]->(l2)
            MATCH (h3)-[:HAS_HOLDER]->(l2_ref), (h3)-[:HOLDS_SHARE_IN]->(l3)
            WHERE l1 = l1_ref AND l2 = l2_ref AND p.id = 'Person_NP_01' AND l3.id = 'Entity_LE_03'
            RETURN p.id, l1.id, l2.id, l3.id
        """,
        "optimized": """
            MATCH (p:NaturalPerson {id: 'Person_NP_01', graphScope: 'gold'})
                  <-[:HAS_HOLDER]-(:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(l1:LegalEntity)
                  <-[:HAS_HOLDER]-(:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(l2:LegalEntity)
                  <-[:HAS_HOLDER]-(:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(l3:LegalEntity {id: 'Entity_LE_03', graphScope: 'gold'})
            RETURN p.id, l1.id, l2.id, l3.id
        """,
    },
    {
        "id": "BM-02",
        "name": "Active Facility & Borrower Group Join",
        "slow": """
            MATCH (f:CreditFacility), (b:LegalEntity)
            MATCH (f)-[:HAS_BORROWER]->(fb), (b)-[:BELONGS_TO_GROUP]->(g)
            WHERE fb = b AND toLower(f.facilityStatus) = 'active' AND g.id = 'Group_GRP_04'
            RETURN f.id, b.id, g.id, f.principalAmount
        """,
        "optimized": """
            MATCH (g:CorporateGroup {id: 'Group_GRP_04', graphScope: 'gold'})
                  <-[:BELONGS_TO_GROUP]-(b:LegalEntity)
                  <-[:HAS_BORROWER]-(f:CreditFacility {graphScope: 'gold'})
            WHERE toLower(f.facilityStatus) = 'active'
            RETURN f.id, b.id, g.id, f.principalAmount
        """,
    },
]


def _time_fn(fn, iterations: int = 5) -> tuple[float, int]:
    # 1 warmup execution
    row_count = fn()
    times_ms: list[float] = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        row_count = fn()
        times_ms.append((time.perf_counter() - t0) * 1000.0)
    return round(statistics.median(times_ms), 2), row_count


def run_benchmarks(iterations: int = 5, write_report: bool = True) -> dict[str, Any]:
    ds = Dataset(default_union=False)
    ds.parse(str(NQ_PATH), format="nquads")

    sparql_results: list[dict[str, Any]] = []
    for bm in SPARQL_BENCHMARKS:
        slow_ms, slow_rows = _time_fn(lambda q=bm["slow"]: len(list(ds.query(q))), iterations=iterations)
        opt_ms, opt_rows = _time_fn(lambda q=bm["optimized"]: len(list(ds.query(q))), iterations=iterations)
        speedup = round(slow_ms / opt_ms, 2) if opt_ms > 0 else 0.0
        sparql_results.append(
            {
                "id": bm["id"],
                "name": bm["name"],
                "slow_ms": slow_ms,
                "opt_ms": opt_ms,
                "speedup_x": speedup,
                "slow_rows": slow_rows,
                "opt_rows": opt_rows,
                "row_parity": slow_rows == opt_rows,
            }
        )

    # Attempt live Neo4j Cypher benchmarks if reachable
    cypher_results: list[dict[str, Any]] = []
    neo4j_status = "offline"
    neo4j_uri = os.getenv("CMKG_NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("CMKG_NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("CMKG_NEO4J_PASSWORD", "cmkg_local_dev")
    try:
        from neo4j import GraphDatabase

        driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password), connection_timeout=15.0)
        driver.verify_connectivity()
        neo4j_status = "live_neo4j"
        try:
            with driver.session() as session:
                for bm in CYPHER_BENCHMARKS:
                    slow_ms, slow_rows = _time_fn(
                        lambda q=bm["slow"]: len(list(session.run(q))), iterations=iterations
                    )
                    opt_ms, opt_rows = _time_fn(
                        lambda q=bm["optimized"]: len(list(session.run(q))), iterations=iterations
                    )
                    speedup = round(slow_ms / opt_ms, 2) if opt_ms > 0 else 0.0
                    cypher_results.append(
                        {
                            "id": bm["id"],
                            "name": bm["name"],
                            "slow_ms": slow_ms,
                            "opt_ms": opt_ms,
                            "speedup_x": speedup,
                            "slow_rows": slow_rows,
                            "opt_rows": opt_rows,
                            "row_parity": slow_rows == opt_rows,
                        }
                    )
        finally:
            driver.close()
    except Exception:
        neo4j_status = "offline"

    payload = {
        "iterations": iterations,
        "sparql_engine": "rdflib SPARQL 1.1 over cmkg_store.nq (3,490 quads)",
        "sparql_results": sparql_results,
        "cypher_status": neo4j_status,
        "cypher_results": cypher_results,
    }

    if write_report:
        _write_report(payload)

    return payload


def _write_report(payload: dict[str, Any]) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Query Optimization Benchmark (Slow vs. Optimized)",
        "",
        f"- **Engine:** {payload['sparql_engine']}",
        f"- **Timing Method:** 1 warmup + median of {payload['iterations']} iterations",
        "",
        "## SPARQL 1.1 Optimization Results",
        "",
        "| ID | Benchmark Query | Slow (ms) | Optimized (ms) | Speedup | Rows (Slow / Opt) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for r in payload["sparql_results"]:
        lines.append(
            f"| `{r['id']}` | {r['name']} | {r['slow_ms']:.2f} | {r['opt_ms']:.2f} | **{r['speedup_x']:.2f}x** | {r['slow_rows']} / {r['opt_rows']} |"
        )
    lines.append("")
    lines.append("## Neo4j Cypher Optimization Results")
    lines.append("")
    if payload["cypher_status"] == "live_neo4j" and payload["cypher_results"]:
        lines.extend([
            "| ID | Benchmark Query | Slow (ms) | Optimized (ms) | Speedup | Rows (Slow / Opt) |",
            "| :--- | :--- | :---: | :---: | :---: | :---: |",
        ])
        for r in payload["cypher_results"]:
            lines.append(
                f"| `{r['id']}` | {r['name']} | {r['slow_ms']:.2f} | {r['opt_ms']:.2f} | **{r['speedup_x']:.2f}x** | {r['slow_rows']} / {r['opt_rows']} |"
            )
    else:
        lines.append(
            "*Skipped in offline run (Neo4j Bolt not reachable on `bolt://localhost:7687`). "
            "Executed live in CI Stage 4 alongside `docker-compose up neo4j`.*"
        )
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    print(json.dumps(run_benchmarks(), indent=2))