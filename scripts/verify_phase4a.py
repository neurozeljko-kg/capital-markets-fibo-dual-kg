from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = [
    "reasoning_report.txt",
    "shacl_validation_report.md",
    "entity_resolution_report.md",
    "dual_store_parity_report.md",
    "query_optimization_benchmark.md",
    "graphrag_eval_report.md",
    "kg_quality_freshness_report.md",
]


def main() -> int:
    print("=== CMKG PHASE 4A VERIFICATION (REPORTS + GRAPHRAG + FASTAPI + PYTEST) ===")

    # 1. Generate all 7 reports
    r1 = subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_reports.py")], cwd=str(ROOT))
    if r1.returncode != 0:
        print("  [FAIL] generate_reports.py exited with non-zero status")
        return 1

    missing = [f for f in REPORTS if not (ROOT / "reports" / f).exists()]
    if missing:
        print(f"  [FAIL] Missing report files: {missing}")
        return 1
    print(f"  [PASS] All {len(REPORTS)} evidence reports present in reports/")

    # 2. Run pytest suite
    print("\n=== RUNNING PYTEST SUITE ===")
    r2 = subprocess.run([sys.executable, "-m", "pytest", "-v"], cwd=str(ROOT))
    if r2.returncode != 0:
        print("  [FAIL] pytest suite failed")
        return 1

    print("\n=== PHASE 4A COMPLETE: ALL PASS ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())