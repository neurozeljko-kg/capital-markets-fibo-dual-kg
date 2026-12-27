from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from retrieval.hybrid_graphrag import HybridGraphRAGEngine
from retrieval.vector_baseline import VectorBaselineRetriever

REPORT_PATH = ROOT / "reports" / "graphrag_eval_report.md"

EVAL_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "GR-01",
        "category": "4-Layer UBO",
        "question": "Who is the ultimate beneficial owner of RheinWerk Industrial GmbH (LE_04) and what is their effective stake through the 4-layer ownership chain?",
        "required_facts": ["NP_01", "LE_01", "LE_02", "LE_03", "31.4"],
    },
    {
        "id": "GR-02",
        "category": "Multi-Hop Ownership",
        "question": "What is the effective stake of NP_01 in Emerald Isle Capital DAC (LE_03) via intermediate holding companies?",
        "required_facts": ["NP_01", "LE_01", "LE_02", "40.0"],
    },
    {
        "id": "GR-03",
        "category": "Sanction Contagion",
        "question": "Which active credit facility triggers sanction contagion risk through its guarantor and which entities carry SanctionContagionRisk?",
        "required_facts": ["FAC_05", "LE_09", "LE_10", "NP_09", "SanctionContagionRisk"],
    },
    {
        "id": "GR-04",
        "category": "Sanction Ownership",
        "question": "Who owns the sanctioned guarantor of facility FAC_05 and at what percentage?",
        "required_facts": ["LE_10", "NP_09", "Viktor Morozov", "100"],
    },
    {
        "id": "GR-05",
        "category": "SWRL Risk Aggregation",
        "question": "List all high-risk counterparties derived across sanction contagion and breached covenant facilities.",
        "required_facts": ["LE_09", "LE_10", "LE_12", "LE_16"],
    },
    {
        "id": "GR-06",
        "category": "Covenant Breach Exposure",
        "question": "Which breached facilities exist across the portfolio and what are their EUR exposures?",
        "required_facts": ["FAC_10", "35000000", "FAC_07", "30000000"],
    },
    {
        "id": "GR-07",
        "category": "Group Aggregation",
        "question": "What is the total active EUR credit exposure for Meridian Maritime Group (GRP_04)?",
        "required_facts": ["GRP_04", "74055000"],
    },
    {
        "id": "GR-08",
        "category": "Group Aggregation",
        "question": "What is the total active EUR credit exposure for Alpine BioEnergy Group (GRP_03)?",
        "required_facts": ["GRP_03", "54200000"],
    },
    {
        "id": "GR-09",
        "category": "Dual-Class Voting",
        "question": "Identify the dual-class voting vs capital ownership discrepancy on Alpine BioEnergy Holding AG (LE_11).",
        "required_facts": ["NP_03", "60", "75", "SuperVote"],
    },
    {
        "id": "GR-10",
        "category": "Circular Cycle Audit",
        "question": "Which legal entities participate in the hidden circular ownership cycle?",
        "required_facts": ["LE_21", "LE_22", "LE_23", "audit:cycles"],
    },
    {
        "id": "GR-11",
        "category": "Audit Scope Exposure",
        "question": "Including the audit cycles graph, what is the EUR exposure of Cygnus Structured Group (GRP_05) on FAC_14?",
        "required_facts": ["GRP_05", "FAC_14", "9540000"],
    },
    {
        "id": "GR-12",
        "category": "Quarantine Isolation",
        "question": "Which entities are quarantined due to invalid LEI or oversubscribed ownership over 100%?",
        "required_facts": ["LE_24", "LE_25", "quarantine"],
    },
    {
        "id": "GR-13",
        "category": "Dissolved Borrower",
        "question": "Which active credit facility on a dissolved legal entity was routed to quarantine?",
        "required_facts": ["FAC_15", "LE_25", "Dissolved"],
    },
    {
        "id": "GR-14",
        "category": "NLP Covenant Gate",
        "question": "Which extracted covenants were rejected and quarantined by the SHACL ingestion gate?",
        "required_facts": ["COV_Q1", "COV_Q2", "COV_Q3"],
    },
    {
        "id": "GR-15",
        "category": "Covenant Provenance",
        "question": "Give the source document and observed leverage ratio for the breached covenant on FAC_07.",
        "required_facts": ["doc_03_alpine_biofuels_fac07.txt", "COV_04", "4.20", "3.50"],
    },
    {
        "id": "GR-16",
        "category": "Covenant Provenance",
        "question": "Give the source document and observed leverage ratio for the breached covenant on FAC_10.",
        "required_facts": ["doc_04_meridian_container_fac10.txt", "COV_06", "4.65", "4.00"],
    },
    {
        "id": "GR-17",
        "category": "Guarantor Blast Radius",
        "question": "What is the guarantor blast radius in EUR for Meridian Maritime Holdings PLC (LE_15)?",
        "required_facts": ["LE_15", "FAC_10", "FAC_11", "FAC_12", "69960000"],
    },
    {
        "id": "GR-18",
        "category": "SKOS Hierarchy Rollup",
        "question": "Which borrowers are domiciled in the European Union (EU) according to the SKOS jurisdiction hierarchy?",
        "required_facts": ["LE_03", "LE_04", "LE_07", "LE_08", "LE_09", "LE_12", "LE_13", "LE_16", "LE_17"],
    },
    {
        "id": "GR-19",
        "category": "MDM Survivorship",
        "question": "Explain the MDM attribute conflict on entity status for LE_04 between GLEIF and CRM_Legacy.",
        "required_facts": ["LE_04", "ACTIVE", "IN_LIQUIDATION", "CRM_Legacy"],
    },
    {
        "id": "GR-20",
        "category": "SKOS & Zero sameAs",
        "question": "Disambiguate 'funding vehicle' and 'group parent' via SKOS and report the owl:sameAs link count.",
        "required_facts": ["ENT-SPV", "ENT-HOLDCO", "0"],
    },
]


def _norm_for_match(text: str) -> str:
    return text.replace(",", "").lower()


def _score_response(resp: dict[str, Any], required: list[str]) -> tuple[float, bool, bool]:
    hay = _norm_for_match(resp["context_text"])
    hits = sum(1 for tok in required if _norm_for_match(tok) in hay)
    recall = hits / len(required) if required else 1.0
    exact_hit = hits == len(required)
    has_citation = bool(resp.get("citations"))
    return recall, exact_hit, has_citation


def run_graphrag_eval(write_report: bool = True) -> dict[str, Any]:
    vec = VectorBaselineRetriever()
    hyb = HybridGraphRAGEngine()

    rows: list[dict[str, Any]] = []
    v_rec_sum = h_rec_sum = 0.0
    v_exact = h_exact = v_cite = h_cite = 0

    for item in EVAL_QUESTIONS:
        vr = vec.retrieve(item["question"], top_k=3)
        hr = hyb.query(item["question"], top_k=3)

        v_rec, v_ex, v_ci = _score_response(vr, item["required_facts"])
        h_rec, h_ex, h_ci = _score_response(hr, item["required_facts"])

        v_rec_sum += v_rec
        h_rec_sum += h_rec
        v_exact += int(v_ex)
        h_exact += int(h_ex)
        v_cite += int(v_ci)
        h_cite += int(h_ci)

        rows.append(
            {
                "id": item["id"],
                "category": item["category"],
                "vector_recall": round(v_rec, 3),
                "hybrid_recall": round(h_rec, 3),
                "vector_exact": v_ex,
                "hybrid_exact": h_ex,
                "vector_cited": v_ci,
                "hybrid_cited": h_ci,
            }
        )

    n = len(EVAL_QUESTIONS)
    summary = {
        "total_questions": n,
        "vector_baseline": {
            "mean_fact_recall": round(v_rec_sum / n, 4),
            "exact_multihop_hits": v_exact,
            "exact_multihop_rate": round(v_exact / n, 4),
            "citation_rate": round(v_cite / n, 4),
        },
        "hybrid_graphrag": {
            "mean_fact_recall": round(h_rec_sum / n, 4),
            "exact_multihop_hits": h_exact,
            "exact_multihop_rate": round(h_exact / n, 4),
            "citation_rate": round(h_cite / n, 4),
        },
        "per_question": rows,
    }

    if write_report:
        _write_report(summary)

    return summary


def _write_report(summary: dict[str, Any]) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    vb = summary["vector_baseline"]
    hg = summary["hybrid_graphrag"]
    lines = [
        "# Retrieval Evaluation: Vector-Only RAG vs. Ontology-Guided Hybrid GraphRAG",
        "",
        f"- **Questions Evaluated:** {summary['total_questions']} multi-hop capital markets queries",
        "- **Baseline:** TF-IDF cosine similarity (`top_k=3`) over raw credit agreements + flat entity cards (no graph traversal or SWRL inference)",
        "- **Hybrid GraphRAG:** Vector seeds + entity/SKOS linking + partitioned named-graph traversal (`ontology` / `gold` / `audit:cycles` / `quarantine`)",
        "",
        "> **Scope Note:** Deterministic specification benchmark over the synthetic CMKG corpus and corpus-specific queries — measures multi-hop structural recall and provenance grounding rather than open-world LLM fluency.",
        "",
        "## Summary Metrics",
        "",
        "| Metric | Vector-Only Baseline | Hybrid GraphRAG | Delta |",
        "| :--- | :---: | :---: | :---: |",
        f"| Mean Required Fact Recall | {vb['mean_fact_recall'] * 100:.1f}% | **{hg['mean_fact_recall'] * 100:.1f}%** | +{(hg['mean_fact_recall'] - vb['mean_fact_recall']) * 100:.1f} pp |",
        f"| Exact Multi-Hop Hit Rate | {vb['exact_multihop_hits']}/{summary['total_questions']} ({vb['exact_multihop_rate'] * 100:.1f}%) | **{hg['exact_multihop_hits']}/{summary['total_questions']} ({hg['exact_multihop_rate'] * 100:.1f}%)** | +{hg['exact_multihop_hits'] - vb['exact_multihop_hits']} |",
        f"| Provenance Citation Rate | {vb['citation_rate'] * 100:.1f}% | **{hg['citation_rate'] * 100:.1f}%** | +{(hg['citation_rate'] - vb['citation_rate']) * 100:.1f} pp |",
        "",
        "## Per-Question Breakdown",
        "",
        "| ID | Category | Vector Recall | Hybrid Recall | Vector Exact | Hybrid Exact |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for r in summary["per_question"]:
        lines.append(
            f"| `{r['id']}` | {r['category']} | {r['vector_recall'] * 100:.0f}% | {r['hybrid_recall'] * 100:.0f}% | "
            f"{'PASS' if r['vector_exact'] else 'MISS'} | **{'PASS' if r['hybrid_exact'] else 'MISS'}** |"
        )
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    print(json.dumps(run_graphrag_eval(), indent=2))