#!/usr/bin/env python3
"""Assemble a local-only public surface for the existing OpenNext hosting rehearsal."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess

SITE_REF = "42f335c0a4843f4178578f7a5d9e187eaa4b5c53"
TOOL_REF = "a623a01e1ec0438d2ff9888113ec91645d9e387b"
FILES = {
    "package.json": "47a0cdc0520e8932598c15694184b5f620511d3f",
    "package-lock.json": "2c0b5a2df6b12d1dc6a28f247bda5419fc612ae3",
    "tsconfig.json": "2ad71fb07021576b00a5ebc6b580bbc2b24a71db",
    "app/layout.tsx": "ca6d8e51fd8ca9ec3a13331b9fd47bd13df4c86c",
    "app/page.tsx": "df89cd1603a59bad3627f0486e7916dbd6036d86",
    "app/page.module.css": "d969c3108ad458993c2c59aa222bb59e26a4d733",
    "app/about/page.tsx": "9fedb9a10885d968afabbceadea1f0598ee383f4",
    "app/passport/page.tsx": "176504b1a5dd5481c1038e611e41dff104efed66",
}
TOOL_BLOB = "25083d59761c30aed70284dd5a81ebc2a0a96381"
PROTOCOL_BLOB = "08697c90785bd3b85139c776a533bc66d3921cc5"
CONFIG = """export default {
  async headers() {
    return [{ source: '/:path*', headers: [
      { key: 'Content-Security-Policy', value: "connect-src 'self'; form-action 'none'; img-src 'self' data:; font-src 'self'; frame-src 'none'; object-src 'none'" },
      { key: 'X-Robots-Tag', value: 'noindex, nofollow' }
    ] }];
  }
};
"""
WORKER_CONFIG = """{
  "name": "humanity-loop-local-rehearsal",
  "main": "rehearsal-entry.mjs",
  "compatibility_date": "2026-12-01",
  "compatibility_flags": ["nodejs_compat"],
  "workers_dev": false,
  "preview_urls": false,
  "assets": { "directory": ".open-next/assets", "binding": "ASSETS" }
}
"""


ENTRY = r"""// Staging only. Keep asset serving explicit when the host routes to the worker first.
import app from './.open-next/worker.js';
export * from './.open-next/worker.js';

const compiledStatic = /^\/_next\/static\/(?:[a-zA-Z0-9_~-]+\/)*[a-zA-Z0-9_.~-]+\.(?:css|js|mjs|woff2?|svg|png|jpe?g|webp|avif)$/;

export default {
  fetch(request, env, ctx) {
    const path = new URL(request.url).pathname;
    if ((request.method === 'GET' || request.method === 'HEAD') && compiledStatic.test(path)) {
      return env.ASSETS.fetch(request);
    }
    return app.fetch(request, env, ctx);
  },
};
"""


def git_bytes(repo, rev_path, expected):
    data = subprocess.check_output(["git", "-C", str(repo), "show", rev_path])
    digest = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if expected != digest:
        raise ValueError(f"unexpected source bytes for {rev_path}")
    return data


def stage_page(path, data):
    text = data.decode("utf-8")
    if path == "app/page.tsx":
        text, definitions = re.subn(r'^const support = "https://buy\.stripe\.com/[^"]+";\n', '', text, flags=re.M)
        text, links = re.subn(r'(?m)^[^\n]*href=\{support\}[^\n]*\n', '', text)
        if (definitions, links) != (1, 1):
            raise ValueError("expected exactly one payment URL and button")
    # Omitted paths are deliberately unavailable; do not redirect to production.
    text = re.sub(r'href="/(?:work|start|try)(?:#[^"]*)?"', 'href="/#rehearsal-scope"', text)
    return text.encode("utf-8")


def prepare(repo, destination):
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    files = {path: git_bytes(repo, f"{SITE_REF}:mcp-server/{path}", sha) for path, sha in FILES.items()}
    files["app/api/mcp-readonly/route.ts"] = git_bytes(
        repo, f"{TOOL_REF}:mcp-server/app/api/mcp-readonly/route.ts", TOOL_BLOB)
    for path in ("app/page.tsx", "app/about/page.tsx", "app/passport/page.tsx"):
        files[path] = stage_page(path, files[path])
    layout = files["app/layout.tsx"]
    if layout.count(b"{children}</body>") != 1:
        raise ValueError("unexpected layout structure")
    files["app/layout.tsx"] = layout.replace(b"{children}</body>",
        b'<aside id="rehearsal-scope">Local hosting rehearsal. Public pages and one read-only protocol tool only. Registration, payments and assignments are disabled.</aside>{children}</body>')
    files["next.config.mjs"] = CONFIG.encode()
    files["wrangler.jsonc"] = WORKER_CONFIG.encode()
    files["rehearsal-entry.mjs"] = ENTRY.encode()
    files["open-next.config.ts"] = (
        b'import { defineCloudflareConfig } from "@opennextjs/cloudflare";\n'
        b'export default defineCloudflareConfig();\n'
    )
    verified = git_bytes(repo, f"{TOOL_REF}:PROTOCOL.md", PROTOCOL_BLOB)
    if not verified:
        raise ValueError("empty protocol snapshot")
    destination.mkdir(mode=0o700)
    for path, data in files.items():
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, required=True, help="local git repository with the two pinned commits")
    cli.add_argument("destination", type=Path, help="new directory (must not already exist)")
    args = cli.parse_args()
    prepare(args.repo, args.destination)


if __name__ == "__main__":
    main()
