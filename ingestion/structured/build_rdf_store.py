from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

import duckdb
from pyshacl import validate as shacl_validate
from rdflib import Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.entity_resolution.survivorship import SOURCE_PRIORITY
from ingestion.unstructured.covenant_extractor import (
    extract_and_gate_covenants,
    write_quarantine_report,
)
from lakehouse.build_medallion import run_medallion_pipeline

CMKG = Namespace("https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#")
PROV = Namespace("http://www.w3.org/ns/prov#")
SCHEMA = Namespace("https://schema.org/")
FIBO_BE_LE_LP = Namespace("https://spec.edmcouncil.org/fibo/ontology/BE/LegalEntities/LegalPersons/")
FIBO_FND_AAP_PPL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/AgentsAndPeople/People/")
FIBO_FND_ACC_CUR = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/Accounting/CurrencyAmount/")
FIBO_FND_PTY_RL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/Parties/Roles/")
FIBO_FND_REL_REL = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/Relations/Relations/")
FIBO_FBC_DAE_DBT = Namespace("https://spec.edmcouncil.org/fibo/ontology/FBC/DebtAndEquities/Debt/")
FIBO_FBC_FI_FI = Namespace("https://spec.edmcouncil.org/fibo/ontology/FBC/FinancialInstruments/FinancialInstruments/")

G_ONTOLOGY = URIRef("urn:cmkg:graph:ontology:v1.0")
G_GOLD = URIRef("urn:cmkg:graph:gold:v1.0")
G_CYCLES = URIRef("urn:cmkg:graph:audit:cycles:v1.0")
G_QUARANTINE = URIRef("urn:cmkg:graph:quarantine:v1.0")

CYCLE_ENTITY_IDS = {"LE_21", "LE_22", "LE_23"}
QUARANTINE_ENTITY_IDS = {"LE_24", "LE_25"}
CYCLE_FACILITY_IDS = {"FAC_14"}
QUARANTINE_FACILITY_IDS = {"FAC_15"}

ENTITY_TYPE_MAP = {
    "OPCO": CMKG.Ent_Operating,
    "HOLDCO": CMKG.Ent_Holding,
    "SPV": CMKG.Ent_SPV,
    "BANK": CMKG.Ent_Bank,
    "FUND": CMKG.Ent_Fund,
}
STATUS_MAP = {
    "ACTIVE": CMKG.Status_Active,
    "IN_LIQUIDATION": CMKG.Status_InLiquidation,
    "DISSOLVED": CMKG.Status_Dissolved,
}
INSTRUMENT_MAP = {
    "INST-TL": CMKG.Inst_TermLoan,
    "INST-RCF": CMKG.Inst_RCF,
}


def _iso_dt(ts: str) -> str:
    s = str(ts).strip().replace(" ", "T")
    if not s.endswith("Z") and "+" not in s:
        s += "Z"
    return s


def _party_uri(party_id: str, party_type: str) -> URIRef:
    return CMKG[f"Person_{party_id}"] if party_type == "NATURAL_PERSON" else CMKG[f"Entity_{party_id}"]


def _add_namespace_bindings(g: Graph) -> None:
    g.bind("cmkg", CMKG)
    g.bind("prov", PROV)
    g.bind("schema", SCHEMA)
    g.bind("fibo-be-le-lp", FIBO_BE_LE_LP)
    g.bind("fibo-fnd-aap-ppl", FIBO_FND_AAP_PPL)
    g.bind("fibo-fnd-acc-cur", FIBO_FND_ACC_CUR)
    g.bind("fibo-fnd-pty-rl", FIBO_FND_PTY_RL)
    g.bind("fibo-fnd-rel-rel", FIBO_FND_REL_REL)
    g.bind("fibo-fbc-dae-dbt", FIBO_FBC_DAE_DBT)
    g.bind("fibo-fbc-fi-fi", FIBO_FBC_FI_FI)


def build_enterprise_rdf_store() -> dict:
    # 1. Refresh Medallion Lakehouse + ER/MDM first
    medallion_summary = run_medallion_pipeline()

    lh_bronze = ROOT / "data" / "lakehouse" / "bronze"
    lh_gold = ROOT / "data" / "lakehouse" / "gold"
    er_mdm = json.loads((lh_gold / "er_mdm_summary.json").read_text(encoding="utf-8"))

    con = duckdb.connect(database=":memory:")
    groups = con.execute(f"SELECT * FROM read_parquet('{lh_bronze / 'corporate_groups.parquet'}')").fetchall()
    entities = con.execute(f"SELECT * FROM read_parquet('{lh_bronze / 'legal_entities.parquet'}')").fetchall()
    persons = con.execute(f"SELECT * FROM read_parquet('{lh_bronze / 'natural_persons.parquet'}')").fetchall()
    holdings = con.execute(f"SELECT * FROM read_parquet('{lh_bronze / 'equity_holdings.parquet'}')").fetchall()
    facilities = con.execute(f"SELECT * FROM read_parquet('{lh_bronze / 'credit_facilities.parquet'}')").fetchall()
    collaterals = con.execute(f"SELECT * FROM read_parquet('{lh_bronze / 'collaterals.parquet'}')").fetchall()
    con.close()

    ds = Dataset(default_union=False)
    g_ont = ds.graph(G_ONTOLOGY)
    g_gold = ds.graph(G_GOLD)
    g_cyc = ds.graph(G_CYCLES)
    g_quar = ds.graph(G_QUARANTINE)
    for g in (g_ont, g_gold, g_cyc, g_quar):
        _add_namespace_bindings(g)

    # 2. Load modular ontologies + SWRL risk rules into ontology named graph
    for path in (
        ROOT / "ontology" / "fibo_mireot.ttl",
        ROOT / "ontology" / "core.ttl",
        ROOT / "ontology" / "alignment.ttl",
        ROOT / "ontology" / "taxonomy.skos.ttl",
        ROOT / "rules" / "risk_rules.swrl.ttl",
    ):
        g_ont.parse(str(path), format="turtle")

    # 3. Corporate groups
    for group_id, group_name, hq_cc, src, updated_at in groups:
        uri = CMKG[f"Group_{group_id}"]
        g_gold.add((uri, RDF.type, CMKG.CorporateGroup))
        g_gold.add((uri, RDFS.label, Literal(group_name, lang="en")))
        g_gold.add((uri, CMKG.hasJurisdiction, CMKG[f"Jur_{hq_cc}"]))
        g_gold.add((uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))

    # 4. Legal entities partitioned into Gold / Audit:Cycles / Quarantine
    valid_facilities_map: dict[str, str] = {}
    canonical_name_to_id: dict[str, str] = {}
    sanctioned_uris: set[URIRef] = set()

    for (
        entity_id, legal_name, lei, bic, jur_cc, etype, estatus, group_id, is_sanc, src, updated_at
    ) in entities:
        if entity_id in QUARANTINE_ENTITY_IDS:
            tgt = g_quar
            is_golden = False
        elif entity_id in CYCLE_ENTITY_IDS:
            tgt = g_cyc
            is_golden = True
            canonical_name_to_id[legal_name] = entity_id
        else:
            tgt = g_gold
            is_golden = True
            canonical_name_to_id[legal_name] = entity_id

        uri = CMKG[f"Entity_{entity_id}"]
        tgt.add((uri, RDF.type, FIBO_BE_LE_LP.LegalEntity))
        tgt.add((uri, RDF.type, PROV.Organization))
        tgt.add((uri, RDF.type, SCHEMA.Organization))
        tgt.add((uri, RDFS.label, Literal(legal_name, lang="en")))
        tgt.add((uri, FIBO_FND_REL_REL.hasLegalName, Literal(legal_name, datatype=XSD.string)))
        tgt.add((uri, SCHEMA.legalName, Literal(legal_name, datatype=XSD.string)))
        tgt.add((uri, CMKG.leiValue, Literal(lei, datatype=XSD.string)))
        tgt.add((uri, SCHEMA.leiCode, Literal(lei, datatype=XSD.string)))
        tgt.add((uri, CMKG.hasJurisdiction, CMKG[f"Jur_{jur_cc}"]))
        tgt.add((uri, CMKG.hasEntityType, ENTITY_TYPE_MAP[etype]))
        tgt.add((uri, CMKG.hasEntityStatus, STATUS_MAP[estatus]))
        if group_id:
            tgt.add((uri, CMKG.belongsToGroup, CMKG[f"Group_{group_id}"]))
        tgt.add((uri, CMKG.isSanctioned, Literal(bool(is_sanc), datatype=XSD.boolean)))
        if is_sanc:
            tgt.add((uri, RDF.type, CMKG.SanctionedParty))
            sanctioned_uris.add(uri)
        tgt.add((uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))
        tgt.add((uri, PROV.generatedAtTime, Literal(_iso_dt(updated_at), datatype=XSD.dateTime)))

        if is_golden:
            tgt.add((uri, CMKG.isGoldenRecord, Literal(True, datatype=XSD.boolean)))
            tgt.add((uri, CMKG.goldenSourcePriority, Literal(SOURCE_PRIORITY.get(src, 99), datatype=XSD.integer)))

        # Canonical ExternalIdentifier nodes (LEI & BIC — zero owl:sameAs)
        lei_id_uri = CMKG[f"ExtID_LEI_{entity_id}"]
        tgt.add((lei_id_uri, RDF.type, CMKG.ExternalIdentifier))
        tgt.add((lei_id_uri, RDF.type, PROV.Entity))
        tgt.add((lei_id_uri, CMKG.identifierSchemeName, Literal("ISO_17442_LEI", datatype=XSD.string)))
        tgt.add((lei_id_uri, CMKG.identifierValue, Literal(lei, datatype=XSD.string)))
        tgt.add((lei_id_uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))
        tgt.add((lei_id_uri, CMKG.erMatchConfidence, Literal(Decimal("1.00"), datatype=XSD.decimal)))
        tgt.add((lei_id_uri, CMKG.erMatchMethod, Literal("authoritative_seed", datatype=XSD.string)))
        tgt.add((uri, CMKG.hasExternalIdentifier, lei_id_uri))
        tgt.add((lei_id_uri, CMKG.identifiesEntity, uri))

        if bic:
            bic_id_uri = CMKG[f"ExtID_BIC_{entity_id}"]
            tgt.add((bic_id_uri, RDF.type, CMKG.ExternalIdentifier))
            tgt.add((bic_id_uri, RDF.type, PROV.Entity))
            tgt.add((bic_id_uri, CMKG.identifierSchemeName, Literal("ISO_9362_BIC", datatype=XSD.string)))
            tgt.add((bic_id_uri, CMKG.identifierValue, Literal(bic, datatype=XSD.string)))
            tgt.add((bic_id_uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))
            tgt.add((bic_id_uri, CMKG.erMatchConfidence, Literal(Decimal("1.00"), datatype=XSD.decimal)))
            tgt.add((bic_id_uri, CMKG.erMatchMethod, Literal("authoritative_seed", datatype=XSD.string)))
            tgt.add((uri, CMKG.hasExternalIdentifier, bic_id_uri))
            tgt.add((bic_id_uri, CMKG.identifiesEntity, uri))

    # 5. Linked CRM / Bloomberg ExternalIdentifiers & MDM Conflict Audit Records (zero owl:sameAs)
    for link in er_mdm["linked_identifiers"]:
        cid = link["matched_canonical_id"]
        tgt = g_cyc if cid in CYCLE_ENTITY_IDS else g_gold
        ent_uri = CMKG[f"Entity_{cid}"]
        ext_uri = CMKG[f"ExtID_{link['external_id']}"]
        tgt.add((ext_uri, RDF.type, CMKG.ExternalIdentifier))
        tgt.add((ext_uri, RDF.type, PROV.Entity))
        tgt.add((ext_uri, CMKG.identifierSchemeName, Literal(f"{link['source_system']}_ID", datatype=XSD.string)))
        tgt.add((ext_uri, CMKG.identifierValue, Literal(link["external_id"], datatype=XSD.string)))
        tgt.add((ext_uri, CMKG.sourceSystem, Literal(link["source_system"], datatype=XSD.string)))
        tgt.add((ext_uri, CMKG.erMatchConfidence, Literal(Decimal(str(link["confidence"])), datatype=XSD.decimal)))
        tgt.add((ext_uri, CMKG.erMatchMethod, Literal(link["method"], datatype=XSD.string)))
        tgt.add((ent_uri, CMKG.hasExternalIdentifier, ext_uri))
        tgt.add((ext_uri, CMKG.identifiesEntity, ent_uri))

    for conf in er_mdm["mdm_conflicts"]:
        cid = conf["entity_id"]
        tgt = g_cyc if cid in CYCLE_ENTITY_IDS else g_gold
        ent_uri = CMKG[f"Entity_{cid}"]
        c_uri = CMKG[f"Conflict_{conf['conflict_id']}"]
        tgt.add((c_uri, RDF.type, CMKG.MDMConflictRecord))
        tgt.add((c_uri, RDF.type, PROV.Entity))
        tgt.add((c_uri, CMKG.conflictAttribute, Literal(conf["attribute_name"], datatype=XSD.string)))
        tgt.add((c_uri, CMKG.winningValue, Literal(conf["winning_value"], datatype=XSD.string)))
        tgt.add((c_uri, CMKG.overriddenValue, Literal(conf["overridden_value"], datatype=XSD.string)))
        tgt.add((c_uri, CMKG.sourceSystem, Literal(conf["overridden_source"], datatype=XSD.string)))
        tgt.add((ent_uri, CMKG.hasMDMConflict, c_uri))

    # 6. Natural Persons
    for person_id, full_name, nat_cc, is_sanc, src, updated_at in persons:
        uri = CMKG[f"Person_{person_id}"]
        g_gold.add((uri, RDF.type, FIBO_FND_AAP_PPL.NaturalPerson))
        g_gold.add((uri, RDF.type, PROV.Person))
        g_gold.add((uri, RDF.type, SCHEMA.Person))
        g_gold.add((uri, RDFS.label, Literal(full_name, lang="en")))
        g_gold.add((uri, FIBO_FND_REL_REL.hasFormalName, Literal(full_name, datatype=XSD.string)))
        g_gold.add((uri, CMKG.hasJurisdiction, CMKG[f"Jur_{nat_cc}"]))
        g_gold.add((uri, CMKG.isSanctioned, Literal(bool(is_sanc), datatype=XSD.boolean)))
        if is_sanc:
            g_gold.add((uri, RDF.type, CMKG.SanctionedParty))
            sanctioned_uris.add(uri)
        g_gold.add((uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))

    # 7. Equity Holdings + Direct holdsEquityIn & controls Edges + ShareholderRole
    direct_control_edges: set[tuple[URIRef, URIRef]] = set()
    active_ownership_edges: dict[URIRef, list[tuple[URIRef, float]]] = {}

    for (
        h_id, holder_id, holder_type, target_id, own_pct, vote_pct, share_cls, eff_date, term_date, is_act, src
    ) in holdings:
        if target_id in QUARANTINE_ENTITY_IDS:
            tgt = g_quar
        elif target_id in CYCLE_ENTITY_IDS or holder_id in CYCLE_ENTITY_IDS:
            tgt = g_cyc
        else:
            tgt = g_gold

        h_uri = CMKG[f"Holding_{h_id}"]
        holder_uri = _party_uri(holder_id, holder_type)
        target_uri = CMKG[f"Entity_{target_id}"]

        tgt.add((h_uri, RDF.type, CMKG.EquityHolding))
        tgt.add((h_uri, RDF.type, PROV.Entity))
        tgt.add((h_uri, CMKG.hasHolder, holder_uri))
        tgt.add((h_uri, CMKG.holdsShareInEntity, target_uri))
        tgt.add((h_uri, CMKG.ownershipPercentage, Literal(Decimal(str(own_pct)), datatype=XSD.decimal)))
        tgt.add((h_uri, CMKG.votingRightsPercentage, Literal(Decimal(str(vote_pct)), datatype=XSD.decimal)))
        tgt.add((h_uri, CMKG.shareClass, Literal(share_cls, datatype=XSD.string)))
        tgt.add((h_uri, CMKG.effectiveDate, Literal(str(eff_date), datatype=XSD.date)))
        if term_date is not None:
            tgt.add((h_uri, CMKG.terminationDate, Literal(str(term_date), datatype=XSD.date)))
        tgt.add((h_uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))

        # Direct equity edge for path traversals & cycle detection
        if is_act:
            tgt.add((holder_uri, CMKG.holdsEquityIn, target_uri))
            if tgt is not g_quar:
                active_ownership_edges.setdefault(holder_uri, []).append((target_uri, float(own_pct) / 100.0))
            if float(own_pct) > 50.0 or float(vote_pct) > 50.0:
                tgt.add((holder_uri, CMKG.controls, target_uri))
                if tgt is not g_quar:
                    direct_control_edges.add((holder_uri, target_uri))

        # Explicit ShareholderRole (Autonomous Entity vs. Role Pattern)
        sh_role = CMKG[f"Role_Shareholder_{h_id}"]
        tgt.add((sh_role, RDF.type, CMKG.ShareholderRole))
        tgt.add((sh_role, FIBO_FND_PTY_RL.isPlayedBy, holder_uri))
        tgt.add((holder_uri, FIBO_FND_PTY_RL.playsRole, sh_role))
        tgt.add((sh_role, CMKG.inContextOf, target_uri))

    # Derive UltimateBeneficialOwnerRole (> 25% effective stake) for NaturalPersons
    person_uris = [CMKG[f"Person_{p[0]}"] for p in persons]
    ubo_counter = 0
    for p_uri in person_uris:
        # Sum effective ownership across all simple paths up to depth 5
        effective_totals: dict[URIRef, float] = {}
        stack: list[tuple[URIRef, float, set[URIRef], int]] = [(p_uri, 1.0, {p_uri}, 0)]
        while stack:
            curr, mult, visited, depth = stack.pop()
            if depth >= 5:
                continue
            for nxt, frac in active_ownership_edges.get(curr, []):
                if nxt in visited:
                    continue
                new_mult = mult * frac
                effective_totals[nxt] = effective_totals.get(nxt, 0.0) + new_mult
                stack.append((nxt, new_mult, visited | {nxt}, depth + 1))

        for target_uri, eff_frac in sorted(effective_totals.items(), key=lambda x: str(x[0])):
            if eff_frac > 0.25:
                ubo_counter += 1
                ubo_role = CMKG[f"Role_UBO_{ubo_counter:03d}"]
                g_gold.add((ubo_role, RDF.type, CMKG.UltimateBeneficialOwnerRole))
                g_gold.add((ubo_role, FIBO_FND_PTY_RL.isPlayedBy, p_uri))
                g_gold.add((p_uri, FIBO_FND_PTY_RL.playsRole, ubo_role))
                g_gold.add((ubo_role, CMKG.inContextOf, target_uri))

    # 8. Credit Facilities + Borrower/Lender/Guarantor Roles
    facility_borrower_map: dict[URIRef, URIRef] = {}
    facility_guarantor_map: dict[URIRef, URIRef] = {}

    for (
        fac_id, fac_name, b_id, l_id, g_id, g_type, inst_code, curr, amt, fstat, eff_dt, mat_dt, src, updated_at
    ) in facilities:
        if fac_id in QUARANTINE_FACILITY_IDS:
            tgt = g_quar
        elif fac_id in CYCLE_FACILITY_IDS:
            tgt = g_cyc
            valid_facilities_map[fac_id] = b_id
        else:
            tgt = g_gold
            valid_facilities_map[fac_id] = b_id

        f_uri = CMKG[f"Facility_{fac_id}"]
        b_uri = CMKG[f"Entity_{b_id}"]
        l_uri = CMKG[f"Entity_{l_id}"]

        tgt.add((f_uri, RDF.type, CMKG.CreditFacility))
        tgt.add((f_uri, RDF.type, PROV.Entity))
        tgt.add((f_uri, RDF.type, SCHEMA.LoanOrCredit))
        tgt.add((f_uri, CMKG.facilityId, Literal(fac_id, datatype=XSD.string)))
        tgt.add((f_uri, RDFS.label, Literal(fac_name, lang="en")))
        tgt.add((f_uri, FIBO_FBC_DAE_DBT.hasBorrower, b_uri))
        tgt.add((b_uri, CMKG.hasFacility, f_uri))
        tgt.add((f_uri, FIBO_FBC_DAE_DBT.hasLender, l_uri))
        tgt.add((f_uri, CMKG.hasInstrumentType, INSTRUMENT_MAP[inst_code]))
        tgt.add((f_uri, FIBO_FND_ACC_CUR.hasCurrency, CMKG[f"Currency_{curr}"]))
        tgt.add((f_uri, CMKG.currencyCode, Literal(curr, datatype=XSD.string)))
        tgt.add((f_uri, CMKG.principalAmount, Literal(Decimal(str(amt)), datatype=XSD.decimal)))
        tgt.add((f_uri, CMKG.facilityStatus, Literal(fstat, datatype=XSD.string)))
        tgt.add((f_uri, CMKG.effectiveDate, Literal(str(eff_dt), datatype=XSD.date)))
        tgt.add((f_uri, FIBO_FBC_FI_FI.hasMaturityDate, Literal(str(mat_dt), datatype=XSD.date)))
        tgt.add((f_uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))
        tgt.add((f_uri, PROV.generatedAtTime, Literal(_iso_dt(updated_at), datatype=XSD.dateTime)))

        b_role = CMKG[f"Role_Borrower_{fac_id}"]
        tgt.add((b_role, RDF.type, CMKG.BorrowerRole))
        tgt.add((b_role, FIBO_FND_PTY_RL.isPlayedBy, b_uri))
        tgt.add((b_uri, FIBO_FND_PTY_RL.playsRole, b_role))
        tgt.add((b_role, CMKG.inContextOf, f_uri))

        l_role = CMKG[f"Role_Lender_{fac_id}"]
        tgt.add((l_role, RDF.type, CMKG.LenderRole))
        tgt.add((l_role, FIBO_FND_PTY_RL.isPlayedBy, l_uri))
        tgt.add((l_uri, FIBO_FND_PTY_RL.playsRole, l_role))
        tgt.add((l_role, CMKG.inContextOf, f_uri))

        if tgt is not g_quar:
            facility_borrower_map[f_uri] = b_uri

        if g_id and g_type:
            guar_uri = _party_uri(g_id, g_type)
            tgt.add((f_uri, FIBO_FBC_DAE_DBT.hasGuarantor, guar_uri))
            g_role = CMKG[f"Role_Guarantor_{fac_id}"]
            tgt.add((g_role, RDF.type, CMKG.GuarantorRole))
            tgt.add((g_role, FIBO_FND_PTY_RL.isPlayedBy, guar_uri))
            tgt.add((guar_uri, FIBO_FND_PTY_RL.playsRole, g_role))
            tgt.add((g_role, CMKG.inContextOf, f_uri))
            if tgt is not g_quar:
                facility_guarantor_map[f_uri] = guar_uri

    # 9. Collaterals
    for col_id, fac_id, col_type, curr, val, pledgor_id, src in collaterals:
        tgt = g_cyc if fac_id in CYCLE_FACILITY_IDS else g_gold
        c_uri = CMKG[f"Collateral_{col_id}"]
        f_uri = CMKG[f"Facility_{fac_id}"]
        tgt.add((c_uri, RDF.type, FIBO_FBC_DAE_DBT.Collateral))
        tgt.add((c_uri, RDF.type, PROV.Entity))
        tgt.add((c_uri, CMKG.collateralType, Literal(col_type, datatype=XSD.string)))
        tgt.add((c_uri, CMKG.currencyCode, Literal(curr, datatype=XSD.string)))
        tgt.add((c_uri, CMKG.collateralValue, Literal(Decimal(str(val)), datatype=XSD.decimal)))
        tgt.add((c_uri, CMKG.sourceSystem, Literal(src, datatype=XSD.string)))
        tgt.add((f_uri, FIBO_FBC_DAE_DBT.isCollateralizedBy, c_uri))

    # 10. Unstructured Covenant Extraction + Real pySHACL Ingestion Gate
    accepted_covs, quarantined_covs = extract_and_gate_covenants(
        valid_facilities=valid_facilities_map,
        canonical_name_to_id=canonical_name_to_id,
    )
    write_quarantine_report(quarantined_covs)

    breached_facilities: set[URIRef] = set()
    for cov in accepted_covs:
        tgt = g_cyc if cov.facility_id in CYCLE_FACILITY_IDS else g_gold
        cov_uri = CMKG[f"Covenant_{cov.covenant_id}"]
        f_uri = CMKG[f"Facility_{cov.facility_id}"]
        tgt.add((cov_uri, RDF.type, CMKG.FinancialCovenant))
        tgt.add((cov_uri, RDF.type, PROV.Entity))
        tgt.add((cov_uri, CMKG.appliesToFacility, f_uri))
        tgt.add((cov_uri, CMKG.metricName, Literal(cov.metric_name, datatype=XSD.string)))
        tgt.add((cov_uri, CMKG.thresholdOperator, Literal(cov.threshold_operator, datatype=XSD.string)))
        tgt.add((cov_uri, CMKG.thresholdValue, Literal(Decimal(cov.threshold_value), datatype=XSD.decimal)))
        tgt.add((cov_uri, CMKG.observedValue, Literal(Decimal(cov.observed_value), datatype=XSD.decimal)))
        tgt.add((cov_uri, CMKG.extractionConfidence, Literal(Decimal(cov.extraction_confidence), datatype=XSD.decimal)))
        tgt.add((cov_uri, CMKG.isBreached, Literal(cov.is_breached, datatype=XSD.boolean)))
        tgt.add((cov_uri, PROV.wasDerivedFrom, URIRef(cov.source_document_uri)))
        tgt.add((cov_uri, CMKG.sourceDocumentURI, Literal(cov.source_document_uri, datatype=XSD.anyURI)))
        tgt.add((cov_uri, CMKG.sourceCharStart, Literal(cov.char_start, datatype=XSD.integer)))
        tgt.add((cov_uri, CMKG.sourceCharEnd, Literal(cov.char_end, datatype=XSD.integer)))
        tgt.add((cov_uri, CMKG.sourceExcerpt, Literal(cov.source_excerpt, datatype=XSD.string)))
        tgt.add((cov_uri, CMKG.sourceSystem, Literal("CMKG_CovenantNLP_v1", datatype=XSD.string)))
        tgt.add((cov_uri, PROV.generatedAtTime, Literal(cov.generated_at, datatype=XSD.dateTime)))
        if cov.is_breached:
            tgt.add((cov_uri, RDF.type, CMKG.BreachedCovenant))
            breached_facilities.add(f_uri)

    # 11. Materialize SWRL-01..SWRL-04 inferences deterministically into Gold
    # SWRL-01: Transitive indirect control (2+ hops)
    adj_ctrl: dict[URIRef, set[URIRef]] = {}
    for a, b in direct_control_edges:
        adj_ctrl.setdefault(a, set()).add(b)

    indirect_edges: set[tuple[URIRef, URIRef]] = set()
    for start in list(adj_ctrl.keys()):
        frontier = list(adj_ctrl.get(start, set()))
        visited: set[URIRef] = set()
        # 2-hop+ indirect control
        for first_hop in frontier:
            stack = list(adj_ctrl.get(first_hop, set()))
            while stack:
                node = stack.pop()
                if node in visited or node == start:
                    continue
                visited.add(node)
                indirect_edges.add((start, node))
                stack.extend(adj_ctrl.get(node, set()))
    for a, c in sorted(indirect_edges, key=lambda x: (str(x[0]), str(x[1]))):
        g_gold.add((a, CMKG.indirectlyControls, c))

    # SWRL-02: Sanction Contagion (via Guarantor, direct controller, or indirect controller)
    contagion_entities: set[URIRef] = set()
    for f_uri, guar_uri in facility_guarantor_map.items():
        if guar_uri in sanctioned_uris:
            b_uri = facility_borrower_map[f_uri]
            g_gold.add((b_uri, RDF.type, CMKG.SanctionContagionRisk))
            contagion_entities.add(b_uri)
    for o_uri, b_uri in direct_control_edges | indirect_edges:
        if o_uri in sanctioned_uris:
            g_gold.add((b_uri, RDF.type, CMKG.SanctionContagionRisk))
            contagion_entities.add(b_uri)

    # SWRL-03: BreachedFacility
    for f_uri in sorted(breached_facilities, key=str):
        g_gold.add((f_uri, RDF.type, CMKG.BreachedFacility))

    # SWRL-04: HighRiskCounterparty
    high_risk_entities: set[URIRef] = set()
    for f_uri in breached_facilities:
        b_uri = facility_borrower_map[f_uri]
        g_gold.add((b_uri, RDF.type, CMKG.HighRiskCounterparty))
        high_risk_entities.add(b_uri)
    for e_uri in contagion_entities:
        g_gold.add((e_uri, RDF.type, CMKG.HighRiskCounterparty))
        high_risk_entities.add(e_uri)

    # 12. Serialize N-Quads store
    out_nq = ROOT / "data" / "graphs" / "cmkg_store.nq"
    out_nq.parent.mkdir(parents=True, exist_ok=True)
    ds.serialize(destination=str(out_nq), format="nquads")

    # 13. Validate clean Gold + Ontology against SHACL (FIN-01..FIN-12)
    shapes_g = Graph().parse(str(ROOT / "rules" / "shapes.shacl.ttl"), format="turtle")
    gold_plus_ont = Graph()
    for t in g_ont:
        gold_plus_ont.add(t)
    for t in g_gold:
        gold_plus_ont.add(t)

    conforms, _, report_text = shacl_validate(
        gold_plus_ont,
        shacl_graph=shapes_g,
        inference="rdfs",
        advanced=True,
    )

    # Also verify that adding audit:cycles triggers FIN-03 on LE_21, LE_22, LE_23
    with_cycles = Graph()
    for t in gold_plus_ont:
        with_cycles.add(t)
    for t in g_cyc:
        with_cycles.add(t)
    cyc_conforms, cyc_res_g, _ = shacl_validate(
        with_cycles,
        shacl_graph=shapes_g,
        inference="rdfs",
        advanced=True,
    )
    SH = Namespace("http://www.w3.org/ns/shacl#")
    cyc_msgs = [str(o) for o in cyc_res_g.objects(None, SH.resultMessage)]

    return {
        "nquads_path": str(out_nq),
        "graph_triple_counts": {
            "ontology": len(g_ont),
            "gold": len(g_gold),
            "audit_cycles": len(g_cyc),
            "quarantine": len(g_quar),
            "total_quads": len(ds),
        },
        "covenants_accepted": len(accepted_covs),
        "covenants_quarantined": len(quarantined_covs),
        "swrl_inferences": {
            "indirect_control_edges": len(indirect_edges),
            "sanction_contagion_entities": sorted(str(u).split("#")[-1] for u in contagion_entities),
            "breached_facilities": sorted(str(u).split("#")[-1] for u in breached_facilities),
            "high_risk_counterparties": sorted(str(u).split("#")[-1] for u in high_risk_entities),
        },
        "gold_shacl_conforms": bool(conforms),
        "gold_shacl_report": report_text if not conforms else "Conforms: True (0 violations)",
        "cycles_audit_conforms": bool(cyc_conforms),
        "cycles_audit_violations": len(cyc_msgs),
        "cycles_audit_all_fin03": bool(cyc_msgs) and all("[FIN-03]" in m for m in cyc_msgs),
        "medallion_er_f1": medallion_summary["er_metrics"]["f1"],
    }


if __name__ == "__main__":
    res = build_enterprise_rdf_store()
    print(json.dumps(res, indent=2))