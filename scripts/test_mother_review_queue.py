"""Synthetic, no-network tests for the maintained private MOTHER review tool."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mother_review_queue as review

LEDGER = "## WIN-901 — Fictional A\nOther content.\n## WIN-902 — Fictional B\n".encode()


def row(win="WIN-901", title="Fictional A", post="Synthetic note.\nhttps://example.org/source"):
    return {
        "win": win,
        "case": title,
        "text": post,
        "reviewer_note": "Fictional attribution caveat; no publication approved.",
        "status": review.DRAFT,
        "ledger_blob": review.git_blob(LEDGER),
        "text_sha256": hashlib.sha256(post.encode()).hexdigest(),
    }


class MotherReviewTests(unittest.TestCase):
    def check(self, rows=None, source=LEDGER, pin=None):
        return review.review_rows(source, pin if pin is not None else review.git_blob(LEDGER),
                                  rows if rows is not None else [row()])

    def test_preserve_exact_rows_without_approval(self):
        rows = [row(), row("WIN-902", "Fictional B")]
        actual = self.check(rows)
        self.assertEqual(actual, rows)
        self.assertIsNot(actual[0], rows[0])
        self.assertTrue(all(r["status"] == review.DRAFT for r in actual))
        self.assertTrue(all("approved" not in r for r in actual))

    def test_changed_ledger_and_wrong_expected_pin_hold(self):
        for source, expected in [(LEDGER + b"changed", review.git_blob(LEDGER)),
                                 (LEDGER, "0" * 40)]:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    self.check(source=source, pin=expected)

    def test_metadata_cannot_be_repinned_without_reviewer_pin(self):
        updated = LEDGER + b"changed"
        candidate = row()
        candidate["ledger_blob"] = review.git_blob(updated)
        with self.assertRaises(ValueError):
            self.check([candidate], source=updated)

    def test_duplicate_and_unknown_cases_rejected(self):
        for rows in [[row(), row()], [row("WIN-999")], []]:
            with self.subTest(rows=rows):
                with self.assertRaises(ValueError):
                    self.check(rows)

    def test_duplicate_ledger_headings_rejected(self):
        updated = LEDGER + b"## WIN-901 \xe2\x80\x94 New title\n"
        candidate = row()
        candidate["ledger_blob"] = review.git_blob(updated)
        with self.assertRaises(ValueError):
            self.check([candidate], source=updated, pin=review.git_blob(updated))

    def test_changed_title_status_row_shape_or_digest_hold(self):
        for key, value in [
            ("case", "Different title"),
            ("status", "approved"),
            ("ledger_blob", "0" * 40),
            ("text_sha256", "0" * 64),
            ("reviewer_note", ""),
            ("source", "unrecognized extra field"),
        ]:
            candidate = row()
            candidate[key] = value
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    self.check([candidate])

    def test_changed_text_cannot_keep_old_hash(self):
        candidate = row()
        candidate["text"] = "Changed.\nhttps://example.org/source"
        with self.assertRaises(ValueError):
            self.check([candidate])

    def test_draft_bundle_pin_independent_of_internal_hash(self):
        original = json.dumps([row()]).encode()
        expected = hashlib.sha256(original).hexdigest()
        changed = json.dumps([row(post="Changed.\nhttps://example.org/source")]).encode()
        self.assertEqual(review.parse_pinned_drafts(original, expected), [row()])
        with self.assertRaises(ValueError):
            review.parse_pinned_drafts(changed, expected)

    def test_duplicate_json_keys_rejected_even_with_matching_pin(self):
        raw = b'[{"win":"WIN-901","win":"WIN-902"}]'
        with self.assertRaises(ValueError):
            review.parse_pinned_drafts(raw, hashlib.sha256(raw).hexdigest())

    def test_reject_nonconservative_draft_text_and_unsafe_links(self):
        for post in [
            "A" * 281 + "\nhttps://example.org/source",
            "Umlaut \u00f6.\nhttps://example.org/source",
            "Control\x00.\nhttps://example.org/source",
            "Two\nlines\nhttps://example.org/source",
            "\nhttps://example.org/source",
            "A.\njavascript:alert(1)",
            "A.\nfile:///tmp/file",
            "A.\nhttps://user:password@example.org/source",
            "A.\nhttps://example.org/source?token=secret",
            "A.\nhttps://example.org/source#private",
            "A.\nhttps://127.0.0.1/source",
            "A.\nhttps://127.0.0.1./source",
            "A.\nhttps://0x7f.0.0.1/source",
            "A.\nhttps://example.local/source",
            "A.\nhttps://example.org:444/source",
            "A.\nhttps://example.org/a\\b",
        ]:
            with self.subTest(post=post):
                with self.assertRaises(ValueError):
                    self.check([row(post=post)])

    def test_render_escapes_entire_review_data_and_has_no_publisher(self):
        candidate = row(post="<script>alert(1)</script>\nhttps://example.org/source")
        candidate["reviewer_note"] = "<img src=x onerror=alert(1)>"
        page = review.render(self.check([candidate]))
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("&lt;img", page)
        self.assertNotIn("<script>", page)
        self.assertNotIn("<img", page)
        self.assertIn('href="https://example.org/source"', page)
        self.assertIn("not approved or scheduled", page)
        self.assertIn("live sources and claim accuracy were not", page)
        self.assertIn("This page cannot post.", page)
        self.assertNotIn("<form", page)

    def test_render_rejects_active_url_even_when_called_directly(self):
        with self.assertRaises(ValueError):
            review.render([row(post="A.\njavascript:alert(1)")])

    def test_cli_default_writes_nothing_and_discloses_no_draft_text(self):
        raw = json.dumps([row()]).encode()
        capture = io.StringIO()
        with mock.patch.object(Path, "read_bytes", side_effect=[LEDGER, raw]), \
             mock.patch.object(review, "write_review") as write, \
             contextlib.redirect_stdout(capture):
            code = review.main(["ledger.md", "private.json",
                                "--expected-ledger-blob", review.git_blob(LEDGER),
                                "--expected-drafts-sha256", hashlib.sha256(raw).hexdigest()])
        self.assertEqual(code, 0)
        write.assert_not_called()
        self.assertNotIn("Synthetic note.", capture.getvalue())
        self.assertIn("No approval or publishing occurred.", capture.getvalue())

    def test_cli_errors_do_not_expose_private_json(self):
        raw = b'PRIVATE_SECRET invalid JSON'
        capture = io.StringIO()
        with mock.patch.object(Path, "read_bytes", side_effect=[LEDGER, raw]), \
             mock.patch.object(review, "write_review") as write, \
             contextlib.redirect_stdout(capture):
            code = review.main(["ledger.md", "private.json",
                                "--expected-ledger-blob", review.git_blob(LEDGER),
                                "--expected-drafts-sha256", hashlib.sha256(raw).hexdigest()])
        self.assertEqual(code, 1)
        write.assert_not_called()
        self.assertNotIn("PRIVATE_SECRET", capture.getvalue())

    def test_cli_refuses_private_output_in_git(self):
        raw = json.dumps([row()]).encode()
        capture = io.StringIO()
        with mock.patch.object(Path, "read_bytes", side_effect=[LEDGER, raw]), \
             mock.patch.object(Path, "resolve", return_value=Path("/fictional/repo/out")), \
             mock.patch.object(Path, "exists", return_value=True), \
             mock.patch.object(review, "write_review") as write, \
             contextlib.redirect_stdout(capture):
            code = review.main(["ledger.md", "private.json",
                                "--expected-ledger-blob", review.git_blob(LEDGER),
                                "--expected-drafts-sha256", hashlib.sha256(raw).hexdigest(),
                                "--output-dir", "/fictional/repo/out"])
        self.assertEqual(code, 1)
        write.assert_not_called()

    def test_write_review_requests_private_modes_and_no_overwrite(self):
        out = Path("/fictional/private/output")
        with mock.patch.object(Path, "mkdir") as mkdir, \
             mock.patch.object(review.os, "open", side_effect=[10, 11]) as opener, \
             mock.patch.object(review.os, "fdopen", side_effect=[mock.mock_open()(), mock.mock_open()()]):
            review.write_review(out, self.check())
        mkdir.assert_called_once_with(mode=0o700, exist_ok=False)
        flags = review.os.O_WRONLY | review.os.O_CREAT | review.os.O_EXCL
        self.assertEqual(opener.call_args_list, [
            mock.call(out / "mother-drafts.json", flags, 0o600),
            mock.call(out / "review.html", flags, 0o600),
        ])


if __name__ == "__main__":
    unittest.main()
