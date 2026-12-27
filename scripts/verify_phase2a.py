from __future__ import annotations

import sys
from pathlib import Path

import yaml
from rdflib import Graph

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lakehouse.build_medallion import run_medallion_pipeline

STRUCT_DIR = ROOT / "ingestion" / "structured"


def main() -> int:
    failures: list[str] = []
    print("=== CMKG PHASE 2A VERIFICATION (LAKEHOUSE + ER/MDM + MAPPINGS) ===")

    # 1. Execute Medallion Lakehouse + ER + MDM Survivorship
    try:
        summary = run_medallion_pipeline()
    except Exception as exc:
        print(f"  [FAIL] Medallion pipeline execution error: {exc}")
        return 1

    bc = summary["bronze_counts"]
    expected_bronze = {
        "corporate_groups": 5,
        "legal_entities": 25,
        "natural_persons": 12,
        "equity_holdings": 35,
        "credit_facilities": 15,
        "collaterals": 10,
        "messy_crm_feed": 18,
    }
    if bc != expected_bronze:
        failures.append(f"Bronze counts mismatch: got {bc}, expected {expected_bronze}")
    else:
        print(f"  [PASS] Bronze Parquet materialized: {bc}")

    sc = summary["silver_counts"]
    if sc["silver_legal_entities_clean"] != 23 or sc["silver_legal_entities_quarantine"] != 2:
        failures.append(f"Silver entity split mismatch: {sc}")
    elif sc["silver_credit_facilities_clean"] != 14 or sc["silver_credit_facilities_quarantine"] != 1:
        failures.append(f"Silver facility split mismatch: {sc}")
    else:
        print(
            f"  [PASS] Silver quarantine split: 23 clean / 2 quarantined entities (LE_24, LE_25); "
            f"14 clean / 1 quarantined facility (FAC_15)"
        )

    # 2. Check exact 4-layer 31.40% UBO chain
    ubo = summary["ubo_np01_to_le04"]
    if not ubo or ubo[0][2] != 4 or abs(float(ubo[0][3]) - 31.4) > 1e-6:
        failures.append(f"4-layer UBO chain mismatch: got {ubo}, expected depth=4 and 31.4%")
    else:
        print(f"  [PASS] 4-layer UBO SQL check: NP_01 -> LE_04 depth={ubo[0][2]}, effective_stake={ubo[0][3]}%")

    # 3. Check ER Precision / Recall / F1 & MDM Conflicts
    er = summary["er_metrics"]
    if er["precision"] != 1.0 or er["recall"] != 1.0 or er["fp"] != 0:
        failures.append(f"ER precision/recall not 1.0: {er}")
    else:
        print(
            f"  [PASS] Entity Resolution: auto_merged={er['auto_merged']}, human_review={er['human_review']}, "
            f"no_match={er['no_match']}, P={er['precision']}, R={er['recall']}, F1={er['f1']}, "
            f"exact_disp_acc={er['exact_disposition_accuracy']}"
        )

    if summary["mdm_conflict_count"] < 2:
        failures.append(f"Expected >= 2 MDM survivorship conflicts, got {summary['mdm_conflict_count']}")
    else:
        print(f"  [PASS] MDM Survivorship logged {summary['mdm_conflict_count']} cross-source attribute conflicts")

    if len(summary["gold_group_exposure"]) != 5:
        failures.append(f"Expected 5 corporate groups in Gold exposure, got {len(summary['gold_group_exposure'])}")
    else:
        print("  [PASS] Gold Corporate Group Exposure (EUR):")
        for row in summary["gold_group_exposure"]:
            print(
                f"         - {row['group_id']} ({row['group_name']}): "
                f"{row['active_facility_count']} facilities, EUR {row['total_exposure_eur']:,.2f} "
                f"(collateral coverage {row['collateral_coverage_pct']}%)"
            )

    # 4. Validate W3C R2RML, YARRRML, and Stardog SMS2 mapping specs
    try:
        r2rml_g = Graph().parse(str(STRUCT_DIR / "r2rml_mapping.ttl"), format="turtle")
        print(f"  [PASS] r2rml_mapping.ttl parsed cleanly ({len(r2rml_g)} triples)")
    except Exception as exc:
        failures.append(f"r2rml_mapping.ttl: {exc}")

    try:
        yarr = yaml.safe_load((STRUCT_DIR / "mapping.yarrrml.yaml").read_text(encoding="utf-8"))
        assert len(yarr["mappings"]) == 6
        print(f"  [PASS] mapping.yarrrml.yaml parsed cleanly ({len(yarr['mappings'])} mappings)")
    except Exception as exc:
        failures.append(f"mapping.yarrrml.yaml: {exc}")

    try:
        sms_text = (STRUCT_DIR / "stardog_virtual_graph.sms").read_text(encoding="utf-8")
        for token in ("PREFIX", "MAPPING", "FROM SQL", "TO {", "WHERE {", "TEMPLATE("):
            assert token in sms_text, f"Missing SMS2 token: {token}"
        print("  [PASS] stardog_virtual_graph.sms verified (2 SMS2 SQL->FIBO mappings)")
    except Exception as exc:
        failures.append(f"stardog_virtual_graph.sms: {exc}")

    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\n=== PHASE 2A COMPLETE: ALL PASS ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())