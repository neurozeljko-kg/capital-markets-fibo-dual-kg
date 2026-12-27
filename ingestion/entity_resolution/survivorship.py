from __future__ import annotations

from dataclasses import dataclass

from ingestion.entity_resolution.resolver import CanonicalEntity, ERDecision

# Lower integer = higher trust authority (MDM Golden Record survivorship hierarchy)
SOURCE_PRIORITY: dict[str, int] = {
    "GLEIF": 1,
    "OFAC_EU_List": 1,
    "KYC_Registry": 1,
    "CoreBanking": 2,
    "Bloomberg": 3,
    "CRM_Legacy": 4,
}


@dataclass(frozen=True)
class MDMConflict:
    conflict_id: str
    entity_id: str
    external_id: str
    attribute_name: str
    winning_source: str
    winning_value: str
    overridden_source: str
    overridden_value: str
    resolution_rule: str


@dataclass(frozen=True)
class GoldenRecordBundle:
    canonical_entities: list[CanonicalEntity]
    linked_identifiers: list[ERDecision]
    review_queue: list[ERDecision]
    unmatched_records: list[ERDecision]
    conflicts: list[MDMConflict]


def apply_mdm_survivorship(
    canonical_entities: list[CanonicalEntity],
    decisions: list[ERDecision],
) -> GoldenRecordBundle:
    """
    Reconcile merged external records against canonical Golden Records using
    deterministic source-trust priority (and timestamp tie-breaker), emitting
    an auditable MDMConflict record for every cross-source attribute clash.
    """
    canon_map = {c.entity_id: c for c in canonical_entities}
    linked: list[ERDecision] = []
    review_queue: list[ERDecision] = []
    unmatched: list[ERDecision] = []
    conflicts: list[MDMConflict] = []
    conflict_idx = 0

    for d in decisions:
        if d.disposition.startswith("AUTO_MERGE_") and d.matched_canonical_id in canon_map:
            linked.append(d)
            golden = canon_map[d.matched_canonical_id]
            gold_prio = SOURCE_PRIORITY.get(golden.source_system, 99)
            ext_prio = SOURCE_PRIORITY.get(d.source_system, 99)

            # Check entity_status_code disagreement (e.g., GLEIF ACTIVE vs CRM_Legacy IN_LIQUIDATION / DISSOLVED)
            if d.reported_status and d.reported_status.upper() != golden.entity_status_code.upper():
                conflict_idx += 1
                if gold_prio < ext_prio or (gold_prio == ext_prio and golden.updated_at >= d.updated_at):
                    win_src, win_val = golden.source_system, golden.entity_status_code
                    lose_src, lose_val = d.source_system, d.reported_status
                    rule = f"source_priority({gold_prio}<{ext_prio})"
                else:
                    win_src, win_val = d.source_system, d.reported_status
                    lose_src, lose_val = golden.source_system, golden.entity_status_code
                    rule = f"source_priority({ext_prio}<{gold_prio})"
                conflicts.append(
                    MDMConflict(
                        conflict_id=f"MDM_CONF_{conflict_idx:03d}",
                        entity_id=golden.entity_id,
                        external_id=d.external_id,
                        attribute_name="entity_status_code",
                        winning_source=win_src,
                        winning_value=win_val,
                        overridden_source=lose_src,
                        overridden_value=lose_val,
                        resolution_rule=rule,
                    )
                )

            # Check legal_name surface drift
            if d.raw_name.strip().lower() != golden.legal_name.strip().lower():
                conflict_idx += 1
                conflicts.append(
                    MDMConflict(
                        conflict_id=f"MDM_CONF_{conflict_idx:03d}",
                        entity_id=golden.entity_id,
                        external_id=d.external_id,
                        attribute_name="legal_name",
                        winning_source=golden.source_system,
                        winning_value=golden.legal_name,
                        overridden_source=d.source_system,
                        overridden_value=d.raw_name,
                        resolution_rule=f"source_priority({gold_prio}<={ext_prio})",
                    )
                )
        elif d.disposition == "HUMAN_REVIEW":
            review_queue.append(d)
        else:
            unmatched.append(d)

    return GoldenRecordBundle(
        canonical_entities=canonical_entities,
        linked_identifiers=linked,
        review_queue=review_queue,
        unmatched_records=unmatched,
        conflicts=conflicts,
    )