"""Offline synthetic exercise for issue #35. Never accepts live records."""
from __future__ import annotations

import re

FIELDS = {
    "fixture_id", "synthetic", "adult", "record_consent", "public_consent",
    "revoked", "correction_pending", "ai_work", "human_minutes",
    "human_time_basis", "outcome",
}
FLAG_FIELDS = FIELDS - {"fixture_id", "human_minutes", "human_time_basis", "outcome"}
OUTCOMES = {"not_verified", "independent_public_evidence_fixture"}


def evaluate_fixture(record: dict) -> dict:
    """Test shape and policy only; no time, consent or outcome is authenticated."""
    if type(record) is not dict or set(record) != FIELDS:
        raise ValueError("unexpected_fields")
    if any(type(record[k]) is not bool for k in FLAG_FIELDS):
        raise ValueError("invalid_flag")
    if record["synthetic"] is not True:
        raise ValueError("synthetic_only")
    key = record["fixture_id"]
    if type(key) is not str or not re.fullmatch(r"FIXTURE-[0-9]{3}", key):
        raise ValueError("invalid_fixture_id")
    if record["adult"] is not True:
        raise ValueError("adult_only")
    if record["record_consent"] is not True:
        raise ValueError("record_opt_in_required")

    minutes = record["human_minutes"]
    basis = record["human_time_basis"]
    if type(minutes) is not int or not 0 <= minutes <= 1440:
        raise ValueError("invalid_minutes")
    if type(basis) is not str or basis != (
        "human_attestation_fixture" if minutes else "none"
    ):
        raise ValueError("human_time_requires_separate_attestation")
    outcome = record["outcome"]
    if type(outcome) is not str or outcome not in OUTCOMES:
        raise ValueError("unsupported_outcome")

    # This is a simulation result, not a real public view. No free text or ID
    # ever leaves the evaluator; keep review/funding decisions out of this tool.
    can_preview = (
        record["public_consent"]
        and not record["revoked"]
        and not record["correction_pending"]
    )
    preview = (
        {"synthetic": True,
         "ai_work_fixture": record["ai_work"],
         "outcome_evidence_fixture": outcome == "independent_public_evidence_fixture"}
        if can_preview else None
    )
    return {
        "synthetic": True,
        "human_minutes_fixture": minutes,
        "public_preview_fixture": preview,
        "verified_human_minutes": 0,
        "verified_outcomes": 0,
        "credential_issued": False,
    }


MAX_BATCH_RECORDS = 100


def evaluate_fixture_batch(records: list[dict]) -> list[dict]:
    """Evaluate a bounded synthetic batch without returning duplicate receipts."""
    if type(records) is not list or not 1 <= len(records) <= MAX_BATCH_RECORDS:
        raise ValueError("invalid_fixture_batch")
    seen: set[str] = set()
    results: list[dict] = []
    for record in records:
        result = evaluate_fixture(record)
        key = record["fixture_id"]
        if key in seen:
            raise ValueError("duplicate_fixture_id")
        seen.add(key)
        results.append(result)
    return results
