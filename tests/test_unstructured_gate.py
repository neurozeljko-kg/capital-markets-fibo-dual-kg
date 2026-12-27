from __future__ import annotations

from pathlib import Path

import duckdb
from rdflib import Dataset, Namespace

from ingestion.unstructured.covenant_extractor import extract_and_gate_covenants

ROOT = Path(__file__).resolve().parent.parent
CMKG = Namespace("https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#")


def test_unstructured_covenant_shacl_gate_quarantines_bad_extractions() -> None:
    lh_bronze = ROOT / "data" / "lakehouse" / "bronze"
    con = duckdb.connect(database=":memory:")
    ent_rows = con.execute(
        f"SELECT entity_id, legal_name FROM read_parquet('{lh_bronze / 'legal_entities.parquet'}') "
        "WHERE entity_id NOT IN ('LE_24', 'LE_25')"
    ).fetchall()
    fac_rows = con.execute(
        f"SELECT facility_id, borrower_id FROM read_parquet('{lh_bronze / 'credit_facilities.parquet'}') "
        "WHERE facility_id <> 'FAC_15'"
    ).fetchall()
    con.close()

    valid_facilities = {fid: bid for fid, bid in fac_rows}
    name_to_id = {name: eid for eid, name in ent_rows}

    accepted, quarantined = extract_and_gate_covenants(
        valid_facilities=valid_facilities,
        canonical_name_to_id=name_to_id,
    )
    assert len(accepted) == 7
    assert sorted(q.covenant_id for q in quarantined) == ["COV_Q1", "COV_Q2", "COV_Q3"]

    for cov in accepted:
        assert cov.char_end > cov.char_start
        assert cov.source_document_uri.startswith("https://")
        assert float(cov.extraction_confidence) >= 0.80
        assert float(cov.threshold_value) > 0.0

    # Ensure quarantined covenants never entered the Gold named graph
    ds = Dataset(default_union=False)
    ds.parse(str(ROOT / "data" / "graphs" / "cmkg_store.nq"), format="nquads")
    g_gold = ds.graph("urn:cmkg:graph:gold:v1.0")
    for bad_id in ("COV_Q1", "COV_Q2", "COV_Q3"):
        assert list(g_gold.triples((CMKG[f"Covenant_{bad_id}"], None, None))) == []