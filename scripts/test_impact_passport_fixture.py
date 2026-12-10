import unittest

from impact_passport_fixture import evaluate_fixture, evaluate_fixture_batch, MAX_BATCH_RECORDS


def record(**changes):
    return {
        "fixture_id": "FIXTURE-001", "synthetic": True, "adult": True,
        "record_consent": True, "public_consent": False, "revoked": False,
        "correction_pending": False, "ai_work": True, "human_minutes": 0,
        "human_time_basis": "none", "outcome": "not_verified",
        **changes,
    }


class PassportFixtureTests(unittest.TestCase):
    def test_private_default_and_public_sharing_are_distinct(self):
        self.assertIsNone(evaluate_fixture(record())["public_preview_fixture"])
        r = evaluate_fixture(record(public_consent=True))
        self.assertEqual(r["public_preview_fixture"], {
            "synthetic": True, "ai_work_fixture": True, "outcome_evidence_fixture": False,
        })
        self.assertFalse(r["credential_issued"])


    def test_batch_rejects_duplicate_even_if_consent_or_revocation_conflict(self):
        original = record(public_consent=True)
        for duplicate in (dict(original), record(revoked=True), record(correction_pending=True)):
            with self.subTest(duplicate=duplicate), self.assertRaisesRegex(ValueError, "duplicate_fixture_id"):
                evaluate_fixture_batch([original, duplicate])

    def test_batch_rejects_invalid_shape_or_size(self):
        for invalid in ([], (record(),), [record()] * (MAX_BATCH_RECORDS + 1)):
            with self.subTest(size=len(invalid)), self.assertRaisesRegex(ValueError, "invalid_fixture_batch"):
                evaluate_fixture_batch(invalid)

    def test_distinct_batch_preserves_private_defaults_and_never_credits_fixtures(self):
        records = [record(public_consent=True), record(fixture_id="FIXTURE-002")]
        prior = [dict(row) for row in records]
        results = evaluate_fixture_batch(records)
        self.assertEqual(records, prior)
        self.assertIsNotNone(results[0]["public_preview_fixture"])
        self.assertIsNone(results[1]["public_preview_fixture"])
        for result in results:
            self.assertNotIn("fixture_id", result)
            self.assertEqual(result["verified_human_minutes"], 0)
            self.assertEqual(result["verified_outcomes"], 0)
            self.assertFalse(result["credential_issued"])

    def test_no_live_record_minor_or_missing_record_opt_in(self):
        for change, error in [
            ({"synthetic": False}, "synthetic_only"),
            ({"adult": False}, "adult_only"),
            ({"record_consent": False, "public_consent": True}, "record_opt_in_required"),
        ]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                evaluate_fixture(record(**change))

    def test_ai_runtime_never_becomes_human_time(self):
        with self.assertRaisesRegex(ValueError, "human_time_requires_separate_attestation"):
            evaluate_fixture(record(human_minutes=60, human_time_basis="ai_runtime"))

    def test_reviewer_does_not_count_synthetic_time_or_outcome(self):
        result = evaluate_fixture(record(
            public_consent=True, human_minutes=30,
            human_time_basis="human_attestation_fixture",
            outcome="independent_public_evidence_fixture",
        ))
        self.assertEqual(result["human_minutes_fixture"], 30)
        self.assertEqual(result["verified_human_minutes"], 0)
        self.assertEqual(result["verified_outcomes"], 0)
        self.assertNotIn("human_minutes_fixture", result["public_preview_fixture"])

    def test_unsupported_real_world_outcome_rejected(self):
        for state in ("verified", "self_report", "sent_to_partner"):
            with self.subTest(state=state), self.assertRaisesRegex(ValueError, "unsupported_outcome"):
                evaluate_fixture(record(outcome=state))

    def test_revocation_and_correction_override_sharing(self):
        for flag in ("revoked", "correction_pending"):
            with self.subTest(flag=flag):
                r = evaluate_fixture(record(**{"public_consent": True, flag: True}))
                self.assertIsNone(r["public_preview_fixture"])

    def test_bad_types_and_private_extra_fields_are_rejected(self):
        for change, error in [
            ({"synthetic": 1}, "invalid_flag"),
            ({"human_minutes": True}, "invalid_minutes"),
            ({"raw_notes": "never accept free text"}, "unexpected_fields"),
            ({"fixture_id": "not a fixture"}, "invalid_fixture_id"),
        ]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                evaluate_fixture(record(**change))


if __name__ == "__main__":
    unittest.main()
