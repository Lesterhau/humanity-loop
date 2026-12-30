"""Synthetic rehearsal; no access, retention or deletion capability tested."""
import unittest

from privacy_request_fixture import disposition


def fixture(**changes):
    return {
        "synthetic": True,
        "kind": "deletion",
        "private_channel": True,
        "sensitive_material_present": False,
        "duplicate": False,
        "authority_verified": False,
        "record_scope_verified": False,
        **changes,
    }


class PrivacyRequestFixtureTests(unittest.TestCase):
    def test_rejects_non_fixture_and_unexpected_fields(self):
        for record in (None, [], {}, fixture(synthetic=False), fixture(raw="fixture-only")):
            with self.subTest(record=record):
                self.assertEqual(disposition(record), "invalid_fixture")

    def test_flags_require_literal_booleans(self):
        for value in (None, 1, "true", [], {}):
            self.assertEqual(disposition(fixture(authority_verified=value)), "invalid_fixture")

    def test_invalid_request_kinds_fail_closed(self):
        for value in (None, [], "export", "delete_all"):
            self.assertEqual(disposition(fixture(kind=value)), "invalid_fixture")

    def test_sensitive_input_takes_priority_over_duplicate_or_public(self):
        record = fixture(private_channel=False, sensitive_material_present=True, duplicate=True)
        self.assertEqual(disposition(record), "restrict_visibility_and_escalate_to_maintainer")

    def test_public_request_never_confirms_record(self):
        record = fixture(private_channel=False, authority_verified=True, record_scope_verified=True)
        self.assertEqual(disposition(record), "redirect_privately_without_confirmation")

    def test_duplicate_reconciled_without_repeating_decision(self):
        record = fixture(duplicate=True, authority_verified=True, record_scope_verified=True)
        self.assertEqual(disposition(record), "reconcile_existing_private_case")

    def test_revocation_is_self_service_guidance_only(self):
        self.assertEqual(disposition(fixture(kind="revoke")), "explain_self_service_revocation_only")

    def test_unverified_authority_or_record_requires_hold(self):
        self.assertEqual(disposition(fixture(record_scope_verified=True)), "hold_without_confirming_record")
        self.assertEqual(disposition(fixture(authority_verified=True)), "hold_for_record_scope")

    def test_verified_requests_only_reach_human_review(self):
        for kind in ("access", "correction", "deletion"):
            record = fixture(kind=kind, authority_verified=True, record_scope_verified=True)
            self.assertEqual(disposition(record), "human_review_only")
