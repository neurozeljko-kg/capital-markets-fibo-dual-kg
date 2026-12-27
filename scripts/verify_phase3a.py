from __future__ import annotations

import csv
import sys
from pathlib import Path

from rdflib import Dataset

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.dual_store_sync.neptune_bulk_export import (
    EDGE_HEADERS,
    VERTEX_HEADERS,
    export_neptune_csv,
)
from ingestion.dual_store_sync.rdf_to_neo4j import export_lpg_snapshot

NQ_PATH = ROOT / "data" / "graphs" / "cmkg_store.nq"
SPARQL_DIR = ROOT / "queries" / "sparql"

EXPECTED_ROW_COUNTS: dict[str, int] = {
    "cq_01_direct_shareholders.rq": 30,
    "cq_02_four_layer_ubo_chain.rq": 1,
    "cq_03_all_natural_person_ubos.rq": 27,
    "cq_04_effective_stakes_over_25_pct.rq": 27,
    "cq_05_dual_class_voting_vs_capital.rq": 4,
    "cq_06_hidden_circular_ownership.rq": 3,
    "cq_07_group_exposure_eur.rq": 4,
    "cq_08_group_exposure_incl_audit.rq": 5,
    "cq_09_collateral_coverage_by_facility.rq": 13,
    "cq_10_exposure_by_jurisdiction.rq": 5,
    "cq_11_exposure_by_currency.rq": 4,
    "cq_12_spv_vs_holdco_exposure.rq": 3,
    "cq_13_sanctioned_entities_and_persons.rq": 2,
    "cq_14_sanction_contagion_risk.rq": 2,
    "cq_15_guarantor_blast_radius.rq": 6,
    "cq_16_path_to_sanctioned_party.rq": 2,
    "cq_17_high_risk_counterparties.rq": 4,
    "cq_18_eu_jurisdiction_rollups.rq": 9,
    "cq_19_all_accepted_covenants.rq": 7,
    "cq_20_breached_facilities_by_exposure.rq": 2,
    "cq_21_covenant_provenance_lineage.rq": 2,
    "cq_22_quarantined_anomalies_audit.rq": 3,
    "cq_23_zero_sameas_mdm_audit.rq": 0,
    "cq_24_mdm_conflicts_and_external_ids.rq": 14,
    "cq_25_skos_spv_disambiguation.rq": 4,
}


def main() -> int:
    failures: list[str] = []
    print("=== CMKG PHASE 3A VERIFICATION (LPG + NEPTUNE + 25 SPARQL CQs) ===")

    # 1. Project RDF -> Neo4j LPG Snapshot + constraints file
    try:
        lpg = export_lpg_snapshot()
        meta = lpg["metadata"]
        assert meta["node_count"] > 100 and meta["edge_count"] > 200
        print(
            f"  [PASS] Neo4j LPG snapshot exported: {meta['node_count']} nodes, {meta['edge_count']} edges "
            f"(labels={len(meta['label_counts'])}, rel_types={len(meta['edge_counts'])})"
        )
    except Exception as exc:
        failures.append(f"rdf_to_neo4j: {exc}")

    # 2. Export & validate Amazon Neptune bulk-loader CSV headers
    try:
        nept = export_neptune_csv()
        v_path = ROOT / "data" / "neptune_export" / "vertices.csv"
        e_path = ROOT / "data" / "neptune_export" / "edges.csv"
        with v_path.open("r", encoding="utf-8", newline="") as vf:
            assert next(csv.reader(vf)) == VERTEX_HEADERS
        with e_path.open("r", encoding="utf-8", newline="") as ef:
            assert next(csv.reader(ef)) == EDGE_HEADERS
        print(
            f"  [PASS] Amazon Neptune CSV export validated: "
            f"{nept['vertices_written']} vertices, {nept['edges_written']} edges"
        )
    except Exception as exc:
        failures.append(f"neptune_bulk_export: {exc}")

    # 3. Execute all 25 SPARQL 1.1 queries over cmkg_store.nq (default_union=False)
    ds = Dataset(default_union=False)
    ds.parse(str(NQ_PATH), format="nquads")

    rq_files = sorted(SPARQL_DIR.glob("cq_*.rq"))
    if len(rq_files) != 25:
        failures.append(f"Expected 25 SPARQL files in queries/sparql/, found {len(rq_files)}")

    for rq_file in rq_files:
        q_text = rq_file.read_text(encoding="utf-8")
        try:
            rows = list(ds.query(q_text))
        except Exception as exc:
            failures.append(f"{rq_file.name}: SPARQL execution error: {exc}")
            continue

        expected = EXPECTED_ROW_COUNTS.get(rq_file.name)
        if expected is None:
            failures.append(f"Unexpected query file: {rq_file.name}")
        elif len(rows) != expected:
            failures.append(f"{rq_file.name}: got {len(rows)} row(s), expected {expected}")
        else:
            extra = ""
            if rq_file.name == "cq_02_four_layer_ubo_chain.rq":
                eff = float(rows[0][7])
                if abs(eff - 31.4) > 1e-6:
                    failures.append(f"cq_02 effectivePct mismatch: got {eff}, expected 31.4")
                extra = f" (effectivePct={eff}%)"
            print(f"  [PASS] {rq_file.name}: {len(rows)} row(s){extra}")

    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\n=== PHASE 3A COMPLETE: ALL PASS (25/25 SPARQL CQs + LPG + NEPTUNE) ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())