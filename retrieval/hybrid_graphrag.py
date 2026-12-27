from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from rdflib import Dataset, Namespace, RDF, RDFS, URIRef

from ingestion.entity_resolution.resolver import normalize_name
from retrieval.vector_baseline import VectorBaselineRetriever

ROOT = Path(__file__).resolve().parent.parent
NQ_PATH = ROOT / "data" / "graphs" / "cmkg_store.nq"
COV_QUAR_PATH = ROOT / "data" / "graphs" / "covenant_quarantine.json"

CMKG = Namespace("https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#")
PROV = Namespace("http://www.w3.org/ns/prov#")
OWL = Namespace("http://www.w3.org/2002/07/owl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
FIBO_BE_LE_LP = Namespace("https://spec.edmcouncil.org/fibo/ontology/BE/LegalEntities/LegalPersons/")
FIBO_FND_AAP_PPL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/AgentsAndPeople/People/")
FIBO_FND_REL_REL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/Relations/Relations/")
FIBO_FBC_DAE_DBT = Namespace("https://spec.edmcouncil.org/fibo/ontology/FBC/DebtAndEquities/Debt/")

G_ONT = URIRef("urn:cmkg:graph:ontology:v1.0")
G_GOLD = URIRef("urn:cmkg:graph:gold:v1.0")
G_CYC = URIRef("urn:cmkg:graph:audit:cycles:v1.0")
G_QUAR = URIRef("urn:cmkg:graph:quarantine:v1.0")

FX_RATES = {"EUR": 1.00, "USD": 0.92, "GBP": 1.17, "CHF": 1.06}


def _short(uri: Any) -> str:
    s = str(uri)
    return s.split("#", 1)[1] if "#" in s else s.rsplit("/", 1)[1]


class HybridGraphRAGEngine:
    """
    Ontology-Guided Hybrid GraphRAG engine:
      1. Retrieves top-k vector seed chunks from raw documents (dense-style lexical recall).
      2. Links entities, persons, facilities, groups, and SKOS concepts mentioned in the question.
      3. Traverses the partitioned RDF named graphs (ontology / gold / audit:cycles / quarantine)
         for multi-hop UBO chains, SWRL risk labels, exposures, covenants, MDM conflicts, and citations.
    """

    def __init__(self, nq_path: Path = NQ_PATH) -> None:
        self.nq_path = nq_path
        self.vector_retriever = VectorBaselineRetriever()
        self.ds = Dataset(default_union=False)
        self.ds.parse(str(nq_path), format="nquads")

        self.g_ont = self.ds.graph(G_ONT)
        self.g_gold = self.ds.graph(G_GOLD)
        self.g_cyc = self.ds.graph(G_CYC)
        self.g_quar = self.ds.graph(G_QUAR)

        self.name_to_id: dict[str, str] = {}
        self.skos_label_to_concept: dict[str, tuple[str, str, str]] = {}
        self._build_lexicons()

    def _build_lexicons(self) -> None:
        for g in (self.g_gold, self.g_cyc, self.g_quar):
            for s, _, o in g.triples((None, FIBO_FND_REL_REL.hasLegalName, None)):
                eid = _short(s).replace("Entity_", "")
                self.name_to_id[normalize_name(str(o))] = eid
            for s, _, o in g.triples((None, FIBO_FND_REL_REL.hasFormalName, None)):
                pid = _short(s).replace("Person_", "")
                self.name_to_id[normalize_name(str(o))] = pid
            for s, _, o in g.triples((None, RDFS.label, None)):
                short = _short(s)
                if short.startswith("Group_"):
                    self.name_to_id[normalize_name(str(o))] = short.replace("Group_", "")

        for c in self.g_ont.subjects(RDF.type, SKOS.Concept):
            notation = str(self.g_ont.value(c, SKOS.notation) or "")
            pref_en = ""
            for lbl in self.g_ont.objects(c, SKOS.prefLabel):
                if getattr(lbl, "language", None) == "en":
                    pref_en = str(lbl)
            for pred in (SKOS.prefLabel, SKOS.altLabel, SKOS.hiddenLabel):
                for lbl in self.g_ont.objects(c, pred):
                    self.skos_label_to_concept[str(lbl).lower()] = (_short(c), notation, pref_en)

    def _active_holdings_adj(self, target_directed: bool = False) -> dict[str, list[tuple[str, float, str]]]:
        """
        Build active EquityHolding adjacency from Gold:
          - target_directed=False: holder_id -> [(target_id, pct, share_class)]
          - target_directed=True:  target_id -> [(holder_id, pct, share_class)]
        """
        adj: dict[str, list[tuple[str, float, str]]] = {}
        for h in self.g_gold.subjects(RDF.type, CMKG.EquityHolding):
            if self.g_gold.value(h, CMKG.terminationDate) is not None:
                continue
            holder = self.g_gold.value(h, CMKG.hasHolder)
            target = self.g_gold.value(h, CMKG.holdsShareInEntity)
            pct = float(self.g_gold.value(h, CMKG.ownershipPercentage) or 0.0)
            scls = str(self.g_gold.value(h, CMKG.shareClass) or "")
            if not holder or not target:
                continue
            hs = _short(holder)
            ts = _short(target)
            if target_directed:
                adj.setdefault(ts, []).append((hs, pct, scls))
            else:
                adj.setdefault(hs, []).append((ts, pct, scls))
        return adj

    def trace_ubo_for_entity(self, entity_id: str, max_depth: int = 5) -> dict[str, Any]:
        """Trace full backward ownership chains and effective stakes to NaturalPersons."""
        norm_id = entity_id if entity_id.startswith("Entity_") else f"Entity_{entity_id}"
        if (CMKG[norm_id], RDF.type, FIBO_BE_LE_LP.LegalEntity) not in self.g_gold and (
            CMKG[norm_id], RDF.type, FIBO_BE_LE_LP.LegalEntity
        ) not in self.g_cyc:
            raise KeyError(f"Unknown legal entity: {entity_id}")

        legal_name = str(
            self.g_gold.value(CMKG[norm_id], FIBO_FND_REL_REL.hasLegalName)
            or self.g_cyc.value(CMKG[norm_id], FIBO_FND_REL_REL.hasLegalName)
            or norm_id
        )
        scope = "gold" if (CMKG[norm_id], RDF.type, FIBO_BE_LE_LP.LegalEntity) in self.g_gold else "audit_cycles"
        rev_adj = self._active_holdings_adj(target_directed=True)

        chains: list[dict[str, Any]] = []
        person_totals: dict[str, float] = {}
        stack: list[tuple[str, float, list[dict[str, Any]], set[str]]] = [(norm_id, 1.0, [], {norm_id})]
        while stack:
            curr, mult, hops, seen = stack.pop()
            if len(hops) >= max_depth:
                continue
            for holder, pct, scls in rev_adj.get(curr, []):
                if holder in seen:
                    continue
                new_mult = mult * (pct / 100.0)
                hop = {"from": holder, "to": curr, "pct": pct, "share_class": scls}
                new_hops = [hop] + hops
                if holder.startswith("Person_"):
                    pname = str(self.g_gold.value(CMKG[holder], FIBO_FND_REL_REL.hasFormalName) or holder)
                    eff_pct = round(new_mult * 100.0, 2)
                    person_totals[holder] = person_totals.get(holder, 0.0) + (new_mult * 100.0)
                    chains.append(
                        {
                            "person_id": holder.replace("Person_", ""),
                            "person_name": pname,
                            "depth": len(new_hops),
                            "effective_stake_pct": eff_pct,
                            "path": new_hops,
                        }
                    )
                else:
                    stack.append((holder, new_mult, new_hops, seen | {holder}))

        chains.sort(key=lambda c: (-c["effective_stake_pct"], -c["depth"], c["person_id"]))
        ubos = [
            {
                "person_id": pid.replace("Person_", ""),
                "person_name": str(self.g_gold.value(CMKG[pid], FIBO_FND_REL_REL.hasFormalName) or pid),
                "total_effective_stake_pct": round(tot, 2),
                "is_ubo_over_25_pct": round(tot, 2) > 25.0,
            }
            for pid, tot in sorted(person_totals.items(), key=lambda x: -x[1])
        ]
        return {
            "entity_id": norm_id.replace("Entity_", ""),
            "legal_name": legal_name,
            "graph_scope": scope,
            "ubos": ubos,
            "chains": chains,
        }

    def get_group_exposure(self, include_audit: bool = False) -> list[dict[str, Any]]:
        graphs = [self.g_gold, self.g_cyc] if include_audit else [self.g_gold]
        agg: dict[str, dict[str, Any]] = {}
        for g in graphs:
            for f in g.subjects(RDF.type, CMKG.CreditFacility):
                status = str(g.value(f, CMKG.facilityStatus) or "")
                if status.lower() != "active":
                    continue
                curr = str(g.value(f, CMKG.currencyCode) or "EUR")
                amt = float(g.value(f, CMKG.principalAmount) or 0.0)
                rate = FX_RATES.get(curr, 1.0)
                borrower = g.value(f, FIBO_FBC_DAE_DBT.hasBorrower)
                if not borrower:
                    continue
                grp = g.value(borrower, CMKG.belongsToGroup) or self.g_gold.value(borrower, CMKG.belongsToGroup)
                if not grp:
                    continue
                gid = _short(grp).replace("Group_", "")
                gname = str(self.g_gold.value(grp, RDFS.label) or gid)
                col_val = 0.0
                for col in g.objects(f, FIBO_FBC_DAE_DBT.isCollateralizedBy):
                    col_val += float(g.value(col, CMKG.collateralValue) or 0.0)
                entry = agg.setdefault(
                    gid,
                    {
                        "group_id": gid,
                        "group_name": gname,
                        "active_facilities": 0,
                        "total_exposure_eur": 0.0,
                        "total_collateral_eur": 0.0,
                        "facilities": [],
                    },
                )
                entry["active_facilities"] += 1
                entry["total_exposure_eur"] += amt * rate
                entry["total_collateral_eur"] += col_val * rate
                entry["facilities"].append(_short(f).replace("Facility_", ""))

        out = []
        for entry in agg.values():
            exp = round(entry["total_exposure_eur"], 2)
            col = round(entry["total_collateral_eur"], 2)
            cov_pct = round((col / exp) * 100.0, 2) if exp > 0 else 0.0
            out.append(
                {
                    "group_id": entry["group_id"],
                    "group_name": entry["group_name"],
                    "active_facilities": entry["active_facilities"],
                    "total_exposure_eur": exp,
                    "total_collateral_eur": col,
                    "collateral_coverage_pct": cov_pct,
                    "facilities": sorted(entry["facilities"]),
                }
            )
        return sorted(out, key=lambda r: (-r["total_exposure_eur"], r["group_id"]))

    def _extract_seeds(self, question: str) -> dict[str, list[str]]:
        entities = sorted(set(re.findall(r"\bLE_\d{2}\b", question.upper())))
        persons = sorted(set(re.findall(r"\bNP_\d{2}\b", question.upper())))
        facilities = sorted(set(re.findall(r"\bFAC_\d{2}\b", question.upper())))
        groups = sorted(set(re.findall(r"\bGRP_\d{2}\b", question.upper())))
        covenants = sorted(set(re.findall(r"\bCOV_(?:Q\d|\d{2})\b", question.upper())))

        norm_q = f" {normalize_name(question)} "
        for norm_name, code in self.name_to_id.items():
            if len(norm_name) >= 5 and f" {norm_name} " in norm_q:
                if code.startswith("LE_") and code not in entities:
                    entities.append(code)
                elif code.startswith("NP_") and code not in persons:
                    persons.append(code)
                elif code.startswith("GRP_") and code not in groups:
                    groups.append(code)

        return {
            "entities": sorted(set(entities)),
            "persons": sorted(set(persons)),
            "facilities": sorted(set(facilities)),
            "groups": sorted(set(groups)),
            "covenants": sorted(set(covenants)),
        }

    def query(self, question: str, top_k: int = 3) -> dict[str, Any]:
        ql = question.lower()
        vec_res = self.vector_retriever.retrieve(question, top_k=top_k)
        seeds = self._extract_seeds(question)

        facts: list[str] = []
        citations: set[str] = set(vec_res["citations"])

        # 1. UBO, ownership chains, effective stakes, dual-class voting
        if any(k in ql for k in ("ubo", "beneficial owner", "effective stake", "ownership", "4-layer", "layer", "dual-class", "voting")):
            citations.add(str(G_GOLD))
            for eid in seeds["entities"]:
                try:
                    trace = self.trace_ubo_for_entity(eid)
                    for c in trace["chains"]:
                        hops_txt = " -> ".join(f"{h['from'].replace('Person_', '').replace('Entity_', '')} ({h['pct']}%)" for h in c["path"])
                        facts.append(
                            f"UBO chain to {eid} ({trace['legal_name']}): {hops_txt} -> {eid} | "
                            f"effective stake = {c['effective_stake_pct']:.2f}% (depth={c['depth']}, {c['person_name']})"
                        )
                except KeyError:
                    pass

            if seeds["persons"] and not seeds["entities"]:
                fwd = self._active_holdings_adj(target_directed=False)
                for pid in seeds["persons"]:
                    p_uri = f"Person_{pid}"
                    stack: list[tuple[str, float, list[str], set[str]]] = [(p_uri, 1.0, [pid], {p_uri})]
                    while stack:
                        curr, mult, path_ids, seen = stack.pop()
                        if len(path_ids) > 5:
                            continue
                        for tgt, pct, scls in fwd.get(curr, []):
                            if tgt in seen:
                                continue
                            new_mult = mult * (pct / 100.0)
                            t_short = tgt.replace("Entity_", "")
                            facts.append(
                                f"Ownership path {' -> '.join(path_ids + [t_short])}: effective stake = {new_mult * 100.0:.2f}% ({scls})"
                            )
                            stack.append((tgt, new_mult, path_ids + [t_short], seen | {tgt}))

            if any(k in ql for k in ("dual-class", "dual class", "voting", "supervote")):
                for h in self.g_gold.subjects(RDF.type, CMKG.EquityHolding):
                    own = float(self.g_gold.value(h, CMKG.ownershipPercentage) or 0.0)
                    vot = float(self.g_gold.value(h, CMKG.votingRightsPercentage) or 0.0)
                    if own != vot:
                        holder = _short(self.g_gold.value(h, CMKG.hasHolder)).replace("Person_", "").replace("Entity_", "")
                        target = _short(self.g_gold.value(h, CMKG.holdsShareInEntity)).replace("Entity_", "")
                        scls = str(self.g_gold.value(h, CMKG.shareClass) or "")
                        facts.append(
                            f"Dual-class holding {_short(h)}: {holder} holds {own:.2f}% capital / {vot:.2f}% voting in {target} (shareClass={scls})"
                        )

        # 2. Sanctions, contagion, guarantor blast radius, high-risk counterparties
        if any(k in ql for k in ("sanction", "contagion", "high-risk", "high risk", "guarantor", "blast radius", "owns")):
            citations.add(str(G_GOLD))
            for s in sorted(self.g_gold.subjects(CMKG.isSanctioned, None), key=str):
                if bool(self.g_gold.value(s, CMKG.isSanctioned)):
                    sname = str(
                        self.g_gold.value(s, FIBO_FND_REL_REL.hasLegalName)
                        or self.g_gold.value(s, FIBO_FND_REL_REL.hasFormalName)
                        or _short(s)
                    )
                    facts.append(f"SanctionedParty: {_short(s).replace('Entity_', '').replace('Person_', '')} ({sname})")
            for e in sorted(self.g_gold.subjects(RDF.type, CMKG.SanctionContagionRisk), key=str):
                facts.append(f"SanctionContagionRisk: {_short(e).replace('Entity_', '')}")
            for e in sorted(self.g_gold.subjects(RDF.type, CMKG.HighRiskCounterparty), key=str):
                facts.append(f"HighRiskCounterparty: {_short(e).replace('Entity_', '')}")

            for f in sorted(self.g_gold.subjects(RDF.type, CMKG.CreditFacility), key=str):
                fid = _short(f).replace("Facility_", "")
                g_party = self.g_gold.value(f, FIBO_FBC_DAE_DBT.hasGuarantor)
                if not g_party:
                    continue
                gid = _short(g_party).replace("Entity_", "").replace("Person_", "")
                b_id = _short(self.g_gold.value(f, FIBO_FBC_DAE_DBT.hasBorrower)).replace("Entity_", "")
                if bool(self.g_gold.value(g_party, CMKG.isSanctioned)):
                    facts.append(f"Sanctioned guarantor vector: {fid} (borrower={b_id}, guarantor={gid})")
                    for h in self.g_gold.subjects(CMKG.holdsShareInEntity, g_party):
                        owner = self.g_gold.value(h, CMKG.hasHolder)
                        pct = float(self.g_gold.value(h, CMKG.ownershipPercentage) or 0.0)
                        oname = str(
                            self.g_gold.value(owner, FIBO_FND_REL_REL.hasFormalName)
                            or self.g_gold.value(owner, FIBO_FND_REL_REL.hasLegalName)
                            or _short(owner)
                        )
                        oid = _short(owner).replace("Person_", "").replace("Entity_", "")
                        facts.append(f"Guarantor owner: {oid} ({oname}) holds {pct:.2f}% of {gid}")

            if any(k in ql for k in ("blast radius", "guarantor")):
                g_agg: dict[str, tuple[list[str], float]] = {}
                for f in self.g_gold.subjects(RDF.type, CMKG.CreditFacility):
                    g_party = self.g_gold.value(f, FIBO_FBC_DAE_DBT.hasGuarantor)
                    if not g_party:
                        continue
                    gid = _short(g_party).replace("Entity_", "")
                    fid = _short(f).replace("Facility_", "")
                    curr = str(self.g_gold.value(f, CMKG.currencyCode) or "EUR")
                    amt = float(self.g_gold.value(f, CMKG.principalAmount) or 0.0) * FX_RATES.get(curr, 1.0)
                    facs, tot = g_agg.get(gid, ([], 0.0))
                    facs.append(fid)
                    g_agg[gid] = (facs, tot + amt)
                for gid, (facs, tot) in sorted(g_agg.items(), key=lambda x: -x[1][1]):
                    if not seeds["entities"] or gid in seeds["entities"]:
                        facts.append(
                            f"Guarantor blast radius for {gid}: EUR {tot:,.2f} across {', '.join(sorted(facs))}"
                        )

        # 3. Corporate group exposure (with or without audit:cycles)
        if any(k in ql for k in ("exposure", "group", "eur", "total", "collateral", "audit")):
            incl_audit = any(k in ql for k in ("audit", "cycle", "grp_05", "cygnus", "fac_14"))
            citations.add(str(G_GOLD))
            if incl_audit:
                citations.add(str(G_CYC))
            exposures = self.get_group_exposure(include_audit=incl_audit)
            for row in exposures:
                if not seeds["groups"] or row["group_id"] in seeds["groups"]:
                    facts.append(
                        f"Group {row['group_id']} ({row['group_name']}): "
                        f"total_exposure_eur={row['total_exposure_eur']:,.2f} ({int(row['total_exposure_eur'])}), "
                        f"collateral_coverage={row['collateral_coverage_pct']}%, "
                        f"facilities={', '.join(row['facilities'])}"
                    )

        # 4. Covenants, breaches & provenance lineage
        if any(k in ql for k in ("covenant", "breach", "ratio", "ebitda", "dscr", "provenance", "document", "observed")):
            citations.add(str(G_GOLD))
            for g in (self.g_gold, self.g_cyc):
                for c in sorted(g.subjects(RDF.type, CMKG.FinancialCovenant), key=str):
                    cid = _short(c).replace("Covenant_", "")
                    fac = _short(g.value(c, CMKG.appliesToFacility)).replace("Facility_", "")
                    metric = str(g.value(c, CMKG.metricName) or "")
                    op = str(g.value(c, CMKG.thresholdOperator) or "")
                    thr = float(g.value(c, CMKG.thresholdValue) or 0.0)
                    obs = float(g.value(c, CMKG.observedValue) or 0.0)
                    br = bool(g.value(c, CMKG.isBreached))
                    doc = str(g.value(c, PROV.wasDerivedFrom) or "")
                    c_start = str(g.value(c, CMKG.sourceCharStart) or "")
                    c_end = str(g.value(c, CMKG.sourceCharEnd) or "")
                    if doc:
                        citations.add(doc)
                    f_uri = g.value(c, CMKG.appliesToFacility)
                    f_amt = float(g.value(f_uri, CMKG.principalAmount) or 0.0) if f_uri else 0.0
                    f_curr = str(g.value(f_uri, CMKG.currencyCode) or "EUR") if f_uri else "EUR"
                    f_eur = round(f_amt * FX_RATES.get(f_curr, 1.0), 2)
                    if not seeds["facilities"] or fac in seeds["facilities"] or br:
                        tag = "BREACHED" if br else "COMPLIANT"
                        facts.append(
                            f"Covenant {cid} ({tag}) on {fac} (EUR {f_eur:,.2f}): "
                            f"{metric} {op} {thr:.2f}, observed={obs:.2f}, source={doc} [chars {c_start}-{c_end}]"
                        )

        # 5. Circular ownership cycles (audit:cycles)
        if any(k in ql for k in ("cycle", "circular", "loop")):
            citations.add(str(G_CYC))
            cyc_entities = sorted(
                _short(e).replace("Entity_", "") for e in self.g_cyc.subjects(RDF.type, FIBO_BE_LE_LP.LegalEntity)
            )
            facts.append(f"Circular ownership cycle in urn:cmkg:graph:audit:cycles:v1.0: {' -> '.join(cyc_entities)}")

        # 6. Quarantine anomalies & rejected covenant extractions
        if any(k in ql for k in ("quarantine", "rejected", "dissolved", "invalid lei", "oversubscribed", "phantom", "dropped")):
            citations.add(str(G_QUAR))
            for e in sorted(self.g_quar.subjects(RDF.type, FIBO_BE_LE_LP.LegalEntity), key=str):
                eid = _short(e).replace("Entity_", "")
                lei = str(self.g_quar.value(e, CMKG.leiValue) or "")
                st = _short(self.g_quar.value(e, CMKG.hasEntityStatus) or "")
                facts.append(f"Quarantined LegalEntity in urn:cmkg:graph:quarantine:v1.0: {eid} (status={st}, lei={lei})")
            for f in sorted(self.g_quar.subjects(RDF.type, CMKG.CreditFacility), key=str):
                fid = _short(f).replace("Facility_", "")
                b_id = _short(self.g_quar.value(f, FIBO_FBC_DAE_DBT.hasBorrower)).replace("Entity_", "")
                fst = str(self.g_quar.value(f, CMKG.facilityStatus) or "")
                facts.append(f"Quarantined CreditFacility in urn:cmkg:graph:quarantine:v1.0: {fid} (status={fst}, borrower={b_id})")
            if COV_QUAR_PATH.exists():
                for q in json.loads(COV_QUAR_PATH.read_text(encoding="utf-8")):
                    facts.append(f"Quarantined Covenant: {q['covenant_id']} ({q['reason_code']} in {q['source_file']})")

        # 7. EU jurisdiction hierarchy rollups (SKOS broader+)
        if any(k in ql for k in ("eu", "european union", "jurisdiction", "domiciled")):
            citations.add(str(G_ONT))
            citations.add(str(G_GOLD))
            eu_jurs = set()
            for c in self.g_ont.subjects(RDF.type, SKOS.Concept):
                stack = list(self.g_ont.objects(c, SKOS.broader))
                seen_j: set[URIRef] = set()
                while stack:
                    cur = stack.pop()
                    if cur == CMKG.Jur_EU:
                        eu_jurs.add(c)
                        break
                    if cur not in seen_j:
                        seen_j.add(cur)
                        stack.extend(self.g_ont.objects(cur, SKOS.broader))
            eu_borrowers = set()
            for f in self.g_gold.subjects(RDF.type, CMKG.CreditFacility):
                b = self.g_gold.value(f, FIBO_FBC_DAE_DBT.hasBorrower)
                j = self.g_gold.value(b, CMKG.hasJurisdiction)
                if j in eu_jurs:
                    eu_borrowers.add((_short(b).replace("Entity_", ""), str(self.g_ont.value(j, SKOS.notation) or "")))
            if eu_borrowers:
                formatted = ", ".join(f"{eid} ({cc})" for eid, cc in sorted(eu_borrowers))
                facts.append(f"EU-domiciled borrowers via SKOS Jur_EU broader+ ({len(eu_borrowers)}): {formatted}")

        # 8. MDM attribute conflicts & zero owl:sameAs audit
        if any(k in ql for k in ("mdm", "conflict", "gleif", "crm", "survivorship", "sameas", "owl:sameas", "duplicate")):
            citations.add(str(G_GOLD))
            for ent in sorted(self.g_gold.subjects(CMKG.hasMDMConflict, None), key=str):
                eid = _short(ent).replace("Entity_", "")
                if seeds["entities"] and eid not in seeds["entities"]:
                    continue
                for c in self.g_gold.objects(ent, CMKG.hasMDMConflict):
                    attr = str(self.g_gold.value(c, CMKG.conflictAttribute) or "")
                    win = str(self.g_gold.value(c, CMKG.winningValue) or "")
                    ovr = str(self.g_gold.value(c, CMKG.overriddenValue) or "")
                    src = str(self.g_gold.value(c, CMKG.sourceSystem) or "")
                    facts.append(
                        f"MDM conflict on {eid} ({attr}): winning={win} (GLEIF), overridden={ovr} ({src})"
                    )
            sameas_cnt = sum(1 for _ in self.g_gold.triples((None, OWL.sameAs, None))) + sum(
                1 for _ in self.g_cyc.triples((None, OWL.sameAs, None))
            )
            facts.append(f"owl:sameAs links in Gold+Audit: {sameas_cnt} (zero owl:sameAs MDM policy)")

        # 9. SKOS synonym disambiguation
        if any(k in ql for k in ("skos", "synonym", "disambiguat", "spv", "vehicle", "group parent", "revolving line")):
            citations.add(str(G_ONT))
            for label, (cid, notation, pref_en) in sorted(self.skos_label_to_concept.items()):
                if len(label) >= 4 and label in ql:
                    facts.append(f"SKOS disambiguation '{label}' -> {cid} (notation={notation}, prefLabel={pref_en})")

        # Deduplicate while preserving order
        seen_facts: set[str] = set()
        unique_facts: list[str] = []
        for f in facts:
            if f not in seen_facts:
                seen_facts.add(f)
                unique_facts.append(f)

        context_parts = []
        if unique_facts:
            context_parts.append("=== SYMBOLIC KNOWLEDGE GRAPH EVIDENCE ===\n" + "\n".join(f"- {f}" for f in unique_facts))
        if vec_res["context_text"]:
            context_parts.append("=== VECTOR DOCUMENT SEEDS ===\n" + vec_res["context_text"])

        return {
            "engine": "hybrid_graphrag_ontology_guided",
            "seeds": seeds,
            "vector_seed_count": len(vec_res["chunks"]),
            "graph_facts": unique_facts,
            "citations": sorted(citations),
            "context_text": "\n\n".join(context_parts),
        }