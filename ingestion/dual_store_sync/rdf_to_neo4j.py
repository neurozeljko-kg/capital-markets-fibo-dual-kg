from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rdflib import Dataset, Literal, Namespace, RDF, RDFS, URIRef

ROOT = Path(__file__).resolve().parent.parent.parent
NQ_PATH = ROOT / "data" / "graphs" / "cmkg_store.nq"
SNAPSHOT_PATH = ROOT / "data" / "graphs" / "neo4j_lpg_snapshot.json"
CONSTRAINTS_PATH = ROOT / "data" / "graphs" / "neo4j_constraints.cypher"

CMKG = Namespace("https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#")
PROV = Namespace("http://www.w3.org/ns/prov#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
FIBO_BE_LE_LP = Namespace("https://spec.edmcouncil.org/fibo/ontology/BE/LegalEntities/LegalPersons/")
FIBO_FND_AAP_PPL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/AgentsAndPeople/People/")
FIBO_FND_REL_REL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/Relations/Relations/")
FIBO_FBC_DAE_DBT = Namespace("https://spec.edmcouncil.org/fibo/ontology/FBC/DebtAndEquities/Debt/")
FIBO_FBC_FI_FI = Namespace("https://spec.edmcouncil.org/fibo/ontology/FBC/FinancialInstruments/FinancialInstruments/")
FIBO_FND_PTY_RL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/Parties/Roles/")

GRAPH_SCOPE_MAP = {
    "urn:cmkg:graph:ontology:v1.0": "ontology",
    "urn:cmkg:graph:gold:v1.0": "gold",
    "urn:cmkg:graph:audit:cycles:v1.0": "audit_cycles",
    "urn:cmkg:graph:quarantine:v1.0": "quarantine",
}

NODE_TYPE_LABELS: dict[URIRef, str] = {
    CMKG.CorporateGroup: "CorporateGroup",
    FIBO_BE_LE_LP.LegalEntity: "LegalEntity",
    FIBO_FND_AAP_PPL.NaturalPerson: "NaturalPerson",
    CMKG.EquityHolding: "EquityHolding",
    CMKG.CreditFacility: "CreditFacility",
    FIBO_FBC_DAE_DBT.Collateral: "Collateral",
    CMKG.FinancialCovenant: "FinancialCovenant",
    CMKG.ExternalIdentifier: "ExternalIdentifier",
    CMKG.MDMConflictRecord: "MDMConflictRecord",
    CMKG.UltimateBeneficialOwnerRole: "UltimateBeneficialOwnerRole",
    CMKG.ShareholderRole: "ShareholderRole",
    CMKG.BorrowerRole: "BorrowerRole",
    CMKG.LenderRole: "LenderRole",
    CMKG.GuarantorRole: "GuarantorRole",
    CMKG.SanctionedParty: "SanctionedParty",
    CMKG.SanctionContagionRisk: "SanctionContagionRisk",
    CMKG.BreachedCovenant: "BreachedCovenant",
    CMKG.BreachedFacility: "BreachedFacility",
    CMKG.HighRiskCounterparty: "HighRiskCounterparty",
    SKOS.Concept: "SKOSConcept",
}

ROLE_SUBTYPES = {
    "UltimateBeneficialOwnerRole",
    "ShareholderRole",
    "BorrowerRole",
    "LenderRole",
    "GuarantorRole",
}

REL_PREDICATES: dict[URIRef, str] = {
    CMKG.holdsEquityIn: "HOLDS_EQUITY_IN",
    CMKG.controls: "CONTROLS",
    CMKG.indirectlyControls: "INDIRECTLY_CONTROLS",
    CMKG.hasHolder: "HAS_HOLDER",
    CMKG.holdsShareInEntity: "HOLDS_SHARE_IN",
    CMKG.belongsToGroup: "BELONGS_TO_GROUP",
    CMKG.hasFacility: "HAS_FACILITY",
    FIBO_FBC_DAE_DBT.hasBorrower: "HAS_BORROWER",
    FIBO_FBC_DAE_DBT.hasLender: "HAS_LENDER",
    FIBO_FBC_DAE_DBT.hasGuarantor: "HAS_GUARANTOR",
    FIBO_FBC_DAE_DBT.isCollateralizedBy: "IS_COLLATERALIZED_BY",
    CMKG.appliesToFacility: "APPLIES_TO_FACILITY",
    CMKG.hasExternalIdentifier: "HAS_EXTERNAL_IDENTIFIER",
    CMKG.identifiesEntity: "IDENTIFIES_ENTITY",
    CMKG.hasMDMConflict: "HAS_MDM_CONFLICT",
    FIBO_FND_PTY_RL.playsRole: "PLAYS_ROLE",
    FIBO_FND_PTY_RL.isPlayedBy: "IS_PLAYED_BY",
    CMKG.inContextOf: "IN_CONTEXT_OF",
    CMKG.hasJurisdiction: "HAS_JURISDICTION",
    CMKG.hasEntityType: "HAS_ENTITY_TYPE",
    CMKG.hasEntityStatus: "HAS_ENTITY_STATUS",
    CMKG.hasInstrumentType: "HAS_INSTRUMENT_TYPE",
    SKOS.broader: "SKOS_BROADER",
}

PROP_NAMES: dict[URIRef, str] = {
    RDFS.label: "label",
    FIBO_FND_REL_REL.hasLegalName: "legalName",
    FIBO_FND_REL_REL.hasFormalName: "formalName",
    CMKG.leiValue: "leiValue",
    CMKG.isSanctioned: "isSanctioned",
    CMKG.isGoldenRecord: "isGoldenRecord",
    CMKG.goldenSourcePriority: "goldenSourcePriority",
    CMKG.sourceSystem: "sourceSystem",
    CMKG.identifierSchemeName: "identifierSchemeName",
    CMKG.identifierValue: "identifierValue",
    CMKG.erMatchConfidence: "erMatchConfidence",
    CMKG.erMatchMethod: "erMatchMethod",
    CMKG.conflictAttribute: "conflictAttribute",
    CMKG.winningValue: "winningValue",
    CMKG.overriddenValue: "overriddenValue",
    CMKG.ownershipPercentage: "ownershipPercentage",
    CMKG.votingRightsPercentage: "votingRightsPercentage",
    CMKG.shareClass: "shareClass",
    CMKG.effectiveDate: "effectiveDate",
    CMKG.terminationDate: "terminationDate",
    CMKG.facilityId: "facilityId",
    CMKG.facilityStatus: "facilityStatus",
    CMKG.currencyCode: "currencyCode",
    CMKG.principalAmount: "principalAmount",
    FIBO_FBC_FI_FI.hasMaturityDate: "maturityDate",
    CMKG.collateralType: "collateralType",
    CMKG.collateralValue: "collateralValue",
    CMKG.metricName: "metricName",
    CMKG.thresholdOperator: "thresholdOperator",
    CMKG.thresholdValue: "thresholdValue",
    CMKG.observedValue: "observedValue",
    CMKG.extractionConfidence: "extractionConfidence",
    CMKG.isBreached: "isBreached",
    CMKG.sourceDocumentURI: "sourceDocumentURI",
    CMKG.sourceCharStart: "sourceCharStart",
    CMKG.sourceCharEnd: "sourceCharEnd",
    CMKG.sourceExcerpt: "sourceExcerpt",
    PROV.generatedAtTime: "generatedAtTime",
    PROV.wasDerivedFrom: "wasDerivedFrom",
    SKOS.notation: "notation",
}

CONSTRAINTS_CYPHER = """\
// CMKG Neo4j 5 Community Constraints & Indexes
CREATE CONSTRAINT cmkg_node_id IF NOT EXISTS FOR (n:CMKGResource) REQUIRE n.id IS UNIQUE;
CREATE INDEX cmkg_entity_lei IF NOT EXISTS FOR (n:LegalEntity) ON (n.leiValue);
CREATE INDEX cmkg_entity_scope IF NOT EXISTS FOR (n:LegalEntity) ON (n.graphScope);
CREATE INDEX cmkg_facility_id IF NOT EXISTS FOR (n:CreditFacility) ON (n.facilityId);
CREATE INDEX cmkg_facility_scope IF NOT EXISTS FOR (n:CreditFacility) ON (n.graphScope);
CREATE INDEX cmkg_holding_scope IF NOT EXISTS FOR (n:EquityHolding) ON (n.graphScope);
CREATE INDEX cmkg_skos_notation IF NOT EXISTS FOR (n:SKOSConcept) ON (n.notation);
"""


def _local_id(uri: URIRef) -> str:
    s = str(uri)
    return s.split("#", 1)[1] if "#" in s else s.rsplit("/", 1)[1]


def _coerce_literal(lit: Literal) -> Any:
    val = lit.toPython()
    if isinstance(val, (bool, int, float, str)):
        return val
    return float(val) if hasattr(val, "__float__") else str(val)


def project_rdf_to_lpg(nq_path: Path = NQ_PATH) -> dict[str, Any]:
    """Deterministically project cmkg_store.nq into a Neo4j LPG JSON structure."""
    ds = Dataset(default_union=False)
    ds.parse(str(nq_path), format="nquads")

    nodes: dict[str, dict[str, Any]] = {}
    edges: dict[tuple[str, str, str, str], dict[str, Any]] = {}

    # Pass 1: discover typed domain & SKOS nodes per named graph
    for g in ds.graphs():
        g_uri = str(g.identifier)
        scope = GRAPH_SCOPE_MAP.get(g_uri)
        if not scope:
            continue
        for s, _, o in g.triples((None, RDF.type, None)):
            if not isinstance(s, URIRef) or not isinstance(o, URIRef):
                continue
            label = NODE_TYPE_LABELS.get(o)
            if not label:
                continue
            nid = _local_id(s)
            entry = nodes.setdefault(
                nid,
                {
                    "id": nid,
                    "iri": str(s),
                    "labels": {"CMKGResource"},
                    "props": {"graphScope": scope},
                },
            )
            entry["labels"].add(label)
            if label in ROLE_SUBTYPES:
                entry["labels"].add("Role")
            # Prefer non-ontology scope if a concept/resource is also in gold
            if entry["props"]["graphScope"] == "ontology" and scope != "ontology":
                entry["props"]["graphScope"] = scope

    # Pass 2: collect node properties & SKOS multilingual labels
    for g in ds.graphs():
        scope = GRAPH_SCOPE_MAP.get(str(g.identifier))
        if not scope:
            continue
        for s, p, o in g:
            if not isinstance(s, URIRef):
                continue
            nid = _local_id(s)
            if nid not in nodes:
                continue
            props = nodes[nid]["props"]

            if p in (SKOS.prefLabel, SKOS.altLabel, SKOS.hiddenLabel) and isinstance(o, Literal):
                lang = o.language or "und"
                val = str(o)
                if p == SKOS.prefLabel:
                    props[f"prefLabel_{lang}"] = val
                elif p == SKOS.altLabel:
                    props.setdefault("altLabels", set()).add(val)
                else:
                    props.setdefault("hiddenLabels", set()).add(val)
                continue

            prop_key = PROP_NAMES.get(p)
            if not prop_key:
                continue
            if isinstance(o, Literal):
                if p == RDFS.label and o.language and o.language != "en":
                    continue
                props[prop_key] = _coerce_literal(o)
            elif p == PROV.wasDerivedFrom and isinstance(o, URIRef):
                props[prop_key] = str(o)

    # Pass 3: collect directed edges between projected LPG nodes
    for g in ds.graphs():
        scope = GRAPH_SCOPE_MAP.get(str(g.identifier))
        if not scope:
            continue
        for s, p, o in g:
            if not (isinstance(s, URIRef) and isinstance(o, URIRef)):
                continue
            rel_type = REL_PREDICATES.get(p)
            if not rel_type:
                continue
            src_id = _local_id(s)
            dst_id = _local_id(o)
            if src_id not in nodes or dst_id not in nodes:
                continue
            ekey = (src_id, rel_type, dst_id, scope)
            edges[ekey] = {
                "from": src_id,
                "to": dst_id,
                "type": rel_type,
                "props": {"graphScope": scope},
            }

    # Normalize sets into sorted lists for deterministic serialization
    node_list: list[dict[str, Any]] = []
    for nid in sorted(nodes.keys()):
        n = nodes[nid]
        clean_props: dict[str, Any] = {}
        for k, v in sorted(n["props"].items()):
            clean_props[k] = sorted(v) if isinstance(v, set) else v
        node_list.append(
            {
                "id": n["id"],
                "iri": n["iri"],
                "labels": sorted(n["labels"]),
                "props": clean_props,
            }
        )

    edge_list = [edges[k] for k in sorted(edges.keys())]

    label_counts: dict[str, int] = {}
    for n in node_list:
        for lbl in n["labels"]:
            if lbl != "CMKGResource":
                label_counts[lbl] = label_counts.get(lbl, 0) + 1

    edge_counts: dict[str, int] = {}
    for e in edge_list:
        edge_counts[e["type"]] = edge_counts.get(e["type"], 0) + 1

    return {
        "metadata": {
            "source_nquads": str(nq_path.relative_to(ROOT)),
            "node_count": len(node_list),
            "edge_count": len(edge_list),
            "label_counts": dict(sorted(label_counts.items())),
            "edge_counts": dict(sorted(edge_counts.items())),
        },
        "nodes": node_list,
        "edges": edge_list,
    }


def export_lpg_snapshot(
    nq_path: Path = NQ_PATH,
    out_json: Path = SNAPSHOT_PATH,
    out_cypher: Path = CONSTRAINTS_PATH,
) -> dict[str, Any]:
    lpg = project_rdf_to_lpg(nq_path)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(lpg, indent=2), encoding="utf-8")
    out_cypher.write_text(CONSTRAINTS_CYPHER, encoding="utf-8")
    return lpg


def load_into_neo4j(
    uri: str = "bolt://localhost:7687",
    user: str = "neo4j",
    password: str = "cmkg_local_dev",
    lpg: dict[str, Any] | None = None,
) -> dict[str, int]:
    """Load the deterministic LPG projection into a live Neo4j 5 instance."""
    from neo4j import GraphDatabase

    if lpg is None:
        lpg = project_rdf_to_lpg()

    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session() as session:
            # Reset existing CMKG nodes cleanly for idempotent reloads
            session.run("MATCH (n:CMKGResource) DETACH DELETE n")
            for stmt in CONSTRAINTS_CYPHER.splitlines():
                stmt = stmt.strip()
                if stmt and not stmt.startswith("//"):
                    session.run(stmt)

            # Group nodes by label combination for batched UNWIND MERGE
            by_labels: dict[tuple[str, ...], list[dict[str, Any]]] = {}
            for n in lpg["nodes"]:
                key = tuple(n["labels"])
                by_labels.setdefault(key, []).append({"id": n["id"], "iri": n["iri"], "props": n["props"]})

            for labels, batch in by_labels.items():
                lbl_expr = ":".join(f"`{lbl}`" for lbl in labels)
                session.run(
                    f"""
                    UNWIND $rows AS row
                    MERGE (n:{lbl_expr} {{id: row.id}})
                    SET n.iri = row.iri, n += row.props
                    """,
                    rows=batch,
                )

            # Group edges by relationship type for batched UNWIND MERGE
            by_rel: dict[str, list[dict[str, Any]]] = {}
            for e in lpg["edges"]:
                by_rel.setdefault(e["type"], []).append(e)

            for rel_type, batch in by_rel.items():
                session.run(
                    f"""
                    UNWIND $rows AS row
                    MATCH (a:CMKGResource {{id: row.from}})
                    MATCH (b:CMKGResource {{id: row.to}})
                    MERGE (a)-[r:`{rel_type}` {{graphScope: row.props.graphScope}}]->(b)
                    SET r += row.props
                    """,
                    rows=batch,
                )

            node_cnt = session.run("MATCH (n:CMKGResource) RETURN count(n) AS c").single()["c"]
            edge_cnt = session.run("MATCH (:CMKGResource)-[r]->(:CMKGResource) RETURN count(r) AS c").single()["c"]
            return {"nodes_loaded": int(node_cnt), "edges_loaded": int(edge_cnt)}
    finally:
        driver.close()


if __name__ == "__main__":
    snapshot = export_lpg_snapshot()
    print(json.dumps(snapshot["metadata"], indent=2))