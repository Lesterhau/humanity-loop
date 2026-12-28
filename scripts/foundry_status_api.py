#!/usr/bin/env python3
"""Tiny read-only status API for a serialized Foundry control-plane snapshot."""

from __future__ import annotations

import argparse
import json
import ipaddress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


SNAPSHOT_FIELDS = frozenset({
    "active_agents", "current_tasks", "recent_outcomes", "failures", "usage", "events",
})


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate snapshot field")
        result[key] = value
    return result


def _loopback_host(value):
    try:
        address = ipaddress.IPv4Address(value)
    except ValueError:
        raise argparse.ArgumentTypeError("status host must be a literal IPv4 loopback address") from None
    if not address.is_loopback:
        raise argparse.ArgumentTypeError("status host must be a literal IPv4 loopback address")
    return str(address)


def snapshot_body(path: Path) -> bytes:
    """Serialize the existing reference snapshot shape, never fabricated counts."""
    payload = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    if not isinstance(payload, dict) or set(payload) != SNAPSHOT_FIELDS:
        raise ValueError("invalid snapshot fields")
    if any(not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows)
           for rows in payload.values()):
        raise ValueError("invalid snapshot collections")
    # Refuse JSON-incompatible nonfinite numbers rather than serve a broken body.
    return json.dumps(payload, allow_nan=False).encode()


class StatusHandler(BaseHTTPRequestHandler):
    state_path: Path

    def do_GET(self):
        if self.path not in {"/", "/status", "/health"}:
            self.send_response(404)
            self.end_headers()
            return
        status = 200
        if self.path == "/health":
            # Process liveness only; this does not attest to snapshot availability.
            body = json.dumps({"ok": True}).encode()
        else:
            try:
                body = snapshot_body(self.state_path)
            except (OSError, ValueError):
                # Do not expose local paths, parse details, or invented empty counts.
                status = 503
                body = json.dumps({"ok": False, "error": "snapshot_unavailable"}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", default="runtime/foundry-control-plane/state.json")
    parser.add_argument("--host", type=_loopback_host, default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    StatusHandler.state_path = Path(args.state)
    ThreadingHTTPServer((args.host, args.port), StatusHandler).serve_forever()


if __name__ == "__main__":
    main()
