from __future__ import annotations

import csv
import json
from pathlib import Path

from ingestion.dual_store_sync.rdf_to_neo4j import SNAPSHOT_PATH, export_lpg_snapshot

ROOT = Path(__file__).resolve().parent.parent.parent
NEPTUNE_DIR = ROOT / "data" / "neptune_export"

VERTEX_HEADERS = [
    "~id",
    "~label",
    "name:String",
    "leiValue:String",
    "facilityId:String",
    "currencyCode:String",
    "principalAmount:Double",
    "isSanctioned:Bool",
    "isGoldenRecord:Bool",
    "graphScope:String",
]

EDGE_HEADERS = [
    "~id",
    "~from",
    "~to",
    "~label",
    "graphScope:String",
]


def export_neptune_csv(
    snapshot_path: Path = SNAPSHOT_PATH,
    out_dir: Path = NEPTUNE_DIR,
) -> dict[str, int]:
    """
    Generate Amazon Neptune Gremlin / OpenCypher Bulk Loader compatible CSV files
    from the canonical CMKG LPG snapshot.
    """
    if not snapshot_path.exists():
        lpg = export_lpg_snapshot()
    else:
        lpg = json.loads(snapshot_path.read_text(encoding="utf-8"))

    out_dir.mkdir(parents=True, exist_ok=True)
    vertices_csv = out_dir / "vertices.csv"
    edges_csv = out_dir / "edges.csv"

    with vertices_csv.open("w", encoding="utf-8", newline="") as vf:
        writer = csv.DictWriter(vf, fieldnames=VERTEX_HEADERS)
        writer.writeheader()
        for n in lpg["nodes"]:
            p = n["props"]
            labels = [lbl for lbl in n["labels"] if lbl != "CMKGResource"]
            name_val = (
                p.get("legalName")
                or p.get("formalName")
                or p.get("label")
                or p.get("prefLabel_en")
                or p.get("identifierValue")
                or n["id"]
            )
            writer.writerow(
                {
                    "~id": n["id"],
                    "~label": ";".join(labels) if labels else "CMKGResource",
                    "name:String": str(name_val),
                    "leiValue:String": str(p.get("leiValue", "")),
                    "facilityId:String": str(p.get("facilityId", "")),
                    "currencyCode:String": str(p.get("currencyCode", "")),
                    "principalAmount:Double": "" if "principalAmount" not in p else str(p["principalAmount"]),
                    "isSanctioned:Bool": "" if "isSanctioned" not in p else str(bool(p["isSanctioned"])).lower(),
                    "isGoldenRecord:Bool": "" if "isGoldenRecord" not in p else str(bool(p["isGoldenRecord"])).lower(),
                    "graphScope:String": str(p.get("graphScope", "gold")),
                }
            )

    with edges_csv.open("w", encoding="utf-8", newline="") as ef:
        writer = csv.DictWriter(ef, fieldnames=EDGE_HEADERS)
        writer.writeheader()
        for idx, e in enumerate(lpg["edges"], start=1):
            writer.writerow(
                {
                    "~id": f"e_{idx:05d}",
                    "~from": e["from"],
                    "~to": e["to"],
                    "~label": e["type"],
                    "graphScope:String": str(e["props"].get("graphScope", "gold")),
                }
            )

    return {
        "vertices_written": len(lpg["nodes"]),
        "edges_written": len(lpg["edges"]),
    }


if __name__ == "__main__":
    print(json.dumps(export_neptune_csv(), indent=2))