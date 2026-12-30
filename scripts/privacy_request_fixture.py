"""Offline, synthetic privacy-request intake decision fixture. No I/O."""

KEYS = {
    "synthetic", "kind", "private_channel", "sensitive_material_present",
    "duplicate", "authority_verified", "record_scope_verified",
}
FLAGS = KEYS - {"kind"}
KINDS = {"access", "correction", "deletion", "revoke"}


def disposition(fixture: dict) -> str:
    """Return only a review disposition, never permission to mutate or disclose."""
    if type(fixture) is not dict or fixture.keys() != KEYS:
        return "invalid_fixture"
    if any(type(fixture[key]) is not bool for key in FLAGS):
        return "invalid_fixture"
    if fixture["synthetic"] is not True:
        return "invalid_fixture"
    kind = fixture["kind"]
    if type(kind) is not str or kind not in KINDS:
        return "invalid_fixture"
    if fixture["sensitive_material_present"]:
        return "restrict_visibility_and_escalate_to_maintainer"
    if not fixture["private_channel"]:
        return "redirect_privately_without_confirmation"
    if fixture["duplicate"]:
        return "reconcile_existing_private_case"
    if kind == "revoke":
        return "explain_self_service_revocation_only"
    if not fixture["authority_verified"]:
        return "hold_without_confirming_record"
    if not fixture["record_scope_verified"]:
        return "hold_for_record_scope"
    return "human_review_only"
