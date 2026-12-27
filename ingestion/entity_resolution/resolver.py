from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

LEGAL_SUFFIXES = {
    "ag", "gmbh", "sarl", "dac", "ltd", "plc", "corp", "lp", "scsp", "sa", "ab",
    "inc", "llc", "co", "limited", "holding", "holdings",
}

AUTO_MERGE_THRESHOLD = 0.88
HUMAN_REVIEW_THRESHOLD = 0.50
SOFT_TOKEN_JW_THRESHOLD = 0.90


@dataclass(frozen=True)
class CanonicalEntity:
    entity_id: str
    legal_name: str
    lei: str
    bic: str
    jurisdiction_code: str
    entity_status_code: str
    source_system: str
    updated_at: str


@dataclass(frozen=True)
class ExternalRecord:
    external_id: str
    source_system: str
    raw_name: str
    lei: str
    bic: str
    jurisdiction_code: str
    reported_status: str
    updated_at: str
    expected_canonical_id: str = ""
    expected_disposition: str = ""


@dataclass(frozen=True)
class ERDecision:
    external_id: str
    source_system: str
    raw_name: str
    matched_canonical_id: str | None
    disposition: str  # AUTO_MERGE_DETERMINISTIC | AUTO_MERGE_PROBABILISTIC | HUMAN_REVIEW | NO_MATCH_NEW_ENTITY
    confidence: float
    method: str
    reported_status: str
    updated_at: str
    expected_canonical_id: str = ""
    expected_disposition: str = ""


def normalize_name(name: str) -> str:
    """Normalize punctuation, legal abbreviations, and Roman numeral I -> 1."""
    text = name.lower().strip()
    text = text.replace("s.a.r.l.", "sarl").replace("s.a r.l.", "sarl").replace("s.à r.l.", "sarl")
    text = text.replace("g.m.b.h.", "gmbh").replace("a.g.", "ag")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = [t for t in text.split() if t]
    tokens = ["1" if t == "i" else t for t in tokens]
    return " ".join(tokens)


def core_tokens(name: str) -> set[str]:
    norm = normalize_name(name)
    tokens = [t for t in norm.split() if t not in LEGAL_SUFFIXES]
    return set(tokens) if tokens else set(norm.split())


def jaro_winkler(s1: str, s2: str, prefix_weight: float = 0.1) -> float:
    """Pure-Python exact Jaro-Winkler similarity in [0.0, 1.0]."""
    if s1 == s2:
        return 1.0
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0

    match_distance = max(0, max(len1, len2) // 2 - 1)
    s1_matches = [False] * len1
    s2_matches = [False] * len2
    matches = 0

    for i in range(len1):
        start = max(0, i - match_distance)
        end = min(i + match_distance + 1, len2)
        for j in range(start, end):
            if s2_matches[j] or s1[i] != s2[j]:
                continue
            s1_matches[i] = True
            s2_matches[j] = True
            matches += 1
            break

    if matches == 0:
        return 0.0

    transpositions = 0
    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1

    jaro = (
        (matches / len1)
        + (matches / len2)
        + ((matches - transpositions / 2.0) / matches)
    ) / 3.0

    prefix = 0
    for c1, c2 in zip(s1, s2):
        if c1 == c2 and prefix < 4:
            prefix += 1
        else:
            break

    return jaro + prefix * prefix_weight * (1.0 - jaro)


def symmetric_monge_elkan(t1: set[str], t2: set[str]) -> float:
    """Symmetric Monge-Elkan similarity using token-level Jaro-Winkler."""
    if not t1 or not t2:
        return 0.0
    fwd = sum(max(jaro_winkler(a, b) for b in t2) for a in t1) / len(t1)
    bwd = sum(max(jaro_winkler(b, a) for a in t1) for b in t2) / len(t2)
    return 0.5 * (fwd + bwd)


def soft_token_jaccard(t1: set[str], t2: set[str], threshold: float = SOFT_TOKEN_JW_THRESHOLD) -> float:
    """
    Soft Jaccard similarity: greedy 1-to-1 matching of tokens with JW >= threshold,
    handling 1-char transpositions ('captial'/'capital') and plurals ('line'/'lines')
    without inflating unrelated company names.
    """
    if not t1 and not t2:
        return 1.0
    if not t1 or not t2:
        return 0.0

    pairs: list[tuple[float, str, str]] = []
    for a in t1:
        for b in t2:
            sim = jaro_winkler(a, b)
            if sim >= threshold:
                pairs.append((sim, a, b))
    pairs.sort(reverse=True)

    used_a: set[str] = set()
    used_b: set[str] = set()
    matched_weight = 0.0
    matched_count = 0
    for sim, a, b in pairs:
        if a not in used_a and b not in used_b:
            used_a.add(a)
            used_b.add(b)
            matched_weight += sim
            matched_count += 1

    denom = len(t1) + len(t2) - matched_count
    return matched_weight / denom if denom > 0 else 0.0


def composite_similarity(ext: ExternalRecord, cand: CanonicalEntity) -> float:
    t_ext = core_tokens(ext.raw_name)
    t_cand = core_tokens(cand.legal_name)
    sme = symmetric_monge_elkan(t_ext, t_cand)
    sjac = soft_token_jaccard(t_ext, t_cand)
    jur_match = 1.0 if ext.jurisdiction_code.upper() == cand.jurisdiction_code.upper() else 0.0
    return round(0.40 * sme + 0.45 * sjac + 0.15 * jur_match, 4)


def load_external_feed(csv_path: Path) -> list[ExternalRecord]:
    records: list[ExternalRecord] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            records.append(
                ExternalRecord(
                    external_id=row["external_id"].strip(),
                    source_system=row["source_system"].strip(),
                    raw_name=row["raw_name"].strip(),
                    lei=(row.get("lei") or "").strip(),
                    bic=(row.get("bic") or "").strip(),
                    jurisdiction_code=(row.get("jurisdiction_code") or "").strip(),
                    reported_status=(row.get("reported_status") or "ACTIVE").strip(),
                    updated_at=(row.get("updated_at") or "").strip(),
                    expected_canonical_id=(row.get("expected_canonical_id") or "").strip(),
                    expected_disposition=(row.get("expected_disposition") or "").strip(),
                )
            )
    return records


def resolve_entities(
    external_records: Iterable[ExternalRecord],
    canonical_entities: list[CanonicalEntity],
) -> list[ERDecision]:
    """
    Two-stage Entity Resolution without owl:sameAs:
      Stage 1: Deterministic exact key match on LEI or BIC.
      Stage 2: Jurisdiction-blocked probabilistic scoring (Symmetric Monge-Elkan + Soft Token Jaccard).
    """
    by_lei = {c.lei.upper(): c for c in canonical_entities if c.lei}
    by_bic = {c.bic.upper(): c for c in canonical_entities if c.bic}
    by_jur: dict[str, list[CanonicalEntity]] = {}
    for c in canonical_entities:
        by_jur.setdefault(c.jurisdiction_code.upper(), []).append(c)

    decisions: list[ERDecision] = []
    for ext in external_records:
        # Stage 1: Deterministic exact identifier match
        if ext.lei and ext.lei.upper() in by_lei:
            cand = by_lei[ext.lei.upper()]
            decisions.append(
                ERDecision(
                    external_id=ext.external_id,
                    source_system=ext.source_system,
                    raw_name=ext.raw_name,
                    matched_canonical_id=cand.entity_id,
                    disposition="AUTO_MERGE_DETERMINISTIC",
                    confidence=1.0,
                    method="deterministic_lei",
                    reported_status=ext.reported_status,
                    updated_at=ext.updated_at,
                    expected_canonical_id=ext.expected_canonical_id,
                    expected_disposition=ext.expected_disposition,
                )
            )
            continue

        if ext.bic and ext.bic.upper() in by_bic:
            cand = by_bic[ext.bic.upper()]
            decisions.append(
                ERDecision(
                    external_id=ext.external_id,
                    source_system=ext.source_system,
                    raw_name=ext.raw_name,
                    matched_canonical_id=cand.entity_id,
                    disposition="AUTO_MERGE_DETERMINISTIC",
                    confidence=0.99,
                    method="deterministic_bic",
                    reported_status=ext.reported_status,
                    updated_at=ext.updated_at,
                    expected_canonical_id=ext.expected_canonical_id,
                    expected_disposition=ext.expected_disposition,
                )
            )
            continue

        # Stage 2: Blocked probabilistic matching (block on jurisdiction)
        candidates = by_jur.get(ext.jurisdiction_code.upper(), canonical_entities)
        best_cand: CanonicalEntity | None = None
        best_score = 0.0
        for cand in candidates:
            score = composite_similarity(ext, cand)
            if score > best_score:
                best_score = score
                best_cand = cand

        if best_cand is not None and best_score >= AUTO_MERGE_THRESHOLD:
            decisions.append(
                ERDecision(
                    external_id=ext.external_id,
                    source_system=ext.source_system,
                    raw_name=ext.raw_name,
                    matched_canonical_id=best_cand.entity_id,
                    disposition="AUTO_MERGE_PROBABILISTIC",
                    confidence=best_score,
                    method="probabilistic_monge_elkan_soft_jaccard",
                    reported_status=ext.reported_status,
                    updated_at=ext.updated_at,
                    expected_canonical_id=ext.expected_canonical_id,
                    expected_disposition=ext.expected_disposition,
                )
            )
        elif best_cand is not None and best_score >= HUMAN_REVIEW_THRESHOLD:
            decisions.append(
                ERDecision(
                    external_id=ext.external_id,
                    source_system=ext.source_system,
                    raw_name=ext.raw_name,
                    matched_canonical_id=best_cand.entity_id,
                    disposition="HUMAN_REVIEW",
                    confidence=best_score,
                    method="probabilistic_review_queue",
                    reported_status=ext.reported_status,
                    updated_at=ext.updated_at,
                    expected_canonical_id=ext.expected_canonical_id,
                    expected_disposition=ext.expected_disposition,
                )
            )
        else:
            decisions.append(
                ERDecision(
                    external_id=ext.external_id,
                    source_system=ext.source_system,
                    raw_name=ext.raw_name,
                    matched_canonical_id=None,
                    disposition="NO_MATCH_NEW_ENTITY",
                    confidence=best_score,
                    method="below_threshold",
                    reported_status=ext.reported_status,
                    updated_at=ext.updated_at,
                    expected_canonical_id=ext.expected_canonical_id,
                    expected_disposition=ext.expected_disposition,
                )
            )
    return decisions


def evaluate_er_decisions(decisions: list[ERDecision]) -> dict[str, float | int]:
    """Compute exact ER precision, recall, F1 for auto-merges and full disposition accuracy."""
    tp = fp = fn = exact_disp = 0
    for d in decisions:
        if d.expected_disposition and d.disposition == d.expected_disposition:
            exact_disp += 1
        pred_merge = d.disposition.startswith("AUTO_MERGE_")
        exp_merge = d.expected_disposition.startswith("AUTO_MERGE_")
        if pred_merge and exp_merge and d.matched_canonical_id == d.expected_canonical_id:
            tp += 1
        elif pred_merge and (not exp_merge or d.matched_canonical_id != d.expected_canonical_id):
            fp += 1
        elif (not pred_merge) and exp_merge:
            fn += 1

    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "total_records": len(decisions),
        "auto_merged": sum(1 for d in decisions if d.disposition.startswith("AUTO_MERGE_")),
        "human_review": sum(1 for d in decisions if d.disposition == "HUMAN_REVIEW"),
        "no_match": sum(1 for d in decisions if d.disposition == "NO_MATCH_NEW_ENTITY"),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "exact_disposition_accuracy": round(exact_disp / len(decisions), 4) if decisions else 1.0,
    }