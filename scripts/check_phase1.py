from __future__ import annotations

import importlib.util
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

from rdflib import Graph, Namespace, OWL, RDF

ROOT = Path(__file__).resolve().parent.parent
ONT_DIR = ROOT / "ontology"
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")

REQUIRED_DIRS = [
    ".github/workflows",
    "adrs",
    "data/graphs",
    "data/lakehouse/bronze",
    "data/lakehouse/silver",
    "data/lakehouse/gold",
    "docs/images",
    "ingestion/structured",
    "ingestion/entity_resolution",
    "ingestion/unstructured/raw_docs",
    "ingestion/dual_store_sync",
    "lakehouse/medallion_sql",
    "ontology",
    "queries/sparql",
    "queries/cypher",
    "reports",
    "retrieval",
    "rules",
    "scripts",
    "service",
    "tests/owl-negative",
    "tests/shacl-valid",
    "tests/shacl-invalid",
]


def main() -> int:
    failures: list[str] = []
    print("=== CMKG PHASE 1 VERIFICATION ===")

    # 1. Directory scaffold
    missing_dirs = [d for d in REQUIRED_DIRS if not (ROOT / d).is_dir()]
    if missing_dirs:
        failures.append(f"Missing directories: {missing_dirs}")
    else:
        print(f"  [PASS] Directory scaffold complete ({len(REQUIRED_DIRS)} directories)")

    # 2. pyproject.toml
    try:
        cfg = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        assert cfg["project"]["name"] == "capital-markets-fibo-dual-kg"
        print("  [PASS] pyproject.toml parsed cleanly")
    except Exception as exc:
        failures.append(f"pyproject.toml: {exc}")

    # 3. docker-compose.yml
    try:
        import yaml  # type: ignore

        dc = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
        for svc in ("oxigraph", "neo4j"):
            assert svc in dc["services"], f"Missing service: {svc}"
        print(f"  [PASS] docker-compose.yml parsed cleanly (services={list(dc['services'].keys())})")
    except Exception as exc:
        failures.append(f"docker-compose.yml: {exc}")

    # 4. catalog-v001.xml & referenced files
    try:
        cat_path = ONT_DIR / "catalog-v001.xml"
        tree = ET.parse(cat_path)
        uris = [el for el in tree.getroot() if el.tag.endswith("uri")]
        assert len(uris) == 8, f"Expected 8 catalog <uri> entries, got {len(uris)}"
        for el in uris:
            target = ONT_DIR / el.attrib["uri"]
            assert target.exists(), f"Missing catalog target: {target}"
        print(f"  [PASS] ontology/catalog-v001.xml verified ({len(uris)} local mappings)")
    except Exception as exc:
        failures.append(f"catalog-v001.xml: {exc}")

    # 5. Parse all 4 Turtle ontology modules
    graphs: dict[str, Graph] = {}
    for fname in ("fibo_mireot.ttl", "core.ttl", "alignment.ttl", "taxonomy.skos.ttl"):
        fpath = ONT_DIR / fname
        try:
            g = Graph().parse(str(fpath), format="turtle")
            graphs[fname] = g
            print(f"  [PASS] ontology/{fname} ({len(g)} triples)")
        except Exception as exc:
            failures.append(f"ontology/{fname}: {exc}")

    # 6. FIBO MIREOT counts (expect 35 classes, 25 properties = 18 obj + 7 data)
    if "fibo_mireot.ttl" in graphs:
        fg = graphs["fibo_mireot.ttl"]
        cls_cnt = sum(1 for _ in fg.subjects(RDF.type, OWL.Class))
        obj_cnt = sum(1 for _ in fg.subjects(RDF.type, OWL.ObjectProperty))
        dat_cnt = sum(1 for _ in fg.subjects(RDF.type, OWL.DatatypeProperty))
        with_def = sum(1 for c in fg.subjects(RDF.type, OWL.Class) if list(fg.objects(c, RDFS.isDefinedBy)))
        if not (cls_cnt == 35 and obj_cnt == 18 and dat_cnt == 7 and with_def == 35):
            failures.append(
                f"fibo_mireot counts mismatch: classes={cls_cnt}/35, isDefinedBy={with_def}/35, obj={obj_cnt}/18, data={dat_cnt}/7"
            )
        else:
            print(
                f"  [PASS] FIBO MIREOT exact counts: {cls_cnt} classes ({with_def} with isDefinedBy), {obj_cnt} object + {dat_cnt} data properties"
            )

    # 7. Core OWL 2 DL sanity checks
    if "core.ttl" in graphs:
        cg = graphs["core.ttl"]
        has_all_disjoint = any(cg.subjects(RDF.type, OWL.AllDisjointClasses))
        has_func = any(cg.subjects(RDF.type, OWL.FunctionalProperty))
        has_irref = any(cg.subjects(RDF.type, OWL.IrreflexiveProperty))
        has_trans = any(cg.subjects(RDF.type, OWL.TransitiveProperty))
        if not (has_all_disjoint and has_func and has_irref and has_trans):
            failures.append("core.ttl missing required OWL 2 DL axiom types")
        else:
            print("  [PASS] core.ttl axioms present (AllDisjoint, Functional, Irreflexive, Transitive)")

    # 8. SKOS taxonomy counts (4 schemes, 21 concepts, unique prefLabel per scheme+lang)
    if "taxonomy.skos.ttl" in graphs:
        tg = graphs["taxonomy.skos.ttl"]
        schemes = list(tg.subjects(RDF.type, SKOS.ConceptScheme))
        concepts = list(tg.subjects(RDF.type, SKOS.Concept))
        seen: dict[tuple[str, str, str], str] = {}
        dups: list[str] = []
        for c in concepts:
            for s in tg.objects(c, SKOS.inScheme):
                for lbl in tg.objects(c, SKOS.prefLabel):
                    key = (str(s), str(lbl.language or ""), str(lbl).strip().lower())
                    if key in seen and seen[key] != str(c):
                        dups.append(f"Duplicate prefLabel {key} on {seen[key]} and {c}")
                    seen[key] = str(c)
        if len(schemes) != 4 or len(concepts) != 21 or dups:
            failures.append(f"taxonomy.skos.ttl issues: schemes={len(schemes)}, concepts={len(concepts)}, dups={dups}")
        else:
            print(f"  [PASS] taxonomy.skos.ttl: {len(schemes)} schemes, {len(concepts)} concepts, 0 prefLabel collisions")

    # 9. Check optional Phase 2+ Python packages availability (informational)
    print("\n=== PYTHON ENVIRONMENT CHECK (PHASE 2+ PACKAGES) ===")
    for pkg in ("rdflib", "pyshacl", "duckdb", "pyarrow", "neo4j", "sqlalchemy", "fastapi", "sklearn", "pytest"):
        present = importlib.util.find_spec(pkg) is not None
        status = "INSTALLED" if present else "MISSING (will install via pip)"
        print(f"  - {pkg:12s}: {status}")

    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\n=== PHASE 1 COMPLETE: ALL PASS ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())