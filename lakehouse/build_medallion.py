from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.entity_resolution.resolver import (
    CanonicalEntity,
    evaluate_er_decisions,
    load_external_feed,
    resolve_entities,
)
from ingestion.entity_resolution.survivorship import SOURCE_PRIORITY, apply_mdm_survivorship

STRUCT_DIR = ROOT / "ingestion" / "structured"
ER_DIR = ROOT / "ingestion" / "entity_resolution"
SQL_DIR = ROOT / "lakehouse" / "medallion_sql"
LH_DIR = ROOT / "data" / "lakehouse"


def run_medallion_pipeline() -> dict:
    bronze_dir = LH_DIR / "bronze"
    silver_dir = LH_DIR / "silver"
    gold_dir = LH_DIR / "gold"
    for d in (bronze_dir, silver_dir, gold_dir):
        d.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(database=":memory:")

    # 1. Load schema & authoritative seed SQL into Bronze
    con.execute((STRUCT_DIR / "schema.sql").read_text(encoding="utf-8"))
    con.execute((STRUCT_DIR / "seed_data.sql").read_text(encoding="utf-8"))

    tables = [
        "corporate_groups",
        "legal_entities",
        "natural_persons",
        "equity_holdings",
        "credit_facilities",
        "collaterals",
    ]
    bronze_counts: dict[str, int] = {}
    for tbl in tables:
        out_pq = bronze_dir / f"{tbl}.parquet"
        con.execute(f"COPY {tbl} TO '{out_pq}' (FORMAT PARQUET)")
        con.execute(f"CREATE OR REPLACE VIEW bronze_{tbl} AS SELECT * FROM read_parquet('{out_pq}')")
        bronze_counts[tbl] = con.execute(f"SELECT COUNT(*) FROM bronze_{tbl}").fetchone()[0]

    # Also persist raw CRM feed into Bronze Parquet
    crm_csv = ER_DIR / "messy_crm_feed.csv"
    crm_pq = bronze_dir / "messy_crm_feed.parquet"
    con.execute(f"COPY (SELECT * FROM read_csv_auto('{crm_csv}', header=TRUE)) TO '{crm_pq}' (FORMAT PARQUET)")
    bronze_counts["messy_crm_feed"] = con.execute(f"SELECT COUNT(*) FROM read_parquet('{crm_pq}')").fetchone()[0]

    # 2. Execute Silver SQL transformations & Quarantine splits
    con.execute((SQL_DIR / "silver_entities.sql").read_text(encoding="utf-8"))
    silver_exports = [
        ("silver_legal_entities_clean", "legal_entities_clean.parquet"),
        ("silver_legal_entities_quarantine", "legal_entities_quarantine.parquet"),
        ("silver_credit_facilities_clean", "credit_facilities_clean.parquet"),
        ("silver_credit_facilities_quarantine", "credit_facilities_quarantine.parquet"),
        ("silver_equity_holdings_clean", "equity_holdings_clean.parquet"),
    ]
    silver_counts: dict[str, int] = {}
    for view_name, fname in silver_exports:
        out_pq = silver_dir / fname
        con.execute(f"COPY (SELECT * FROM {view_name}) TO '{out_pq}' (FORMAT PARQUET)")
        silver_counts[view_name] = con.execute(f"SELECT COUNT(*) FROM {view_name}").fetchone()[0]

    # 3. Run Probabilistic + Deterministic Entity Resolution & MDM Survivorship
    rows = con.execute(
        """
        SELECT entity_id, legal_name, lei, COALESCE(bic, ''), jurisdiction_code,
               entity_status_code, source_system, CAST(updated_at AS VARCHAR)
        FROM silver_legal_entities_clean
        ORDER BY entity_id
        """
    ).fetchall()
    canonical_entities = [CanonicalEntity(*r) for r in rows]
    ext_records = load_external_feed(crm_csv)
    er_decisions = resolve_entities(ext_records, canonical_entities)
    er_metrics = evaluate_er_decisions(er_decisions)
    mdm_bundle = apply_mdm_survivorship(canonical_entities, er_decisions)

    # 4. Execute Gold SQL aggregation & materialize Gold MDM + Exposure Parquet
    con.execute((SQL_DIR / "gold_credit_exposure.sql").read_text(encoding="utf-8"))
    gold_exp_pq = gold_dir / "group_credit_exposure.parquet"
    con.execute(f"COPY (SELECT * FROM gold_group_credit_exposure) TO '{gold_exp_pq}' (FORMAT PARQUET)")
    group_exposure_rows = con.execute("SELECT * FROM gold_group_credit_exposure").fetchall()

    # Persist Gold Golden Entities + External Identifiers + MDM Conflicts as JSON + Parquet
    golden_rows = [
        {
            "entity_id": c.entity_id,
            "legal_name": c.legal_name,
            "lei": c.lei,
            "bic": c.bic,
            "jurisdiction_code": c.jurisdiction_code,
            "entity_status_code": c.entity_status_code,
            "source_system": c.source_system,
            "golden_source_priority": SOURCE_PRIORITY.get(c.source_system, 99),
            "updated_at": c.updated_at,
        }
        for c in mdm_bundle.canonical_entities
    ]
    (gold_dir / "golden_entities.json").write_text(json.dumps(golden_rows, indent=2), encoding="utf-8")
    con.execute(
        f"COPY (SELECT * FROM read_json_auto('{gold_dir / 'golden_entities.json'}')) "
        f"TO '{gold_dir / 'golden_entities.parquet'}' (FORMAT PARQUET)"
    )

    er_payload = {
        "metrics": er_metrics,
        "linked_identifiers": [d.__dict__ for d in mdm_bundle.linked_identifiers],
        "human_review_queue": [d.__dict__ for d in mdm_bundle.review_queue],
        "unmatched_records": [d.__dict__ for d in mdm_bundle.unmatched_records],
        "mdm_conflicts": [c.__dict__ for c in mdm_bundle.conflicts],
    }
    (gold_dir / "er_mdm_summary.json").write_text(json.dumps(er_payload, indent=2), encoding="utf-8")

    # 5. Cross-check 4-layer UBO exact product in SQL (NP_01 -> LE_01 -> LE_02 -> LE_03 -> LE_04)
    ubo_sql = con.execute(
        """
        WITH RECURSIVE chain(holder_id, target_id, depth, eff_pct) AS (
            SELECT holder_id, target_entity_id, 1, CAST(ownership_pct AS DOUBLE) / 100.0
            FROM silver_equity_holdings_clean
            WHERE holder_id = 'NP_01'
            UNION ALL
            SELECT c.holder_id, h.target_entity_id, c.depth + 1, c.eff_pct * (CAST(h.ownership_pct AS DOUBLE) / 100.0)
            FROM chain c
            JOIN silver_equity_holdings_clean h ON c.target_id = h.holder_id
            WHERE c.depth < 6
        )
        SELECT holder_id, target_id, depth, ROUND(eff_pct * 100.0, 4) AS eff_pct
        FROM chain
        WHERE target_id = 'LE_04'
        """
    ).fetchall()

    con.close()
    return {
        "bronze_counts": bronze_counts,
        "silver_counts": silver_counts,
        "er_metrics": er_metrics,
        "mdm_conflict_count": len(mdm_bundle.conflicts),
        "gold_group_exposure": [
            {
                "group_id": r[0],
                "group_name": r[1],
                "active_facility_count": int(r[2]),
                "total_exposure_eur": float(r[3]),
                "total_collateral_eur": float(r[4]),
                "collateral_coverage_pct": float(r[5]),
            }
            for r in group_exposure_rows
        ],
        "ubo_np01_to_le04": ubo_sql,
    }


if __name__ == "__main__":
    summary = run_medallion_pipeline()
    print(json.dumps(summary, indent=2))