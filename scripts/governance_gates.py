"""Deterministic governance preflight for Humanity Loop high-impact actions."""

from __future__ import annotations

from typing import Any, Dict, List


# These values are review attestations, not proof of the underlying review.
# Only JSON booleans are accepted: text such as "false" is not an attestation.
BOOLEAN_FIELDS = (
    "high_impact", "evidence_verified", "dissent_review_completed",
    "dissent_block", "rollback_plan", "containment_plan",
    "catastrophic_review_completed", "catastrophic_veto",
    "human_approval_required", "human_approval_received",
)


def evaluate_governance_gate(proposal: Dict[str, Any]) -> Dict[str, Any]:
    """Return GO, HOLD, or BLOCK plus reasons, without granting authority.

    The minimum checks from GOVERNANCE.md are fail-closed on malformed input.
    A valid explicit veto must not be lost even when other fields are invalid.
    Missing optional checks are treated as absent, never as affirmative.
    """
    reasons: List[str] = []
    if not isinstance(proposal, dict):
        return {"decision": "HOLD", "reasons": ["invalid proposal object"]}

    for field in BOOLEAN_FIELDS:
        if field in proposal and type(proposal[field]) is not bool:
            reasons.append(f"invalid boolean attestation: {field}")
    if "high_impact" not in proposal:
        reasons.append("high-impact classification missing")

    triggers = proposal.get("catastrophic_risk_triggers", [])
    valid_triggers = isinstance(triggers, list) and all(
        isinstance(item, str) and bool(item.strip()) for item in triggers
    )
    if not valid_triggers:
        reasons.append("invalid catastrophic-risk trigger list")

    if proposal.get("high_impact") is True:
        if "dissent_block" not in proposal:
            reasons.append("10th-Man fatal-flaw disposition missing")
        if "catastrophic_risk_triggers" not in proposal:
            reasons.append("catastrophic-risk classification missing")
        if "human_approval_required" not in proposal:
            reasons.append("human approval classification missing")
        if proposal.get("evidence_verified") is not True:
            reasons.append("independent evidence verification missing")
        if proposal.get("dissent_review_completed") is not True:
            reasons.append("10th-Man review missing")
        if proposal.get("rollback_plan") is not True or proposal.get("containment_plan") is not True:
            reasons.append("rollback/containment check incomplete")

    if proposal.get("dissent_block") is True:
        return {"decision": "BLOCK", "reasons": reasons + ["10th-Man identified a fatal flaw"]}

    if valid_triggers and triggers:
        if proposal.get("catastrophic_review_completed") is not True:
            reasons.append("catastrophic-risk review missing")
        if "catastrophic_veto" not in proposal:
            reasons.append("catastrophic-risk veto disposition missing")
    if proposal.get("catastrophic_veto") is True:
        return {"decision": "BLOCK", "reasons": reasons + ["Catastrophic-Risk Governor veto"]}

    if proposal.get("human_approval_required") is True and proposal.get("human_approval_received") is not True:
        reasons.append("required human approval missing")

    return {"decision": "HOLD" if reasons else "GO", "reasons": reasons}
