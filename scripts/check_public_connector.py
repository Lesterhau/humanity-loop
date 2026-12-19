"""One-shot public Humanity Loop connector check; never calls contributor tools."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
from urllib.request import Request, build_opener, HTTPRedirectHandler

ORIGIN = "https://humanity-loop.vercel.app"
PATHS = {"canonical": "/api/mcp", "read-only": "/api/mcp-readonly"}
SNAPSHOT_SOURCE = "https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md"
MAX_BODY = 256 * 1024

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def ensure(condition, reason):
    if not condition:
        raise ValueError(reason)

def check_listing(info, mode):
    tools = info.get("tools")
    ensure(isinstance(tools, list) and not info.get("nextCursor"), "tool list incomplete")
    names = [t.get("name") for t in tools if isinstance(t, dict)]
    if mode == "read-only":
        ensure(len(tools) == 1 and names == ["get_protocol"],
               "read-only route exposes unexpected tools; no tool called")
    else:
        ensure(names.count("get_protocol") == 1, "public protocol tool missing or duplicated")
    return len(tools)

def check_snapshot(snapshot, expected, mode):
    ensure(isinstance(snapshot, dict) and isinstance(snapshot.get("content"), str),
           "unexpected protocol record")
    if mode == "read-only":
        blob = hashlib.sha1(f"blob {len(expected)}\0".encode() + expected).hexdigest()
        ensure(snapshot.get("snapshot") is True and snapshot.get("source") == SNAPSHOT_SOURCE
               and snapshot.get("sourceBlob") == blob, "missing or wrong dated snapshot provenance")
        checked = snapshot.get("checkedOn")
        ensure(isinstance(checked, str) and datetime.strptime(checked, "%Y-%m-%d").date() <= datetime.now(timezone.utc).date(),
               "missing or invalid as-of date")
    else:
        ensure(snapshot.get("source") == "PROTOCOL.md", "unexpected canonical protocol source")
    content = snapshot["content"].encode("utf-8")
    ensure(content == expected, "public protocol differs from supplied reference")
    return content

def probe(expected, mode="canonical"):
    url = ORIGIN + PATHS[mode]
    opener = build_opener(NoRedirect())
    version = session = None

    def rpc(method, params, message_id=None):
        nonlocal session
        request = {"jsonrpc": "2.0", "method": method, "params": params}
        if message_id is not None:
            request["id"] = message_id
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if version:
            headers["MCP-Protocol-Version"] = version
        if session:
            headers["Mcp-Session-Id"] = session
        with opener.open(Request(url, json.dumps(request).encode(), headers, method="POST"), timeout=12) as response:
            session = response.headers.get("Mcp-Session-Id", session)
            media = response.headers.get_content_type()
            raw = response.read(MAX_BODY + 1)
        ensure(len(raw) <= MAX_BODY, "oversized response")
        if message_id is None:
            ensure(not raw.strip(), "unexpected notification response")
            return None
        if media == "text/event-stream":
            messages = []
            for frame in raw.decode().replace("\r\n", "\n").split("\n\n"):
                data = "\n".join(line[5:].lstrip(" ") for line in frame.split("\n") if line.startswith("data:"))
                if data:
                    val = json.loads(data)
                    if isinstance(val, dict) and val.get("id") == message_id:
                        messages.append(val)
            ensure(len(messages) == 1, "missing or duplicate MCP response")
            reply = messages[0]
        else:
            ensure(media == "application/json", "unexpected response type")
            reply = json.loads(raw)
        ensure(isinstance(reply, dict) and reply.get("id") == message_id and
               reply.get("jsonrpc") == "2.0" and "error" not in reply and
               isinstance(reply.get("result"), dict), "invalid MCP response")
        return reply["result"]

    version = rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                  "clientInfo": {"name": "humanity-loop-public-read-check", "version": "1.0"}}, 1).get("protocolVersion")
    ensure(version in {"2025-11-25", "2025-06-18", "2025-03-26"}, "unrecognized MCP version")
    rpc("notifications/initialized", {})
    count = check_listing(rpc("tools/list", {}, 2), mode)
    result = rpc("tools/call", {"name": "get_protocol", "arguments": {}}, 3)
    ensure(not result.get("isError"), "public protocol tool reported an error")
    items = result.get("content")
    ensure(isinstance(items, list) and len(items) == 1 and isinstance(items[0], dict)
           and items[0].get("type") == "text" and isinstance(items[0].get("text"), str), "unexpected tool result")
    content = check_snapshot(json.loads(items[0]["text"]), expected, mode)
    return {"checked_at_utc": datetime.now(timezone.utc).isoformat(), "endpoint": url,
            "protocol_version": version, "tool_count": count, "mode": mode,
            "public_protocol_sha256": hashlib.sha256(content).hexdigest(),
            "scope": "one public read; not an app, schedule, or contributor readiness check"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public_protocol", type=Path, help="Independently retrieved public PROTOCOL.md")
    parser.add_argument("--mode", choices=PATHS, default="canonical")
    args = parser.parse_args()
    try:
        expected = args.public_protocol.read_bytes()
        ensure(0 < len(expected) <= MAX_BODY, "invalid public reference size")
        print(json.dumps(probe(expected, args.mode), indent=2))
    except (OSError, ValueError) as e:
        print(f"HOLD: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
