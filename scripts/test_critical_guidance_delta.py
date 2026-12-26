#!/usr/bin/env python3

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from critical_guidance_delta import SOURCES, comparable_text, diff_excerpt, normalize_html, run


class CriticalGuidanceDeltaTests(unittest.TestCase):
    def test_normalize_html_excludes_nonvisible_script_content(self):
        html = "<html><script>bad()</script><body><h1>FDA Safety</h1><p>Visible.</p></body></html>"
        self.assertEqual(normalize_html(html), "FDA Safety\nVisible.")

    def test_diff_excerpt_retains_added_and_removed_lines(self):
        diff = diff_excerpt("old warning\nkeep", "new warning\nkeep")
        self.assertIn("- old warning", diff)
        self.assertIn("+ new warning", diff)

    def test_diff_excerpt_explains_reordered_lines(self):
        diff = diff_excerpt("heading\nEurope\nEastern Mediterranean", "heading\nEastern Mediterranean\nEurope")
        self.assertIn("first positional difference at line 2", diff)
        self.assertIn("- Europe\n+ Eastern Mediterranean", diff)

    def test_diff_excerpt_explains_repeated_lines_at_end(self):
        diff = diff_excerpt("heading\nitem", "heading\nitem\nitem")
        self.assertIn("first positional difference at line 3", diff)
        self.assertIn("- (end of page)\n+ item", diff)

    def test_run_keeps_a_reordered_receipt_unreviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("critical_guidance_delta.fetch_text", return_value="heading\nA\nB"):
                run(root)

            def updated(url):
                return "heading\nB\nA" if url == SOURCES[0]["url"] else "heading\nA\nB"

            with patch("critical_guidance_delta.fetch_text", side_effect=updated):
                receipt = run(root)
        self.assertEqual(receipt["changesDetected"], 1)
        event = receipt["changes"][0]
        self.assertIn("- A\n+ B", event["evidenceDiff"])
        self.assertEqual(event["materiality"], "unreviewed")
        self.assertIsNone(event["medicalAdvice"])

    def test_comparable_text_ignores_only_standalone_who_headers(self):
        old = "Alert 3/2026\nProduct name, lot number, and date"
        new = "World Health Organization\n" + old + "\nWorld Health Organization"
        self.assertEqual(comparable_text("who-medical-alerts", old),
                         comparable_text("who-medical-alerts", new))
        self.assertNotEqual(comparable_text("fda-drug-safety", old),
                            comparable_text("fda-drug-safety", new))
        self.assertNotEqual(comparable_text("who-medical-alerts", old),
                            comparable_text("who-medical-alerts", old + "\nNew affected lot"))

    def test_who_header_only_change_emits_no_alert_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("critical_guidance_delta.fetch_text", return_value="Alert 3/2026\nProduct A"):
                run(root)

            def updated(url):
                if url == SOURCES[0]["url"]:
                    return "World Health Organization\nAlert 3/2026\nProduct A\nWorld Health Organization"
                return "Alert 3/2026\nProduct A"

            with patch("critical_guidance_delta.fetch_text", side_effect=updated):
                result = run(root)
            self.assertEqual(result["changesDetected"], 0)
            self.assertEqual(result["failuresCount"], 0)
            self.assertEqual(result["sourcesChecked"], len(SOURCES))

    def test_who_new_alert_survives_header_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("critical_guidance_delta.fetch_text", return_value="Alert 3/2026\nProduct A"):
                run(root)

            def updated(url):
                if url == SOURCES[0]["url"]:
                    return "World Health Organization\nAlert 3/2026\nProduct A\nNew alert 4/2026: Product B"
                return "Alert 3/2026\nProduct A"

            with patch("critical_guidance_delta.fetch_text", side_effect=updated):
                result = run(root)
            self.assertEqual(result["changesDetected"], 1)
            self.assertEqual(result["changes"][0]["sourceKey"], "who-medical-alerts")
            self.assertIn("New alert 4/2026: Product B", result["changes"][0]["evidenceDiff"])
            self.assertEqual(result["changes"][0]["materiality"], "unreviewed")
            self.assertIsNone(result["changes"][0]["medicalAdvice"])

    def test_first_run_creates_baselines(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("critical_guidance_delta.fetch_text", return_value="baseline"):
                result = run(Path(tmp))
            self.assertEqual(result["baselinesCreated"], len(SOURCES))
            self.assertEqual(result["sourcesChecked"], len(SOURCES))
            self.assertEqual(result["changesDetected"], 0)

    def test_snapshot_save_failure_is_not_a_completed_check_or_change(self):
        for prior in (None, {"fingerprint": "previous", "normalizedText": "old fixture"}):
            with self.subTest(prior=prior), tempfile.TemporaryDirectory() as tmp:
                with (
                    patch("critical_guidance_delta.SOURCES", SOURCES[:1]),
                    patch("critical_guidance_delta.fetch_text", return_value="new fixture"),
                    patch("critical_guidance_delta.load_snapshot", return_value=prior),
                    patch("critical_guidance_delta.save_snapshot", side_effect=OSError("fixture write failed")),
                ):
                    receipt = run(Path(tmp))
                self.assertEqual(receipt["sourcesConfigured"], 1)
                self.assertEqual(receipt["sourcesChecked"], 0)
                self.assertEqual(receipt["baselinesCreated"], 0)
                self.assertEqual(receipt["changesDetected"], 0)
                self.assertEqual(receipt["failuresCount"], 1)
                self.assertEqual(receipt["failures"][0]["sourceKey"], SOURCES[0]["key"])

    def test_who_index_shell_preserves_last_good_snapshot(self):
        who = SOURCES[0]
        old = "Full List of WHO Medical Product Alerts\n2026\nMedical Product Alert N°1/2026: Fictional product"
        empty = "Full List of WHO Medical Product Alerts\n2026\n2025\n2024"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("critical_guidance_delta.SOURCES", [who]):
                with patch("critical_guidance_delta.fetch_text", return_value=old):
                    run(root)
                snapshot = root / "snapshots" / "who-medical-alerts.json"
                before = snapshot.read_bytes()
                with patch("critical_guidance_delta.fetch_text", return_value=empty):
                    receipt = run(root)
                self.assertEqual(snapshot.read_bytes(), before)
                self.assertEqual(receipt["sourcesChecked"], 0)
                self.assertEqual(receipt["failuresCount"], 1)
                self.assertEqual(receipt["changesDetected"], 0)
                with patch("critical_guidance_delta.fetch_text", return_value=old):
                    recovered = run(root)
                self.assertEqual(recovered["sourcesChecked"], 1)
                self.assertEqual(recovered["changesDetected"], 0)

    def test_who_index_shell_cannot_create_initial_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with (
                patch("critical_guidance_delta.SOURCES", SOURCES[:1]),
                patch("critical_guidance_delta.fetch_text", return_value="Full List of WHO Medical Product Alerts\n2026"),
            ):
                result = run(root)
            self.assertEqual(result["baselinesCreated"], 0)
            self.assertEqual(result["sourcesChecked"], 0)
            self.assertEqual(result["failuresCount"], 1)
            self.assertFalse((root / "snapshots" / "who-medical-alerts.json").exists())

    def test_who_new_title_not_a_coverage_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("critical_guidance_delta.SOURCES", SOURCES[:1]):
                old = "Full List of WHO Medical Product Alerts\n2026\nMedical Product Alert N°1/2026: Fictional product"
                with patch("critical_guidance_delta.fetch_text", return_value=old):
                    run(root)
                with patch("critical_guidance_delta.fetch_text", return_value=old + "\nWHO Information Notice for IVD Users 2026/01"):
                    result = run(root)
            self.assertEqual(result["failuresCount"], 0)
            self.assertEqual(result["sourcesChecked"], 1)
            self.assertEqual(result["changesDetected"], 1)
            self.assertIsNone(result["changes"][0]["medicalAdvice"])

    def test_change_is_unreviewed_not_medical_advice(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("critical_guidance_delta.fetch_text", return_value="old"):
                run(root)

            count = {"n": 0}
            def changed(url):
                count["n"] += 1
                return "new" if count["n"] == 1 else "old"

            with patch("critical_guidance_delta.fetch_text", side_effect=changed):
                result = run(root)

            event = result["changes"][0]
            self.assertEqual(event["materiality"], "unreviewed")
            self.assertEqual(event["verificationStatus"], "needs-independent-source-review")
            self.assertIsNone(event["medicalAdvice"])


if __name__ == "__main__":
    unittest.main()
