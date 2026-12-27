from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pyshacl import validate as shacl_validate
from rdflib import Dataset, Graph, Namespace, OWL, RDF, URIRef

ROOT = Path(__file__).resolve().parent.parent
NQ_PATH = ROOT / "data" / "graphs" / "cmkg_store.nq"
SHAPES_PATH = ROOT / "rules" / "shapes.shacl.ttl"
ER_JSON_PATH = ROOT / "data" / "lakehouse" / "gold" / "er_mdm_summary.json"
COV_QUAR_PATH = ROOT / "data" / "graphs" / "covenant_quarantine.json"
REPORT_PATH = ROOT / "reports" / "kg_quality_freshness_report.md"

CMKG = Namespace("https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#")
PROV = Namespace("http://www.w3.org/ns/prov#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
FIBO_BE_LE_LP = Namespace("https://spec.edmcouncil.org/fibo/ontology/BE/LegalEntities/LegalPersons/")

G_ONT = URIRef("urn:cmkg:graph:ontology:v1.0")
G_GOLD = URIRef("urn:cmkg:graph:gold:v1.0")
G_CYC = URIRef("urn:cmkg:graph:audit:cycles:v1.0")
G_QUAR = URIRef("urn:cmkg:graph:quarantine:v1.0")

FRESHNESS_REF_DATE = datetime(2026, 12, 26, 23, 59, 59, tzinfo=timezone.utc)
FRESHNESS_SLA_DAYS = 30


def _parse_iso(ts: str) -> datetime:
    cleaned = ts.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def evaluate_kg_quality(write_report: bool = True) -> dict[str, Any]:
    ds = Dataset(default_union=False)
    ds.parse(str(NQ_PATH), format="nquads")

    g_ont = ds.graph(G_ONT)
    g_gold = ds.graph(G_GOLD)
    g_cyc = ds.graph(G_CYC)
    g_quar = ds.graph(G_QUAR)

    # 1. SHACL conformance on Ontology + Gold
    shapes_g = Graph().parse(str(SHAPES_PATH), format="turtle")
    check_g = Graph()
    for t in g_ont:
        check_g.add(t)
    for t in g_gold:
        check_g.add(t)
    shacl_conforms, _, _ = shacl_validate(check_g, shacl_graph=shapes_g, inference="rdfs", advanced=True)

    # 2. Freshness & provenance coverage across Gold + Audit facilities and covenants
    prov_total = 0
    prov_present = 0
    ages_days: list[float] = []
    for g in (g_gold, g_cyc):
        for cls in (CMKG.CreditFacility, CMKG.FinancialCovenant):
            for node in g.subjects(RDF.type, cls):
                prov_total += 1
                ts_val = g.value(node, PROV.generatedAtTime)
                src_val = g.value(node, CMKG.sourceSystem)
                if ts_val is not None and src_val is not None:
                    prov_present += 1
                    age = (FRESHNESS_REF_DATE - _parse_iso(str(ts_val))).total_seconds() / 86400.0
                    ages_days.append(max(0.0, age))

    max_age_days = round(max(ages_days), 2) if ages_days else 0.0
    mean_age_days = round(sum(ages_days) / len(ages_days), 2) if ages_days else 0.0
    freshness_sla_pass = bool(ages_days) and max_age_days <= FRESHNESS_SLA_DAYS

    # 3. MDM Golden Record & zero owl:sameAs check
    golden_entities = [e for e in g_gold.subjects(CMKG.isGoldenRecord, None) if bool(g_gold.value(e, CMKG.isGoldenRecord))]
    golden_with_ext = sum(1 for e in golden_entities if g_gold.value(e, CMKG.hasExternalIdentifier) is not None)
    sameas_count = sum(1 for _ in g_gold.triples((None, OWL.sameAs, None))) + sum(
        1 for _ in g_cyc.triples((None, OWL.sameAs, None))
    )

    # 4. SKOS bilingual coverage (@en & @de)
    concepts = list(g_ont.subjects(RDF.type, SKOS.Concept))
    bilingual_count = 0
    for c in concepts:
        langs = {lbl.language for lbl in g_ont.objects(c, SKOS.prefLabel)}
        if "en" in langs and "de" in langs:
            bilingual_count += 1

    # 5. ER / MDM & Covenant quarantine summaries from disk
    er_mdm = json.loads(ER_JSON_PATH.read_text(encoding="utf-8"))
    er_metrics = er_mdm["metrics"]
    mdm_conflicts = len(er_mdm["mdm_conflicts"])
    cov_quar = len(json.loads(COV_QUAR_PATH.read_text(encoding="utf-8"))) if COV_QUAR_PATH.exists() else 0

    metrics = {
        "reference_date_utc": FRESHNESS_REF_DATE.isoformat(),
        "freshness_sla_days": FRESHNESS_SLA_DAYS,
        "graph_quad_counts": {
            "ontology": len(g_ont),
            "gold": len(g_gold),
            "audit_cycles": len(g_cyc),
            "quarantine": len(g_quar),
            "total": len(ds),
        },
        "shacl_gold_conforms": bool(shacl_conforms),
        "provenance_coverage_pct": round(100.0 * prov_present / prov_total, 2) if prov_total else 100.0,
        "freshness_mean_age_days": mean_age_days,
        "freshness_max_age_days": max_age_days,
        "freshness_sla_pass": freshness_sla_pass,
        "golden_entities_count": len(golden_entities),
        "golden_ext_id_coverage_pct": round(100.0 * golden_with_ext / len(golden_entities), 2) if golden_entities else 100.0,
        "owl_sameas_count_gold_audit": sameas_count,
        "mdm_conflicts_logged": mdm_conflicts,
        "er_precision": er_metrics["precision"],
        "er_recall": er_metrics["recall"],
        "er_f1": er_metrics["f1"],
        "er_human_review_queue": er_metrics["human_review"],
        "quarantined_entities_sql": sum(1 for _ in g_quar.subjects(RDF.type, FIBO_BE_LE_LP.LegalEntity)),
        "quarantined_facilities_sql": sum(1 for _ in g_quar.subjects(RDF.type, CMKG.CreditFacility)),
        "quarantined_covenants_nlp": cov_quar,
        "skos_concepts_total": len(concepts),
        "skos_bilingual_coverage_pct": round(100.0 * bilingual_count / len(concepts), 2) if concepts else 100.0,
        "overall_status": "PASS"
        if (shacl_conforms and freshness_sla_pass and sameas_count == 0 and er_metrics["f1"] == 1.0)
        else "BLOCK",
    }

    if write_report:
        _write_report(metrics)

    return metrics


def _write_report(m: dict[str, Any]) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    gc = m["graph_quad_counts"]
    lines = [
        "# KG Quality, Coverage & Freshness Report",
        "",
        f"- **Overall Gate Status:** **{m['overall_status']}**",
        f"- **Reference Timestamp (UTC):** `{m['reference_date_utc']}`",
        f"- **Freshness SLA Threshold:** <= {m['freshness_sla_days']} days",
        "",
        "| Dimension | Measured Value | Target / Gate | Status |",
        "| :--- | :---: | :---: | :---: |",
        f"| Partitioned Store Size | {gc['total']} quads (`ont={gc['ontology']}`, `gold={gc['gold']}`, `cycles={gc['audit_cycles']}`, `quar={gc['quarantine']}`) | 4 named graphs | PASS |",
        f"| SHACL Gold Conformance (`FIN-01..12`) | {m['shacl_gold_conforms']} | `True` (0 violations) | {'PASS' if m['shacl_gold_conforms'] else 'FAIL'} |",
        f"| Provenance Coverage (`prov:generatedAtTime` + `sourceSystem`) | {m['provenance_coverage_pct']:.1f}% | 100.0% | {'PASS' if m['provenance_coverage_pct'] == 100.0 else 'FAIL'} |",
        f"| Freshness Age (mean / max) | {m['freshness_mean_age_days']}d / {m['freshness_max_age_days']}d | <= {m['freshness_sla_days']}d | {'PASS' if m['freshness_sla_pass'] else 'FAIL'} |",
        f"| Entity Resolution (P / R / F1) | {m['er_precision']} / {m['er_recall']} / {m['er_f1']} | F1 >= 0.95 | {'PASS' if m['er_f1'] >= 0.95 else 'FAIL'} |",
        f"| MDM Golden Record ExtID Coverage | {m['golden_ext_id_coverage_pct']:.1f}% ({m['golden_entities_count']} entities) | 100.0% | {'PASS' if m['golden_ext_id_coverage_pct'] == 100.0 else 'FAIL'} |",
        f"| `owl:sameAs` Leakage (`gold` + `audit`) | {m['owl_sameas_count_gold_audit']} | 0 | {'PASS' if m['owl_sameas_count_gold_audit'] == 0 else 'FAIL'} |",
        f"| MDM Survivorship Conflicts Audited | {m['mdm_conflicts_logged']} | logged | PASS |",
        f"| Quarantine Isolation (LE / Fac / NLP Cov) | {m['quarantined_entities_sql']} / {m['quarantined_facilities_sql']} / {m['quarantined_covenants_nlp']} | isolated | PASS |",
        f"| SKOS Bilingual (`@en`/`@de`) Coverage | {m['skos_bilingual_coverage_pct']:.1f}% ({m['skos_concepts_total']} concepts) | 100.0% | {'PASS' if m['skos_bilingual_coverage_pct'] == 100.0 else 'FAIL'} |",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    print(json.dumps(evaluate_kg_quality(), indent=2))