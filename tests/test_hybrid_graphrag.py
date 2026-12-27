from __future__ import annotations

from fastapi.testclient import TestClient

from retrieval.eval_graphrag import run_graphrag_eval
from service.api import app


def test_hybrid_graphrag_outperforms_vector_baseline() -> None:
    summary = run_graphrag_eval(write_report=False)
    vb = summary["vector_baseline"]
    hg = summary["hybrid_graphrag"]

    assert summary["total_questions"] == 20
    assert hg["exact_multihop_hits"] == 20
    assert hg["mean_fact_recall"] == 1.0
    assert hg["citation_rate"] == 1.0
    assert hg["mean_fact_recall"] > vb["mean_fact_recall"]
    assert hg["exact_multihop_hits"] > vb["exact_multihop_hits"]


def test_fastapi_endpoints() -> None:
    client = TestClient(app)

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    r_ubo = client.get("/v1/ubo-trace/LE_04")
    assert r_ubo.status_code == 200
    ubo_body = r_ubo.json()
    assert ubo_body["entity_id"] == "LE_04"
    assert any(u["person_id"] == "NP_01" and u["total_effective_stake_pct"] == 31.4 for u in ubo_body["ubos"])

    r_404 = client.get("/v1/ubo-trace/LE_99")
    assert r_404.status_code == 404

    r_exp_gold = client.get("/v1/group-exposure")
    assert r_exp_gold.status_code == 200
    assert r_exp_gold.json()["group_count"] == 4
    assert r_exp_gold.json()["groups"][0]["group_id"] == "GRP_04"
    assert r_exp_gold.json()["groups"][0]["total_exposure_eur"] == 74055000.0

    r_exp_all = client.get("/v1/group-exposure?include_audit=true")
    assert r_exp_all.status_code == 200
    assert r_exp_all.json()["group_count"] == 5

    r_search = client.post(
        "/v1/hybrid-search",
        json={"question": "Which active credit facility triggers sanction contagion via its guarantor FAC_05?", "top_k": 3},
    )
    assert r_search.status_code == 200
    s_body = r_search.json()
    assert s_body["engine"] == "hybrid_graphrag_ontology_guided"
    assert any("NP_09" in f for f in s_body["graph_facts"])

    r_kg = client.get("/v1/kg-health")
    assert r_kg.status_code == 200
    assert r_kg.json()["overall_status"] == "PASS"
    assert r_kg.json()["owl_sameas_count_gold_audit"] == 0