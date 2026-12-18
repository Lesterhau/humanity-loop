"""Offline checkpoint custody tests; no live credentials, refs, or services."""
import json
import multiprocessing
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import verify_receipt_checkpoint as checkpoint


def fake_verify(repo, anchors, prior, candidate):
    if prior is not None and candidate < prior["head"]:
        raise checkpoint.cap.Hold("stale")
    return {"head": candidate}


class PromotionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "checkpoint.json"

    def call(self, candidate, **kwargs):
        with patch.object(checkpoint, "verify", fake_verify):
            return checkpoint.promote(None, None, candidate, self.path, **kwargs)

    def test_explicit_bootstrap_only_and_never_replace_existing(self):
        with self.assertRaisesRegex(checkpoint.cap.Hold, "bootstrap"):
            self.call(0)
        self.call(0, initialize=True)
        with self.assertRaisesRegex(checkpoint.cap.Hold, "already_initialized"):
            self.call(1, initialize=True)
        self.assertEqual(json.loads(self.path.read_bytes()), {"head": 0})

    def test_corrupt_or_null_does_not_reinitialize(self):
        for payload in ("{broken", "null"):
            self.path.write_text(payload)
            with self.assertRaises(ValueError):
                self.call(2)
            self.assertEqual(self.path.read_text(), payload)

    def test_failed_atomic_replacement_leaves_old_bytes(self):
        self.call(0, initialize=True)
        old = self.path.read_bytes()
        with patch.object(checkpoint.os, "replace", side_effect=OSError("injected failure")):
            with self.assertRaises(OSError):
                self.call(1)
        self.assertEqual(self.path.read_bytes(), old)
        self.assertEqual(sorted(p.name for p in self.path.parent.iterdir()),
                         ["checkpoint.json", "checkpoint.json.lock"])

    def test_same_head_does_not_replace_checkpoint(self):
        self.call(0, initialize=True)
        before = self.path.stat().st_ino
        self.call(0)
        self.assertEqual(self.path.stat().st_ino, before)

    def test_not_shared_with_receipt_writer(self):
        self.path.parent.chmod(0o770)
        with self.assertRaisesRegex(checkpoint.cap.Hold, "must_be_private"):
            self.call(0, initialize=True)

    def test_two_processes_cannot_overwrite_newer_checkpoint_with_stale_candidate(self):
        self.call(0, initialize=True)
        ctx = multiprocessing.get_context("fork")
        verifying, finish, lock_attempted = (ctx.Event() for _ in range(3))
        results = ctx.Queue()

        def runner(candidate):
            import fcntl
            old_lock = fcntl.flock
            def wrapped_lock(fd, flags):
                if candidate == 1:
                    lock_attempted.set()
                return old_lock(fd, flags)
            def check(repo, anchors, prior, chosen):
                if chosen == 2:
                    verifying.set()
                    if not finish.wait(6):
                        raise RuntimeError("test release missing")
                return fake_verify(repo, anchors, prior, chosen)
            try:
                with patch.object(fcntl, "flock", wrapped_lock), patch.object(checkpoint, "verify", check):
                    checkpoint.promote(None, None, candidate, self.path)
                results.put((candidate, "OK"))
            except checkpoint.cap.Hold:
                results.put((candidate, "HOLD"))

        newer, older = ctx.Process(target=runner, args=(2,)), ctx.Process(target=runner, args=(1,))
        newer.start()
        try:
            self.assertTrue(verifying.wait(6))
            older.start()
            self.assertTrue(lock_attempted.wait(6))
            finish.set()
            self.assertEqual(set((results.get(timeout=6), results.get(timeout=6))),
                             {(2, "OK"), (1, "HOLD")})
            self.assertEqual(json.loads(self.path.read_bytes()), {"head": 2})
        finally:
            finish.set()
            for process in (newer, older):
                if process.pid is not None:
                    process.join(6)
                    if process.is_alive():
                        process.terminate()
                        process.join()


if __name__ == "__main__":
    unittest.main()
