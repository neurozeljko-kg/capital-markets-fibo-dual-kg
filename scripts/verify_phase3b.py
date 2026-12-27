from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion.dual_store_sync.parity_engine import run_dual_store_parity
from queries.benchmark_queries import run_benchmarks


def main() -> int:
    failures: list[str] = []
    print("=== CMKG PHASE 3B VERIFICATION (25 CYPHER + DUAL-STORE PARITY + BENCHMARK) ===")

    # 1. Run 25-query dual-store parity & write reports/dual_store_parity_report.md
    parity = run_dual_store_parity(write_report=True)
    print(f"  [INFO] Parity execution mode: {parity['mode']}")
    if parity["lint_errors"]:
        failures.append(f"Cypher lint errors: {parity['lint_errors']}")
    else:
        print("  [PASS] All 25 Cypher query files passed static contract lint")

    for r in parity["results"]:
        if r["parity_match"]:
            print(f"  [PASS] {r['query']}: SPARQL={r['sparql_rows']} == Cypher/LPG={r['cypher_rows']}")
        else:
            failures.append(
                f"{r['query']}: MISMATCH SPARQL={r['sparql_rows']} ({r['sample_sparql']}) "
                f"vs Cypher/LPG={r['cypher_rows']} ({r['sample_cypher']})"
            )

    # 2. Run query optimization benchmarks & write reports/query_optimization_benchmark.md
    bench = run_benchmarks(iterations=5, write_report=True)
    print("\n  [PASS] SPARQL Optimization Benchmark:")
    for r in bench["sparql_results"]:
        if not r["row_parity"]:
            failures.append(f"Benchmark {r['id']} row mismatch: slow={r['slow_rows']}, opt={r['opt_rows']}")
        print(
            f"         - {r['id']} ({r['name']}): slow={r['slow_ms']}ms -> opt={r['opt_ms']}ms "
            f"({r['speedup_x']}x speedup, rows={r['opt_rows']})"
        )
    print(f"  [INFO] Cypher live benchmark status: {bench['cypher_status']}")

    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\n=== PHASE 3B COMPLETE: ALL PASS (25/25 PARITY + BENCHMARKS GENERATED) ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())