from __future__ import annotations

from pathlib import Path

import duckdb
from rdflib import Dataset, OWL

from ingestion.entity_resolution.resolver import (
    CanonicalEntity,
    evaluate_er_decisions,
    load_external_feed,
    resolve_entities,
)
from ingestion.entity_resolution.survivorship import apply_mdm_survivorship

ROOT = Path(__file__).resolve().parent.parent


def test_er_precision_recall_and_mdm_survivorship() -> None:
    silver_pq = ROOT / "data" / "lakehouse" / "silver" / "legal_entities_clean.parquet"
    crm_csv = ROOT / "ingestion" / "entity_resolution" / "messy_crm_feed.csv"

    con = duckdb.connect(database=":memory:")
    rows = con.execute(
        f"""
        SELECT entity_id, legal_name, lei, COALESCE(bic, ''), jurisdiction_code,
               entity_status_code, source_system, CAST(updated_at AS VARCHAR)
        FROM read_parquet('{silver_pq}')
        ORDER BY entity_id
        """
    ).fetchall()
    con.close()

    canonical = [CanonicalEntity(*r) for r in rows]
    ext = load_external_feed(crm_csv)
    decisions = resolve_entities(ext, canonical)
    metrics = evaluate_er_decisions(decisions)

    assert metrics["precision"] == 1.0
    assert metrics["recall"] == 1.0
    assert metrics["f1"] == 1.0
    assert metrics["fp"] == 0
    assert metrics["auto_merged"] == 12
    assert metrics["human_review"] == 3
    assert metrics["no_match"] == 3
    assert metrics["exact_disposition_accuracy"] == 1.0

    bundle = apply_mdm_survivorship(canonical, decisions)
    assert len(bundle.conflicts) == 14
    le04_status_conflicts = [
        c for c in bundle.conflicts if c.entity_id == "LE_04" and c.attribute_name == "entity_status_code"
    ]
    assert le04_status_conflicts
    assert le04_status_conflicts[0].winning_value == "ACTIVE"
    assert le04_status_conflicts[0].overridden_value == "IN_LIQUIDATION"


def test_zero_owl_sameas_in_gold_and_audit() -> None:
    ds = Dataset(default_union=False)
    ds.parse(str(ROOT / "data" / "graphs" / "cmkg_store.nq"), format="nquads")
    for g_uri in ("urn:cmkg:graph:gold:v1.0", "urn:cmkg:graph:audit:cycles:v1.0"):
        g = ds.graph(g_uri)
        assert list(g.triples((None, OWL.sameAs, None))) == []