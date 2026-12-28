"""Private-content-free tests for the conservative node review triage CLI."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from triage_node_submission import triage, main


GOOD = {
    "submission_id": "11111111-1111-4111-8111-111111111111",
    "work_id": "22222222-2222-4222-8222-222222222222",
    "node_id": "33333333-3333-4333-8333-333333333333",
    "status": "quarantined",
    "result": {"finding": "page shows public guidance"},
    "evidence": [{"url": "https://www.cdc.gov/example", "observed_at": "2026-11-08T18:00:00Z"}],
    "uncertainty": "No human response observed",
}


class TriageTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(json.dumps(GOOD))

    def test_valid_never_autoaccepted(self):
        result = triage(self.data, trusted_risk_tier=0)
        self.assertEqual(result["status"], "human_review_required")
        self.assertFalse(result["accepted"])
        self.assertEqual(result["blockers"], [])
        self.assertIn("source_content_not_independently_verified", result["warnings"])

    def test_unknown_risk_requires_check(self):
        self.assertIn("risk_tier_not_verified", triage(self.data)["warnings"])

    def test_non_tier_zero_blocked(self):
        self.assertIn("outside_tier0_review_scope", triage(self.data, trusted_risk_tier=1)["blockers"])

    def test_not_quarantined_blocked(self):
        self.data["status"] = "accepted"
        self.assertIn("not_quarantined", triage(self.data)["blockers"])

    def test_wrong_identifier_blocked(self):
        self.data["work_id"] = "not-a-uuid"
        self.assertIn("missing_or_invalid_work_id", triage(self.data)["blockers"])

    def test_no_sources_warns(self):
        self.data["evidence"] = []
        result = triage(self.data)
        self.assertIn("no_source_urls", result["warnings"])

    def test_nonpublic_ip_blocked(self):
        self.data["evidence"] = [{"url": "http://127.0.0.1:5432/secret"}]
        self.assertIn("nonpublic_source_url", triage(self.data)["blockers"])

    def test_no_embedded_credentials(self):
        self.data["evidence"] = ["https://alice:secret@example.org/"]
        self.assertIn("credentials_in_source_url", triage(self.data)["blockers"])

    def test_query_secret_detected(self):
        self.data["evidence"] = ["https://example.org/page?token=thisisprivate"]
        self.assertIn("sensitive_query_in_source_url", triage(self.data)["blockers"])

    def test_invalid_scheme_rejected(self):
        self.data["evidence"] = ["file:///etc/passwd"]
        self.assertIn("invalid_source_url", triage(self.data)["blockers"])

    def test_browser_normalized_local_and_special_addresses_blocked(self):
        for url in (
            "http://localhost./private", "http://127.1/private",
            "http://2130706433/private", "http://0177.0.0.1/private",
            "http://0x7f000001/private", "http://localhost。/private",
            "http://１２７。０。０。１/private", "http://[::ffff:127.0.0.1]/private",
            "https://%6cocalhost/", "http://224.0.0.1/",
            "http://[ff02::1]/", "http://240.0.0.1/", "http://0.0.0.0/",
            "http://[::]/", "http://[fe80::1%25eth0]/",
        ):
            with self.subTest(url=url):
                self.data["evidence"] = [url]
                result = triage(self.data)
                self.assertIn("nonpublic_source_url", result["blockers"])
                self.assertFalse(result["accepted"])

    def test_malformed_authority_and_control_characters_blocked(self):
        for url in (
            "https://example.org:bad/path", "https://example.org:65536/path",
            "https://exa\nmple.org/path", "https://example.org:0/path",
        ):
            with self.subTest(url=url):
                self.data["evidence"] = [url]
                self.assertIn("invalid_source_url", triage(self.data)["blockers"])
        self.data["evidence"] = ["https://@example.org/"]
        self.assertIn("credentials_in_source_url", triage(self.data)["blockers"])

    def test_public_source_url_forms_preserved(self):
        for url in (
            "https://www.usa.gov/benefits", "https://www.cdc.gov/example",
            "https://www.example.org./foo", "https://www.例え.jp/",
            "https://8.8.8.8/", "https://example.org/?lang=es",
            "https://[2606:4700:4700::1111]/",
        ):
            with self.subTest(url=url):
                self.data["evidence"] = [url]
                self.assertEqual([], triage(self.data)["blockers"])

    def test_stdin_cli_blocks_ambiguous_private_url_without_echo(self):
        self.data["evidence"] = ["http://127.1/private"]
        capture = io.StringIO()
        with contextlib.redirect_stdout(capture), unittest.mock.patch("sys.stdin", io.StringIO(json.dumps(self.data))):
            self.assertEqual(main(["-","--trusted-risk-tier","0"]), 0)
        parsed = json.loads(capture.getvalue())
        self.assertIn("nonpublic_source_url", parsed["blockers"])
        self.assertFalse(parsed["accepted"])
        self.assertNotIn("127.1", capture.getvalue())

    def test_private_content_not_in_report(self):
        self.data["result"] = {"text": "node_token=very-private-token-value"}
        report = json.dumps(triage(self.data, trusted_risk_tier=0))
        self.assertNotIn("very-private-token-value", report)
        self.assertIn("possible_secret_in_submission", report)

    def test_structured_result_required(self):
        self.data["result"] = ""
        self.assertIn("missing_structured_result", triage(self.data)["blockers"])

    def test_uncertainty_missing_warns(self):
        self.data["uncertainty"] = ""
        self.assertIn("uncertainty_not_explained", triage(self.data)["warnings"])

    def test_email_warns_without_disclosing(self):
        self.data["result"]["email"] = "someone@example.org"
        result = triage(self.data)
        self.assertIn("possible_personal_data_review", result["warnings"])
        self.assertNotIn("someone@example.org", json.dumps(result))

    def test_bad_json_cli_fails_safely(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp, "invalid.json")
            path.write_text("{ definitely secret")
            capture = io.StringIO()
            with contextlib.redirect_stdout(capture):
                code = main([str(path)])
            self.assertEqual(code, 2)
            self.assertNotIn("definitely secret", capture.getvalue())

    def test_too_many_evidence_items_warns(self):
        self.data["evidence"] = ["https://example.org"] * 51
        self.assertIn("evidence_truncated_for_triage", triage(self.data)["warnings"])


    def test_trusted_tier_requires_exact_integer(self):
        for tier in (False, True, 0.0, "0"):
            with self.subTest(tier=tier):
                result = triage(self.data, trusted_risk_tier=tier)
                self.assertIn("outside_tier0_review_scope", result["blockers"])
                self.assertFalse(result["accepted"])

    def test_cli_rejects_ambiguous_json_without_echo(self):
        for raw in (
            '{"result":{"node_token":"private-example-token","node_token":"safe"}}',
            '{"result":{"nested":{"x":"private-example-token","x":1}}}',
            '{"result":{"number":NaN}}',
            '{"result":{"number":Infinity}}',
            '{"result":{"number":-Infinity}}',
            '{"result":{"number":1e9999}}',
            '{"result":{"number":-1e9999}}',
        ):
            with self.subTest(raw=raw):
                capture = io.StringIO()
                with contextlib.redirect_stdout(capture), unittest.mock.patch("sys.stdin", io.StringIO(raw)):
                    self.assertEqual(main(["-", "--trusted-risk-tier", "0"]), 2)
                self.assertEqual(json.loads(capture.getvalue()), {
                    "status": "human_review_required", "accepted": False,
                    "blockers": ["input_unavailable_or_invalid_json"], "warnings": [],
                })
                self.assertNotIn("private-example-token", capture.getvalue())

    def test_cli_preserves_finite_json_numbers(self):
        self.data["result"]["metrics"] = [0, -2, 1.25, -0.5, 1e-6]
        capture = io.StringIO()
        with contextlib.redirect_stdout(capture), unittest.mock.patch("sys.stdin", io.StringIO(json.dumps(self.data))):
            self.assertEqual(main(["-", "--trusted-risk-tier", "0"]), 0)
        report = json.loads(capture.getvalue())
        self.assertEqual(report["blockers"], [])
        self.assertFalse(report["accepted"])


if __name__ == "__main__":
    unittest.main()
