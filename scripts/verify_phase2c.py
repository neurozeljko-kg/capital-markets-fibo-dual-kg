from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from pyshacl import validate as shacl_validate
from rdflib import Graph, Namespace, OWL, RDF

ROOT = Path(__file__).resolve().parent.parent
ONT_DIR = ROOT / "ontology"
OWL_NEG_DIR = ROOT / "tests" / "owl-negative"
SHACL_VAL_DIR = ROOT / "tests" / "shacl-valid"
SHACL_INV_DIR = ROOT / "tests" / "shacl-invalid"
SHAPES_PATH = ROOT / "rules" / "shapes.shacl.ttl"

SH = Namespace("http://www.w3.org/ns/shacl#")

EXPECTED_INVALID_MAP = {
    "inv_01_fin01_ownership_over_100.ttl": ("[FIN-01]", 1),
    "inv_02_fin02_invalid_lei.ttl": ("[FIN-02]", 1),
    "inv_03_fin03_circular_ownership.ttl": ("[FIN-03]", 3),
    "inv_04_fin04_dissolved_borrower.ttl": ("[FIN-04]", 1),
    "inv_05_fin05_invalid_currency.ttl": ("[FIN-05]", 1),
    "inv_06_fin06_chronological_violation.ttl": ("[FIN-06]", 1),
    "inv_07_fin07_covenant_low_confidence.ttl": ("[FIN-07]", 1),
    "inv_08_fin08_percentage_out_of_bounds.ttl": ("[FIN-08]", 2),
    "inv_09_fin09_unsecured_high_value_facility.ttl": ("[FIN-09]", 1),
    "inv_10_fin10_legal_entity_ubo.ttl": ("[FIN-10]", 1),
    "inv_11_fin11_mdm_golden_sameas.ttl": ("[FIN-11]", 1),
    "inv_12_fin12_missing_freshness_provenance.ttl": ("[FIN-12]", 2),
}


def _load_tbox() -> Graph:
    g = Graph()
    for fname in ("fibo_mireot.ttl", "core.ttl", "alignment.ttl", "taxonomy.skos.ttl"):
        g.parse(str(ONT_DIR / fname), format="turtle")
    return g


def main() -> int:
    failures: list[str] = []
    print("=== CMKG PHASE 2C VERIFICATION (OWL NEGATIVE + SHACL VALID/INVALID) ===")

    # 1. Verify tests/owl-negative/catalog-v001.xml
    try:
        cat_path = OWL_NEG_DIR / "catalog-v001.xml"
        tree = ET.parse(cat_path)
        uris = [el for el in tree.getroot() if el.tag.endswith("uri")]
        assert len(uris) == 8, f"Expected 8 catalog <uri> entries, got {len(uris)}"
        for el in uris:
            target = (OWL_NEG_DIR / el.attrib["uri"]).resolve()
            assert target.exists(), f"Missing target file: {target}"
        print(f"  [PASS] tests/owl-negative/catalog-v001.xml verified ({len(uris)} offline mappings)")
    except Exception as exc:
        failures.append(f"owl-negative catalog: {exc}")

    # 2. Parse all 5 OWL 2 DL negative test files (headless HermiT runs in CI Stage 2)
    neg_files = sorted(OWL_NEG_DIR.glob("neg_*.ttl"))
    if len(neg_files) != 5:
        failures.append(f"Expected 5 neg_*.ttl files, found {len(neg_files)}")
    else:
        for nf in neg_files:
            try:
                ng = Graph().parse(str(nf), format="turtle")
                imports = list(ng.objects(None, OWL.imports))
                assert imports, "Missing owl:imports declaration"
                print(f"  [PASS] Parsed OWL negative fixture: {nf.name} ({len(ng)} triples)")
            except Exception as exc:
                failures.append(f"{nf.name}: {exc}")

    # 3. Load T-Box and SHACL shapes once
    tbox_g = _load_tbox()
    shapes_g = Graph().parse(str(SHAPES_PATH), format="turtle")

    # 4. Validate 5 shacl-valid fixtures (must all conform=True)
    val_files = sorted(SHACL_VAL_DIR.glob("val_*.ttl"))
    if len(val_files) != 5:
        failures.append(f"Expected 5 val_*.ttl files, found {len(val_files)}")
    for vf in val_files:
        data_g = Graph()
        for t in tbox_g:
            data_g.add(t)
        data_g.parse(str(vf), format="turtle")
        conforms, _, report_text = shacl_validate(
            data_g,
            shacl_graph=shapes_g,
            inference="rdfs",
            advanced=True,
        )
        if not conforms:
            failures.append(f"{vf.name} failed SHACL:\n{report_text}")
        else:
            print(f"  [PASS] SHACL valid: {vf.name} (Conforms: True)")

    # 5. Validate 12 isolated shacl-invalid fixtures (must hit ONLY target [FIN-XX] with sh:Violation)
    inv_files = sorted(SHACL_INV_DIR.glob("inv_*.ttl"))
    if len(inv_files) != 12:
        failures.append(f"Expected 12 inv_*.ttl files, found {len(inv_files)}")
    for inf in inv_files:
        if inf.name not in EXPECTED_INVALID_MAP:
            failures.append(f"Unexpected invalid fixture file: {inf.name}")
            continue
        expected_tag, expected_count = EXPECTED_INVALID_MAP[inf.name]
        data_g = Graph()
        for t in tbox_g:
            data_g.add(t)
        data_g.parse(str(inf), format="turtle")
        conforms, res_g, report_text = shacl_validate(
            data_g,
            shacl_graph=shapes_g,
            inference="rdfs",
            advanced=True,
        )
        results = list(res_g.subjects(RDF.type, SH.ValidationResult))
        msgs = [str(res_g.value(r, SH.resultMessage) or "") for r in results]
        sevs = [res_g.value(r, SH.resultSeverity) for r in results]
        isolated = bool(msgs) and all(expected_tag in m for m in msgs)
        all_viol = bool(sevs) and all(s == SH.Violation for s in sevs)
        if conforms or not isolated or not all_viol or len(results) != expected_count:
            failures.append(
                f"{inf.name}: conforms={conforms}, count={len(results)}/{expected_count}, "
                f"isolated={isolated}, all_violation={all_viol}, msgs={msgs}"
            )
        else:
            print(
                f"  [PASS] SHACL invalid isolated: {inf.name} -> {expected_tag} "
                f"({len(results)} sh:Violation hit(s))"
            )

    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\n=== PHASE 2C COMPLETE: ALL PASS ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())