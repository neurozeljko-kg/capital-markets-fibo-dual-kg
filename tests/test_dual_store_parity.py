from __future__ import annotations

from ingestion.dual_store_sync.parity_engine import run_dual_store_parity


def test_dual_store_25_query_parity() -> None:
    summary = run_dual_store_parity(write_report=False)
    assert not summary["lint_errors"], f"Cypher lint errors: {summary['lint_errors']}"
    assert summary["total_queries"] == 25
    mismatches = [r for r in summary["results"] if not r["parity_match"]]
    assert not mismatches, f"Parity mismatches found: {mismatches}"
    assert summary["matched_queries"] == 25