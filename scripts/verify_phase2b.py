from __future__ import annotations

import json
import sys
from pathlib import Path

from rdflib import Graph, Namespace, RDF

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.structured.build_rdf_store import build_enterprise_rdf_store

SH = Namespace("http://www.w3.org/ns/shacl#")
SWRL = Namespace("http://www.w3.org/2003/11/swrl#")


def main() -> int:
    failures: list[str] = []
    print("=== CMKG PHASE 2B VERIFICATION (COVENANTS + SWRL + SHACL + N-QUADS STORE) ===")

    # 1. Parse SWRL rules file
    try:
        swrl_g = Graph().parse(str(ROOT / "rules" / "risk_rules.swrl.ttl"), format="turtle")
        imp_cnt = sum(1 for _ in swrl_g.subjects(RDF.type, SWRL.Imp))
        assert imp_cnt == 7, f"Expected 7 swrl:Imp rules (SWRL-01..04 sub-rules), got {imp_cnt}"
        print(f"  [PASS] rules/risk_rules.swrl.ttl parsed cleanly ({len(swrl_g)} triples, {imp_cnt} SWRL rules)")
    except Exception as exc:
        failures.append(f"risk_rules.swrl.ttl: {exc}")

    # 2. Parse SHACL shapes file (12 NodeShapes: FIN-01..FIN-12)
    try:
        sh_g = Graph().parse(str(ROOT / "rules" / "shapes.shacl.ttl"), format="turtle")
        shape_cnt = sum(1 for _ in sh_g.subjects(RDF.type, SH.NodeShape))
        assert shape_cnt == 12, f"Expected 12 sh:NodeShape definitions (FIN-01..FIN-12), got {shape_cnt}"
        print(f"  [PASS] rules/shapes.shacl.ttl parsed cleanly ({len(sh_g)} triples, {shape_cnt} NodeShapes)")
    except Exception as exc:
        failures.append(f"shapes.shacl.ttl: {exc}")

    # 3. Build complete N-Quads store & validate
    try:
        res = build_enterprise_rdf_store()
    except Exception as exc:
        print(f"  [FAIL] build_enterprise_rdf_store crashed: {exc}")
        return 1

    gc = res["graph_triple_counts"]
    print(
        f"  [PASS] data/graphs/cmkg_store.nq serialized: {gc['total_quads']} quads "
        f"(ontology={gc['ontology']}, gold={gc['gold']}, audit_cycles={gc['audit_cycles']}, quarantine={gc['quarantine']})"
    )

    if res["covenants_accepted"] != 7 or res["covenants_quarantined"] != 3:
        failures.append(
            f"Covenant gate counts mismatch: accepted={res['covenants_accepted']}/7, quarantined={res['covenants_quarantined']}/3"
        )
    else:
        q_data = json.loads((ROOT / "data" / "graphs" / "covenant_quarantine.json").read_text(encoding="utf-8"))
        q_ids = [q["covenant_id"] for q in q_data]
        print(f"  [PASS] Unstructured Covenant Gate: 7 accepted, 3 quarantined ({q_ids})")

    sw = res["swrl_inferences"]
    if sw["breached_facilities"] != ["Facility_FAC_07", "Facility_FAC_10"]:
        failures.append(f"Unexpected breached facilities: {sw['breached_facilities']}")
    elif sw["sanction_contagion_entities"] != ["Entity_LE_09", "Entity_LE_10"]:
        failures.append(f"Unexpected sanction contagion entities: {sw['sanction_contagion_entities']}")
    elif sw["high_risk_counterparties"] != ["Entity_LE_09", "Entity_LE_10", "Entity_LE_12", "Entity_LE_16"]:
        failures.append(f"Unexpected high-risk counterparties: {sw['high_risk_counterparties']}")
    else:
        print(
            f"  [PASS] SWRL Risk Materialization: indirect_ctrl={sw['indirect_control_edges']}, "
            f"breached={sw['breached_facilities']}, contagion={sw['sanction_contagion_entities']}, "
            f"high_risk={sw['high_risk_counterparties']}"
        )

    if not res["gold_shacl_conforms"]:
        failures.append(f"Gold store failed SHACL:\n{res['gold_shacl_report']}")
    else:
        print("  [PASS] Gold + Ontology store conforms to all 12 SHACL shapes (FIN-01..FIN-12): 0 violations")

    if res["cycles_audit_conforms"] or not res["cycles_audit_all_fin03"] or res["cycles_audit_violations"] != 3:
        failures.append(
            f"Cycle audit check failed: conforms={res['cycles_audit_conforms']}, "
            f"violations={res['cycles_audit_violations']}, all_fin03={res['cycles_audit_all_fin03']}"
        )
    else:
        print("  [PASS] Hidden 3-entity cycle (LE_21 -> LE_22 -> LE_23 -> LE_21) caught cleanly by FIN-03 (3 violations)")

    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\n=== PHASE 2B COMPLETE: ALL PASS ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())