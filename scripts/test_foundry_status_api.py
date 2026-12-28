import io
import contextlib
import json
import unittest
from unittest.mock import Mock, patch

from foundry_control_plane import FoundryControlPlane
from foundry_status_api import StatusHandler, main

class FoundryStatusAPITests(unittest.TestCase):
    @staticmethod
    def request(path, data=None, error=None):
        # Exercise the actual handler without binding a socket or starting a server.
        handler = object.__new__(StatusHandler)
        handler.path = path
        handler.state_path = Mock()
        handler.state_path.read_text.return_value = data
        if error is not None:
            handler.state_path.read_text.side_effect = error
        handler.send_response = Mock()
        handler.send_header = Mock()
        handler.end_headers = Mock()
        handler.wfile = io.BytesIO()
        handler.do_GET()
        return handler

    def assert_json(self, handler, status, expected):
        handler.send_response.assert_called_once_with(status)
        body = handler.wfile.getvalue()
        self.assertEqual(json.loads(body), expected)
        handler.send_header.assert_any_call("Content-Type", "application/json")
        handler.send_header.assert_any_call("Cache-Control", "no-store")
        handler.send_header.assert_any_call("Content-Length", str(len(body)))

    def test_actual_empty_snapshot_is_distinct_from_missing(self):
        empty = FoundryControlPlane().snapshot()
        for path in ("/", "/status"):
            with self.subTest(path=path):
                handler = self.request(path, json.dumps(empty))
                self.assert_json(handler, 200, empty)
                handler = self.request(path, error=FileNotFoundError("private state filename"))
                self.assert_json(handler, 503, {"ok": False, "error": "snapshot_unavailable"})

    def test_valid_nonempty_snapshot_is_returned_without_rewriting(self):
        plane = FoundryControlPlane()
        plane.register_root(role="test", mission="test", tools=set(), permissions=set(),
                            max_depth=0, max_children=0, compute_budget=0)
        snapshot = json.loads(json.dumps(plane.snapshot(), default=str))
        self.assertTrue(snapshot["active_agents"])
        self.assert_json(self.request("/status", json.dumps(snapshot)), 200, snapshot)

    def test_malformed_and_unreadable_snapshot_unavailable(self):
        empty = FoundryControlPlane().snapshot()
        for data in ("", "{", "null", "[]", "{}", json.dumps(dict(empty, usage=False)),
                     json.dumps(dict(empty, events=[None])),
                     json.dumps(dict(empty, usage=[{"cost_usd": float("nan")}]))):
            with self.subTest(data=data):
                self.assert_json(self.request("/status", data), 503,
                                 {"ok": False, "error": "snapshot_unavailable"})
        for error in (PermissionError("private filename"), IsADirectoryError("private directory"),
                      UnicodeDecodeError("utf-8", b"\\xff", 0, 1, "invalid")):
            with self.subTest(error=error):
                self.assert_json(self.request("/status", error=error), 503,
                                 {"ok": False, "error": "snapshot_unavailable"})

    def test_health_liveness_does_not_read_state(self):
        handler = self.request("/health", error=FileNotFoundError())
        self.assert_json(handler, 200, {"ok": True})
        handler.state_path.read_text.assert_not_called()

    def test_unknown_route_404_without_reading_state(self):
        handler = self.request("/other", error=FileNotFoundError())
        handler.send_response.assert_called_once_with(404)
        handler.state_path.read_text.assert_not_called()
        self.assertEqual(handler.wfile.getvalue(), b"")


    def test_duplicate_snapshot_fields_rejected_before_shape_check(self):
        empty = json.dumps(FoundryControlPlane().snapshot())
        for data in (
            empty[:-1] + ', "active_agents": []}',
            empty.replace('"events": []', '"events": [{"detail": 1, "detail": 2}]'),
        ):
            with self.subTest(data=data):
                self.assert_json(self.request("/status", data), 503,
                                 {"ok": False, "error": "snapshot_unavailable"})

    def test_unauthenticated_cli_rejects_nonloopback_before_server(self):
        for host in ("0.0.0.0", "192.0.2.10", "localhost", "::1",
                     "127.1", "2130706433", "example.org"):
            with self.subTest(host=host):
                with patch("sys.argv", ["foundry_status_api.py", "--host", host]), \
                        patch("foundry_status_api.ThreadingHTTPServer") as server, \
                        contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        main()
                    self.assertEqual(error.exception.code, 2)
                    server.assert_not_called()

    def test_cli_preserves_default_and_literal_ipv4_loopback(self):
        for args, host in (([], "127.0.0.1"), (["--host", "127.2.3.4"], "127.2.3.4")):
            with self.subTest(host=host):
                with patch("sys.argv", ["foundry_status_api.py"] + args), \
                        patch("foundry_status_api.ThreadingHTTPServer") as server:
                    main()
                    server.assert_called_once_with((host, 8787), StatusHandler)
                    server.return_value.serve_forever.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
