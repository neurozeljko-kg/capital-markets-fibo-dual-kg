from __future__ import annotations

import json
import os
import re
from decimal import Decimal
from pathlib import Path
from typing import Any

from rdflib import Dataset, Literal, URIRef

from ingestion.dual_store_sync.rdf_to_neo4j import SNAPSHOT_PATH, export_lpg_snapshot, load_into_neo4j

ROOT = Path(__file__).resolve().parent.parent.parent
NQ_PATH = ROOT / "data" / "graphs" / "cmkg_store.nq"
SPARQL_DIR = ROOT / "queries" / "sparql"
CYPHER_DIR = ROOT / "queries" / "cypher"
REPORT_PATH = ROOT / "reports" / "dual_store_parity_report.md"

FX_RATES = {"EUR": 1.00, "USD": 0.92, "GBP": 1.17, "CHF": 1.06}
SEARCH_TERMS = ["funding vehicle", "group parent", "revolving line", "orphan spv"]


def _local_id(val: str) -> str:
    if val.startswith("http://") or val.startswith("https://"):
        if "/docs/" in val:
            return val
        return val.split("#", 1)[1] if "#" in val else val.rsplit("/", 1)[1]
    return val


def normalize_cell(v: Any) -> Any:
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float, Decimal)):
        f = round(float(v), 2)
        return int(f) if f.is_integer() else f
    if isinstance(v, URIRef):
        return _local_id(str(v))
    if isinstance(v, Literal):
        py = v.toPython()
        if isinstance(py, bool):
            return py
        if isinstance(py, (int, float, Decimal)):
            f = round(float(py), 2)
            return int(f) if f.is_integer() else f
        return str(py)
    s = str(v)
    return _local_id(s)


def normalize_rows(rows: list[tuple[Any, ...]]) -> list[tuple[Any, ...]]:
    return [tuple(normalize_cell(c) for c in row) for row in rows]


def lint_cypher_query(cypher_text: str) -> list[str]:
    """Lightweight static contract checks for Cypher queries."""
    issues: list[str] = []
    if not cypher_text.strip():
        issues.append("Empty Cypher file")
        return issues
    if not re.search(r"\bRETURN\b", cypher_text, re.IGNORECASE):
        issues.append("Missing RETURN clause")
    if not re.search(r"\b(MATCH|CALL|UNWIND|WITH)\b", cypher_text, re.IGNORECASE):
        issues.append("Missing MATCH/CALL/UNWIND/WITH clause")
    if cypher_text.count("{") != cypher_text.count("}"):
        issues.append("Unbalanced curly braces")
    if cypher_text.count("(") != cypher_text.count(")"):
        issues.append("Unbalanced parentheses")
    return issues


class LPGSnapshotEvaluator:
    """
    Deterministic in-memory evaluator executing the 25 CMKG competency queries
    directly over data/graphs/neo4j_lpg_snapshot.json (never touching cmkg_store.nq).
    Used for offline dual-store projection parity when Neo4j Bolt is not running.
    """

    def __init__(self, lpg: dict[str, Any]) -> None:
        self.nodes: dict[str, dict[str, Any]] = {n["id"]: n for n in lpg["nodes"]}
        self.edges: list[dict[str, Any]] = lpg["edges"]
        self.out_edges: dict[str, list[dict[str, Any]]] = {}
        self.in_edges: dict[str, list[dict[str, Any]]] = {}
        for e in self.edges:
            self.out_edges.setdefault(e["from"], []).append(e)
            self.in_edges.setdefault(e["to"], []).append(e)

    def _has_label(self, nid: str, label: str) -> bool:
        n = self.nodes.get(nid)
        return bool(n and label in n["labels"])

    def _props(self, nid: str) -> dict[str, Any]:
        return self.nodes[nid]["props"]

    def _outs(self, nid: str, rel: str, scopes: set[str] | None = None) -> list[str]:
        return [
            e["to"]
            for e in self.out_edges.get(nid, [])
            if e["type"] == rel and (scopes is None or e["props"].get("graphScope") in scopes)
        ]

    def _ins(self, nid: str, rel: str, scopes: set[str] | None = None) -> list[str]:
        return [
            e["from"]
            for e in self.in_edges.get(nid, [])
            if e["type"] == rel and (scopes is None or e["props"].get("graphScope") in scopes)
        ]

    def run(self, stem: str) -> list[tuple[Any, ...]]:
        prefix = stem.split("_")[0] + "_" + stem.split("_")[1]
        fn = getattr(self, f"_{prefix}", None)
        if fn is None:
            raise KeyError(f"No LPG snapshot evaluator registered for {stem}")
        return fn()

    def _cq_01(self) -> list[tuple[Any, ...]]:
        out = []
        for nid, n in self.nodes.items():
            p = n["props"]
            if "EquityHolding" in n["labels"] and p.get("graphScope") == "gold" and "terminationDate" not in p:
                for holder in self._outs(nid, "HAS_HOLDER"):
                    for target in self._outs(nid, "HOLDS_SHARE_IN"):
                        if self._has_label(target, "LegalEntity"):
                            out.append((nid, holder, target, p["ownershipPercentage"], p["votingRightsPercentage"], p["shareClass"]))
        return sorted(out, key=lambda r: r[0])

    def _cq_02(self) -> list[tuple[Any, ...]]:
        out = []
        p_id, t_id = "Person_NP_01", "Entity_LE_04"
        for h1 in self._ins(p_id, "HAS_HOLDER", {"gold"}):
            if not self._has_label(h1, "EquityHolding"):
                continue
            for l1 in self._outs(h1, "HOLDS_SHARE_IN"):
                if not self._has_label(l1, "LegalEntity"):
                    continue
                for h2 in self._ins(l1, "HAS_HOLDER", {"gold"}):
                    if not self._has_label(h2, "EquityHolding"):
                        continue
                    for l2 in self._outs(h2, "HOLDS_SHARE_IN"):
                        if not self._has_label(l2, "LegalEntity") or l2 == l1:
                            continue
                        for h3 in self._ins(l2, "HAS_HOLDER", {"gold"}):
                            if not self._has_label(h3, "EquityHolding"):
                                continue
                            for l3 in self._outs(h3, "HOLDS_SHARE_IN"):
                                if not self._has_label(l3, "LegalEntity") or l3 == l2 or l3 == t_id:
                                    continue
                                for h4 in self._ins(l3, "HAS_HOLDER", {"gold"}):
                                    if self._has_label(h4, "EquityHolding") and t_id in self._outs(h4, "HOLDS_SHARE_IN"):
                                        eff = (
                                            float(self._props(h1)["ownershipPercentage"])
                                            * float(self._props(h2)["ownershipPercentage"])
                                            * float(self._props(h3)["ownershipPercentage"])
                                            * float(self._props(h4)["ownershipPercentage"])
                                            / 1_000_000.0
                                        )
                                        out.append((
                                            p_id,
                                            self._props(p_id)["formalName"],
                                            l1, l2, l3, t_id,
                                            self._props(t_id)["legalName"],
                                            round(eff, 2),
                                        ))
        return out

    def _cq_03(self) -> list[tuple[Any, ...]]:
        out = []
        for nid, n in self.nodes.items():
            if "UltimateBeneficialOwnerRole" in n["labels"] and n["props"].get("graphScope") == "gold":
                for p in self._outs(nid, "IS_PLAYED_BY"):
                    if self._has_label(p, "NaturalPerson") and self._props(p).get("graphScope") == "gold":
                        for t in self._outs(nid, "IN_CONTEXT_OF"):
                            if self._has_label(t, "LegalEntity"):
                                out.append((p, t))
        return sorted(out, key=lambda r: (r[0], r[1]))

    def _cq_04(self) -> list[tuple[Any, ...]]:
        adj: dict[str, list[tuple[str, float]]] = {}
        for nid, n in self.nodes.items():
            p = n["props"]
            if "EquityHolding" in n["labels"] and p.get("graphScope") == "gold" and "terminationDate" not in p:
                pct = float(p["ownershipPercentage"])
                for holder in self._outs(nid, "HAS_HOLDER"):
                    for target in self._outs(nid, "HOLDS_SHARE_IN"):
                        if self._has_label(target, "LegalEntity") and self._props(target).get("graphScope") == "gold":
                            adj.setdefault(holder, []).append((target, pct))

        totals: dict[tuple[str, str], float] = {}
        for p_id, n in self.nodes.items():
            if not ("NaturalPerson" in n["labels"] and n["props"].get("graphScope") == "gold"):
                continue
            stack: list[tuple[str, float, set[str], int]] = [(p_id, 1.0, {p_id}, 0)]
            while stack:
                curr, mult, seen, depth = stack.pop()
                if depth >= 4:
                    continue
                for nxt, pct in adj.get(curr, []):
                    if nxt in seen:
                        continue
                    new_mult = pct if depth == 0 else mult * pct / 100.0
                    totals[(p_id, nxt)] = totals.get((p_id, nxt), 0.0) + new_mult
                    stack.append((nxt, new_mult, seen | {nxt}, depth + 1))

        out = [
            (p_id, t_id, round(val, 2))
            for (p_id, t_id), val in totals.items()
            if round(val, 2) > 25.0
        ]
        return sorted(out, key=lambda r: (r[0], r[1]))

    def _cq_05(self) -> list[tuple[Any, ...]]:
        out = []
        for nid, n in self.nodes.items():
            p = n["props"]
            if "EquityHolding" in n["labels"] and p.get("graphScope") == "gold":
                if float(p["votingRightsPercentage"]) != float(p["ownershipPercentage"]):
                    for holder in self._outs(nid, "HAS_HOLDER"):
                        for target in self._outs(nid, "HOLDS_SHARE_IN"):
                            out.append((nid, holder, target, p["ownershipPercentage"], p["votingRightsPercentage"], p["shareClass"]))
        return sorted(out, key=lambda r: r[0])

    def _cq_06(self) -> list[tuple[Any, ...]]:
        cyc = set()
        for start, n in self.nodes.items():
            if not ("LegalEntity" in n["labels"] and n["props"].get("graphScope") == "audit_cycles"):
                continue
            stack = list(self._outs(start, "HOLDS_EQUITY_IN", {"audit_cycles"}))
            seen: set[str] = set()
            while stack:
                curr = stack.pop()
                if curr == start:
                    cyc.add(start)
                    break
                if curr in seen:
                    continue
                seen.add(curr)
                stack.extend(self._outs(curr, "HOLDS_EQUITY_IN", {"audit_cycles"}))
        return [(e,) for e in sorted(cyc)]

    def _group_exposure(self, scopes: set[str]) -> list[tuple[Any, ...]]:
        agg: dict[str, tuple[set[str], float]] = {}
        for fid, n in self.nodes.items():
            p = n["props"]
            if "CreditFacility" in n["labels"] and p.get("graphScope") in scopes:
                if str(p.get("facilityStatus", "")).lower() != "active":
                    continue
                rate = FX_RATES[p["currencyCode"]]
                for b in self._outs(fid, "HAS_BORROWER"):
                    for g in self._outs(b, "BELONGS_TO_GROUP"):
                        facs, total = agg.get(g, (set(), 0.0))
                        facs.add(fid)
                        agg[g] = (facs, total + float(p["principalAmount"]) * rate)
        out = [(g, len(facs), round(total, 2)) for g, (facs, total) in agg.items()]
        return sorted(out, key=lambda r: (-r[2], r[0]))

    def _cq_07(self) -> list[tuple[Any, ...]]:
        return self._group_exposure({"gold"})

    def _cq_08(self) -> list[tuple[Any, ...]]:
        return self._group_exposure({"gold", "audit_cycles"})

    def _cq_09(self) -> list[tuple[Any, ...]]:
        out = []
        for fid, n in self.nodes.items():
            p = n["props"]
            if "CreditFacility" in n["labels"] and p.get("graphScope") == "gold":
                prin = float(p["principalAmount"])
                cols = [c for c in self._outs(fid, "IS_COLLATERALIZED_BY", {"gold"}) if self._has_label(c, "Collateral")]
                cval = float(self._props(cols[0])["collateralValue"]) if cols else 0.0
                out.append((fid, prin, cval, round((cval / prin) * 100.0, 2)))
        return sorted(out, key=lambda r: r[0])

    def _cq_10(self) -> list[tuple[Any, ...]]:
        agg: dict[str, tuple[set[str], float]] = {}
        for fid, n in self.nodes.items():
            p = n["props"]
            if "CreditFacility" in n["labels"] and p.get("graphScope") == "gold" and str(p.get("facilityStatus", "")).lower() == "active":
                rate = FX_RATES[p["currencyCode"]]
                for b in self._outs(fid, "HAS_BORROWER"):
                    for j in self._outs(b, "HAS_JURISDICTION"):
                        notat = self._props(j)["notation"]
                        facs, total = agg.get(notat, (set(), 0.0))
                        facs.add(fid)
                        agg[notat] = (facs, total + float(p["principalAmount"]) * rate)
        return sorted([(k, len(v[0]), round(v[1], 2)) for k, v in agg.items()], key=lambda r: (-r[2], r[0]))

    def _cq_11(self) -> list[tuple[Any, ...]]:
        agg: dict[str, tuple[set[str], float]] = {}
        for fid, n in self.nodes.items():
            p = n["props"]
            if "CreditFacility" in n["labels"] and p.get("graphScope") == "gold" and str(p.get("facilityStatus", "")).lower() == "active":
                cc = p["currencyCode"]
                facs, total = agg.get(cc, (set(), 0.0))
                facs.add(fid)
                agg[cc] = (facs, total + float(p["principalAmount"]))
        return sorted([(k, len(v[0]), round(v[1], 2)) for k, v in agg.items()], key=lambda r: r[0])

    def _cq_12(self) -> list[tuple[Any, ...]]:
        agg: dict[str, tuple[set[str], float]] = {}
        for fid, n in self.nodes.items():
            p = n["props"]
            if "CreditFacility" in n["labels"] and p.get("graphScope") == "gold" and str(p.get("facilityStatus", "")).lower() == "active":
                rate = FX_RATES[p["currencyCode"]]
                for b in self._outs(fid, "HAS_BORROWER"):
                    for et in self._outs(b, "HAS_ENTITY_TYPE"):
                        notat = self._props(et)["notation"]
                        facs, total = agg.get(notat, (set(), 0.0))
                        facs.add(fid)
                        agg[notat] = (facs, total + float(p["principalAmount"]) * rate)
        return sorted([(k, len(v[0]), round(v[1], 2)) for k, v in agg.items()], key=lambda r: (-r[2], r[0]))

    def _cq_13(self) -> list[tuple[Any, ...]]:
        return sorted([(nid,) for nid, n in self.nodes.items() if n["props"].get("graphScope") == "gold" and n["props"].get("isSanctioned") is True])

    def _cq_14(self) -> list[tuple[Any, ...]]:
        return sorted([(nid,) for nid, n in self.nodes.items() if n["props"].get("graphScope") == "gold" and "SanctionContagionRisk" in n["labels"]])

    def _cq_15(self) -> list[tuple[Any, ...]]:
        agg: dict[str, tuple[set[str], float]] = {}
        for fid, n in self.nodes.items():
            p = n["props"]
            if "CreditFacility" in n["labels"] and p.get("graphScope") == "gold" and str(p.get("facilityStatus", "")).lower() == "active":
                rate = FX_RATES[p["currencyCode"]]
                for g in self._outs(fid, "HAS_GUARANTOR"):
                    facs, total = agg.get(g, (set(), 0.0))
                    facs.add(fid)
                    agg[g] = (facs, total + float(p["principalAmount"]) * rate)
        return sorted([(k, len(v[0]), round(v[1], 2)) for k, v in agg.items()], key=lambda r: (-r[2], r[0]))

    def _cq_16(self) -> list[tuple[Any, ...]]:
        rows: set[tuple[str, str, str, str]] = set()
        for fid, n in self.nodes.items():
            if not ("CreditFacility" in n["labels"] and n["props"].get("graphScope") == "gold"):
                continue
            for b in self._outs(fid, "HAS_BORROWER"):
                for g in self._outs(fid, "HAS_GUARANTOR"):
                    gp = self._props(g)
                    if gp.get("graphScope") == "gold" and gp.get("isSanctioned") is True:
                        rows.add((fid, b, g, "direct_guarantor"))
                    for owner in self._ins(g, "HOLDS_EQUITY_IN", {"gold"}):
                        if self._props(owner).get("isSanctioned") is True:
                            rows.add((fid, b, owner, "guarantor_owner"))
        return sorted(rows, key=lambda r: (r[0], r[2], r[3]))

    def _cq_17(self) -> list[tuple[Any, ...]]:
        out = []
        for nid, n in self.nodes.items():
            if "HighRiskCounterparty" in n["labels"] and n["props"].get("graphScope") == "gold":
                has_sanc = "SanctionContagionRisk" in n["labels"]
                has_breach = any(self._has_label(f, "BreachedFacility") for f in self._outs(nid, "HAS_FACILITY", {"gold"}))
                out.append((nid, has_sanc, has_breach))
        return sorted(out, key=lambda r: r[0])

    def _reaches_eu(self, j_id: str) -> bool:
        stack = list(self._outs(j_id, "SKOS_BROADER", {"ontology"}))
        seen: set[str] = set()
        while stack:
            curr = stack.pop()
            if curr == "Jur_EU":
                return True
            if curr in seen:
                continue
            seen.add(curr)
            stack.extend(self._outs(curr, "SKOS_BROADER", {"ontology"}))
        return False

    def _cq_18(self) -> list[tuple[Any, ...]]:
        rows: set[tuple[str, str]] = set()
        for fid, n in self.nodes.items():
            if "CreditFacility" in n["labels"] and n["props"].get("graphScope") == "gold":
                for b in self._outs(fid, "HAS_BORROWER"):
                    for j in self._outs(b, "HAS_JURISDICTION"):
                        if self._reaches_eu(j):
                            rows.add((b, self._props(j)["notation"]))
        return sorted(rows, key=lambda r: (r[1], r[0]))

    def _cq_19(self) -> list[tuple[Any, ...]]:
        out = []
        for nid, n in self.nodes.items():
            p = n["props"]
            if "FinancialCovenant" in n["labels"] and p.get("graphScope") in {"gold", "audit_cycles"}:
                for f in self._outs(nid, "APPLIES_TO_FACILITY"):
                    out.append((nid, f, p["metricName"], p["thresholdOperator"], p["thresholdValue"], p["observedValue"], p["isBreached"]))
        return sorted(out, key=lambda r: r[0])

    def _cq_20(self) -> list[tuple[Any, ...]]:
        out = []
        for fid, n in self.nodes.items():
            p = n["props"]
            if "BreachedFacility" in n["labels"] and p.get("graphScope") == "gold":
                rate = FX_RATES[p["currencyCode"]]
                for b in self._outs(fid, "HAS_BORROWER"):
                    out.append((fid, b, round(float(p["principalAmount"]) * rate, 2)))
        return sorted(out, key=lambda r: (-r[2], r[0]))

    def _cq_21(self) -> list[tuple[Any, ...]]:
        out = []
        for nid, n in self.nodes.items():
            p = n["props"]
            if "BreachedCovenant" in n["labels"] and p.get("graphScope") == "gold":
                for f in self._outs(nid, "APPLIES_TO_FACILITY"):
                    out.append((nid, f, p["wasDerivedFrom"], p["sourceCharStart"], p["sourceCharEnd"], p["extractionConfidence"], p["sourceExcerpt"]))
        return sorted(out, key=lambda r: r[0])

    def _cq_22(self) -> list[tuple[Any, ...]]:
        rows: set[tuple[str, str]] = set()
        for nid, n in self.nodes.items():
            if n["props"].get("graphScope") == "quarantine":
                if "LegalEntity" in n["labels"]:
                    rows.add((nid, "LegalEntity"))
                if "CreditFacility" in n["labels"]:
                    rows.add((nid, "CreditFacility"))
        return sorted(rows, key=lambda r: (r[1], r[0]))

    def _cq_23(self) -> list[tuple[Any, ...]]:
        return [
            (e["from"], e["to"])
            for e in self.edges
            if e["type"] == "SAME_AS" and e["props"].get("graphScope") in {"gold", "audit_cycles"}
        ]

    def _cq_24(self) -> list[tuple[Any, ...]]:
        out = []
        for e in self.edges:
            if e["type"] == "HAS_MDM_CONFLICT" and e["props"].get("graphScope") in {"gold", "audit_cycles"}:
                c = self._props(e["to"])
                out.append((e["to"], e["from"], c["conflictAttribute"], c["winningValue"], c["overriddenValue"], c["sourceSystem"]))
        return sorted(out, key=lambda r: r[0])

    def _cq_25(self) -> list[tuple[Any, ...]]:
        out = []
        for term in SEARCH_TERMS:
            tl = term.lower()
            for nid, n in self.nodes.items():
                p = n["props"]
                if "SKOSConcept" in n["labels"] and p.get("graphScope") == "ontology" and "prefLabel_en" in p:
                    labels = [p["prefLabel_en"]]
                    if "prefLabel_de" in p:
                        labels.append(p["prefLabel_de"])
                    labels.extend(p.get("altLabels", []))
                    labels.extend(p.get("hiddenLabels", []))
                    if any(str(lbl).lower() == tl for lbl in labels):
                        out.append((term, nid, p["notation"], p["prefLabel_en"]))
        return sorted(out, key=lambda r: (r[0], r[2]))


def _try_connect_neo4j(uri: str, user: str, password: str):
    try:
        from neo4j import GraphDatabase

        driver = GraphDatabase.driver(uri, auth=(user, password), connection_timeout=15.0)
        driver.verify_connectivity()
        return driver
    except Exception:
        return None


def run_dual_store_parity(
    write_report: bool = True,
    require_live_neo4j: bool | None = None,
) -> dict[str, Any]:
    if require_live_neo4j is None:
        require_live_neo4j = os.getenv("CMKG_REQUIRE_NEO4J", "0") == "1"

    neo4j_uri = os.getenv("CMKG_NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("CMKG_NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("CMKG_NEO4J_PASSWORD", "cmkg_local_dev")

    if not SNAPSHOT_PATH.exists():
        lpg = export_lpg_snapshot()
    else:
        lpg = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))

    # Load RDF N-Quads store (default_union=False)
    ds = Dataset(default_union=False)
    ds.parse(str(NQ_PATH), format="nquads")

    rq_files = sorted(SPARQL_DIR.glob("cq_*.rq"))
    cy_files = sorted(CYPHER_DIR.glob("cq_*.cypher"))
    assert len(rq_files) == 25, f"Expected 25 SPARQL queries, found {len(rq_files)}"
    assert len(cy_files) == 25, f"Expected 25 Cypher queries, found {len(cy_files)}"

    # Lint all 25 Cypher files
    lint_errors: dict[str, list[str]] = {}
    for cf in cy_files:
        issues = lint_cypher_query(cf.read_text(encoding="utf-8"))
        if issues:
            lint_errors[cf.name] = issues

    # Attempt live Neo4j Bolt connection
    driver = _try_connect_neo4j(neo4j_uri, neo4j_user, neo4j_password)
    if require_live_neo4j and driver is None:
        raise RuntimeError(f"CMKG_REQUIRE_NEO4J=1 but could not connect to Neo4j at {neo4j_uri}")

    if driver is not None:
        mode = "live_neo4j"
        load_into_neo4j(uri=neo4j_uri, user=neo4j_user, password=neo4j_password, lpg=lpg)
        mirror = None
    else:
        mode = "lpg_snapshot_mirror"
        mirror = LPGSnapshotEvaluator(lpg)

    results: list[dict[str, Any]] = []
    try:
        for rq_file, cy_file in zip(rq_files, cy_files):
            assert rq_file.stem == cy_file.stem, f"Query pair mismatch: {rq_file.name} vs {cy_file.name}"
            sp_rows = normalize_rows([tuple(r) for r in ds.query(rq_file.read_text(encoding="utf-8"))])

            if driver is not None:
                with driver.session() as session:
                    recs = session.run(cy_file.read_text(encoding="utf-8"))
                    cy_rows = normalize_rows([tuple(rec.values()) for rec in recs])
            else:
                assert mirror is not None
                cy_rows = normalize_rows(mirror.run(cy_file.stem))

            exact_match = (sp_rows == cy_rows)
            results.append(
                {
                    "query": rq_file.stem,
                    "sparql_rows": len(sp_rows),
                    "cypher_rows": len(cy_rows),
                    "parity_match": exact_match,
                    "sample_sparql": sp_rows[0] if sp_rows and not exact_match else None,
                    "sample_cypher": cy_rows[0] if cy_rows and not exact_match else None,
                }
            )
    finally:
        if driver is not None:
            driver.close()

    matched = sum(1 for r in results if r["parity_match"])
    summary = {
        "mode": mode,
        "neo4j_uri": neo4j_uri if driver is not None else None,
        "total_queries": len(results),
        "matched_queries": matched,
        "lint_errors": lint_errors,
        "all_passed": (matched == 25 and not lint_errors),
        "results": results,
    }

    if write_report:
        _write_parity_markdown(summary)

    return summary


def _write_parity_markdown(summary: dict[str, Any]) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    mode_label = (
        "Live Neo4j 5 Bolt (`neo4j:5-community`)"
        if summary["mode"] == "live_neo4j"
        else "Offline LPG Snapshot Mirror (`data/graphs/neo4j_lpg_snapshot.json`) + Cypher Static Lint *(run with Docker Neo4j or `CMKG_REQUIRE_NEO4J=1` for live Bolt execution)*"
    )
    lines = [
        "# Dual-Store Parity Report (SPARQL 1.1 vs. Neo4j Cypher)",
        "",
        f"- **Execution Mode:** {mode_label}",
        f"- **Queries Matched:** **{summary['matched_queries']} / {summary['total_queries']}**",
        f"- **Cypher Lint Errors:** {len(summary['lint_errors'])}",
        "",
        "| Query | SPARQL Rows | Cypher / LPG Rows | Exact Ordered Parity |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for r in summary["results"]:
        status = "PASS" if r["parity_match"] else "FAIL"
        lines.append(f"| `{r['query']}` | {r['sparql_rows']} | {r['cypher_rows']} | **{status}** |")
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")