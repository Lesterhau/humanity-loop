import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import prepare_public_host_rehearsal as rehearsal

REPO = Path(__file__).resolve().parents[1]


class IsolationTest(unittest.TestCase):
    def test_production_paths_are_not_copied(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "site"
            rehearsal.prepare(REPO, out)
            actual = {str(f.relative_to(out)) for f in out.rglob("*") if f.is_file()}
            self.assertEqual(actual, set(rehearsal.FILES) | {
                "app/api/mcp-readonly/route.ts", "wrangler.jsonc", "next.config.mjs", "open-next.config.ts", "rehearsal-entry.mjs",
            })
            config = (out / "wrangler.jsonc").read_text()
            self.assertIn('"workers_dev": false', config)
            self.assertIn('"preview_urls": false', config)
            self.assertIn('"main": "rehearsal-entry.mjs"', config)
            source = "\n".join(f.read_text() for f in (out / "app").rglob("*") if f.is_file())
            for forbidden in ("supabase.co", "buy.stripe.com", "humanity-loop.vercel.app", "/api/v1"):
                self.assertNotIn(forbidden, source)
            self.assertIn('id="rehearsal-scope"', source)
            self.assertEqual(source.count('server.registerTool('), 1)
            self.assertIn('server.registerTool("get_protocol"', source)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "site"
            out.mkdir()
            marker = out / "marker"
            marker.write_text("preserve")
            with self.assertRaises(FileExistsError):
                rehearsal.prepare(REPO, out)
            self.assertEqual(marker.read_text(), "preserve")

    def test_wrong_source_blob_fails_closed(self):
        with patch.object(subprocess, "check_output", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "unexpected source bytes"):
                rehearsal.git_bytes(REPO, "example", "0" * 40)

    def test_unknown_payment_markup_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            rehearsal.stage_page("app/page.tsx", b"changed")


if __name__ == "__main__":
    unittest.main()
