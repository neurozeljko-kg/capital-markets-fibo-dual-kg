from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path

from pyshacl import validate as shacl_validate
from rdflib import Graph, Literal, Namespace, RDF, URIRef, XSD

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.entity_resolution.resolver import normalize_name

CMKG = Namespace("https://neurozeljko.github.io/capital-markets-fibo-dual-kg/ontology#")
PROV = Namespace("http://www.w3.org/ns/prov#")
SH = Namespace("http://www.w3.org/ns/shacl#")

RAW_DOCS_DIR = ROOT / "ingestion" / "unstructured" / "raw_docs"
SHAPES_PATH = ROOT / "rules" / "shapes.shacl.ttl"

COVENANT_PATTERN = re.compile(
    r"\[COVENANT\|"
    r"id=(?P<id>[^|]+)\|"
    r"facility=(?P<facility>[^|]+)\|"
    r"borrower=(?P<borrower>[^|]+)\|"
    r"metric=(?P<metric>[^|]+)\|"
    r"op=(?P<op>[^|]+)\|"
    r"threshold=(?P<threshold>[^|]+)\|"
    r"observed=(?P<observed>[^|]+)\|"
    r"confidence=(?P<confidence>[^\]]+)\]\s*\n(?P<excerpt>[^\n]+)"
)
DOC_URI_PATTERN = re.compile(r"^Document URI:\s*(\S+)", re.MULTILINE)


@dataclass
class ExtractedCovenant:
    covenant_id: str
    facility_id: str
    borrower_name: str
    resolved_entity_id: str | None
    metric_name: str
    threshold_operator: str
    threshold_value: str
    observed_value: str
    extraction_confidence: str
    is_breached: bool
    source_document_uri: str
    source_file: str
    char_start: int
    char_end: int
    source_excerpt: str
    generated_at: str = "2026-12-26T12:00:00Z"


@dataclass
class QuarantineEntry:
    covenant_id: str
    facility_id: str
    borrower_name: str
    source_file: str
    reason_code: str
    details: list[str]
    source_excerpt: str


def _is_breached(op: str, threshold: Decimal, observed: Decimal) -> bool:
    if op == "<=":
        return observed > threshold
    if op == ">=":
        return observed < threshold
    return False


def _covenant_to_mini_graph(cov: ExtractedCovenant) -> Graph:
    g = Graph()
    g.bind("cmkg", CMKG)
    g.bind("prov", PROV)
    uri = CMKG[f"Covenant_{cov.covenant_id}"]
    g.add((uri, RDF.type, CMKG.FinancialCovenant))
    g.add((uri, RDF.type, PROV.Entity))
    g.add((uri, CMKG.appliesToFacility, CMKG[f"Facility_{cov.facility_id}"]))
    g.add((uri, CMKG.metricName, Literal(cov.metric_name, datatype=XSD.string)))
    g.add((uri, CMKG.thresholdOperator, Literal(cov.threshold_operator, datatype=XSD.string)))
    g.add((uri, CMKG.thresholdValue, Literal(Decimal(cov.threshold_value), datatype=XSD.decimal)))
    g.add((uri, CMKG.observedValue, Literal(Decimal(cov.observed_value), datatype=XSD.decimal)))
    g.add((uri, CMKG.extractionConfidence, Literal(Decimal(cov.extraction_confidence), datatype=XSD.decimal)))
    g.add((uri, CMKG.isBreached, Literal(cov.is_breached, datatype=XSD.boolean)))
    g.add((uri, PROV.wasDerivedFrom, URIRef(cov.source_document_uri)))
    g.add((uri, CMKG.sourceDocumentURI, Literal(cov.source_document_uri, datatype=XSD.anyURI)))
    g.add((uri, CMKG.sourceCharStart, Literal(cov.char_start, datatype=XSD.integer)))
    g.add((uri, CMKG.sourceCharEnd, Literal(cov.char_end, datatype=XSD.integer)))
    g.add((uri, CMKG.sourceExcerpt, Literal(cov.source_excerpt, datatype=XSD.string)))
    g.add((uri, CMKG.sourceSystem, Literal("CMKG_CovenantNLP_v1", datatype=XSD.string)))
    g.add((uri, PROV.generatedAtTime, Literal(cov.generated_at, datatype=XSD.dateTime)))
    return g


def extract_and_gate_covenants(
    valid_facilities: dict[str, str],
    canonical_name_to_id: dict[str, str],
    docs_dir: Path = RAW_DOCS_DIR,
    shapes_path: Path = SHAPES_PATH,
) -> tuple[list[ExtractedCovenant], list[QuarantineEntry]]:
    """
    Parse synthetic credit agreements, resolve borrower & facility references,
    and validate every candidate through the pySHACL Ingestion Gate (FIN-07 & FIN-12).
    """
    shapes_g = Graph().parse(str(shapes_path), format="turtle")
    norm_name_map = {normalize_name(k): v for k, v in canonical_name_to_id.items()}

    accepted: list[ExtractedCovenant] = []
    quarantined: list[QuarantineEntry] = []

    for doc_path in sorted(docs_dir.glob("*.txt")):
        text = doc_path.read_text(encoding="utf-8")
        uri_match = DOC_URI_PATTERN.search(text)
        doc_uri = uri_match.group(1) if uri_match else f"urn:cmkg:doc:{doc_path.name}"

        for m in COVENANT_PATTERN.finditer(text):
            cov_id = m.group("id").strip()
            fac_id = m.group("facility").strip()
            borrower = m.group("borrower").strip()
            metric = m.group("metric").strip()
            op = m.group("op").strip()
            thr_str = m.group("threshold").strip()
            obs_str = m.group("observed").strip()
            conf_str = m.group("confidence").strip()
            excerpt = m.group("excerpt").strip()

            resolved_ent = norm_name_map.get(normalize_name(borrower))

            # Gate 1: Canonical Entity & Facility Resolution
            if fac_id not in valid_facilities or resolved_ent is None or valid_facilities[fac_id] != resolved_ent:
                quarantined.append(
                    QuarantineEntry(
                        covenant_id=cov_id,
                        facility_id=fac_id,
                        borrower_name=borrower,
                        source_file=doc_path.name,
                        reason_code="UNRESOLVED_ENTITY_OR_FACILITY",
                        details=[
                            f"Facility '{fac_id}' or borrower '{borrower}' failed canonical resolution against active credit catalog."
                        ],
                        source_excerpt=excerpt,
                    )
                )
                continue

            thr_dec = Decimal(thr_str)
            obs_dec = Decimal(obs_str)
            cov = ExtractedCovenant(
                covenant_id=cov_id,
                facility_id=fac_id,
                borrower_name=borrower,
                resolved_entity_id=resolved_ent,
                metric_name=metric,
                threshold_operator=op,
                threshold_value=thr_str,
                observed_value=obs_str,
                extraction_confidence=conf_str,
                is_breached=_is_breached(op, thr_dec, obs_dec),
                source_document_uri=doc_uri,
                source_file=doc_path.name,
                char_start=m.start(),
                char_end=m.end(),
                source_excerpt=excerpt,
            )

            # Gate 2: Real pySHACL Ingestion Gate (FIN-07 & FIN-12)
            mini_g = _covenant_to_mini_graph(cov)
            conforms, results_graph, _ = shacl_validate(
                mini_g,
                shacl_graph=shapes_g,
                inference="none",
                advanced=True,
            )
            if not conforms:
                msgs = [str(o) for o in results_graph.objects(None, SH.resultMessage)]
                quarantined.append(
                    QuarantineEntry(
                        covenant_id=cov_id,
                        facility_id=fac_id,
                        borrower_name=borrower,
                        source_file=doc_path.name,
                        reason_code="SHACL_INGESTION_GATE_REJECTED",
                        details=sorted(set(msgs)),
                        source_excerpt=excerpt,
                    )
                )
                continue

            accepted.append(cov)

    return accepted, quarantined


def write_quarantine_report(
    quarantined: list[QuarantineEntry],
    out_path: Path = ROOT / "data" / "graphs" / "covenant_quarantine.json",
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps([asdict(q) for q in quarantined], indent=2), encoding="utf-8")