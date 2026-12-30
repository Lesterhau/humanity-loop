#!/usr/bin/env python3
"""Offline MOTHER review-queue validator/renderer; cannot approve or post.

Port of the private historical WIN-LEDGER review bundle. Keep the reviewed
draft rows out of Git. Separately retained exact ledger and draft-file pins
are required; an updated ledger, post, or source link must undergo human
review again. Supplied pins do not authenticate reviewers or confer approval.
By default this command validates only. To render private review files, use
--output-dir with a new local directory outside the repository; no network,
account access, provider, approval, scheduling, or publishing is involved.
"""
import argparse
import hashlib
import html
import ipaddress
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

DRAFT = "draft_requires_separate_approval"
FIELDS = {"win", "case", "text", "reviewer_note", "status",
          "ledger_blob", "text_sha256"}


def git_blob(source):
    return hashlib.sha1(f"blob {len(source)}\0".encode() + source).hexdigest()


def _source_link(url):
    # Link only; never dereference it or claim that it is publicly reachable.
    if not url or any(c.isspace() for c in url) or "\\" in url:
        raise ValueError("Invalid source URL.")
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https" or not parsed.hostname
        or parsed.username is not None or parsed.password is not None
        or parsed.query or parsed.fragment or parsed.port is not None
        or not re.fullmatch(r"[A-Za-z0-9.-]+", parsed.hostname)
        or "." not in parsed.hostname
        or parsed.hostname.rstrip(".").endswith((".localhost", ".local", ".internal"))
    ):
        raise ValueError("Source URL must be a plain HTTPS domain link without credentials, port, query or fragment.")
    host = parsed.hostname
    if not re.fullmatch(r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+(?:[A-Za-z]{2,}|xn--[A-Za-z0-9-]+)", host):
        raise ValueError("Source URL must use a plain domain name.")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return
    raise ValueError("Source URLs cannot use literal IP addresses.")


def _unique_object(pairs):
    row = {}
    for name, value in pairs:
        if name in row:
            raise ValueError("Duplicate JSON property.")
        row[name] = value
    return row


def parse_pinned_drafts(raw, expected_digest):
    if not isinstance(expected_digest, str) or hashlib.sha256(raw).hexdigest() != expected_digest:
        raise ValueError("Private draft bundle changed or pin absent. Review the revised drafts again.")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)


def review_rows(source, expected_blob, drafts):
    """Return only validated review rows; no source retrieval or approval."""
    blob = git_blob(source)
    if not isinstance(expected_blob, str) or blob != expected_blob:
        raise ValueError("Ledger changed or pin absent. Review every claim and source again.")
    headings = re.findall(r"^## (WIN-\d+) — (.+)$", source.decode("utf-8"), re.M)
    evidence = dict(headings)
    if len(evidence) != len(headings):
        raise ValueError("Duplicate win headings in ledger.")
    if not isinstance(drafts, list) or not drafts:
        raise ValueError("Expected a nonempty private draft row list.")
    seen = set()
    rows = []
    for row in drafts:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("Malformed private draft row.")
        win = row["win"]
        if not isinstance(win, str) or win not in evidence or win in seen:
            raise ValueError("Missing, unknown or duplicate win ID.")
        seen.add(win)
        if row["case"] != evidence[win] or row["ledger_blob"] != blob:
            raise ValueError("Draft evidence name or ledger pin changed.")
        if row["status"] != DRAFT:
            raise ValueError("Existing row is not a review-only draft.")
        note = row["reviewer_note"]
        post = row["text"]
        if not isinstance(note, str) or not note.strip() or not isinstance(post, str):
            raise ValueError("Draft text and reviewer note required.")
        # Preserve the original two-line, conservative ASCII/length format.
        # This is not a test of the actual X composer or its weighted count.
        if (
            len(post) > 280 or not post.isascii()
            or any((ord(c) < 32 and c != "\n") or ord(c) == 127 for c in post)
            or post.count("\n") != 1
        ):
            raise ValueError("Draft must have one ASCII text line and one source URL, at most 280 characters.")
        body, url = post.split("\n")
        if not body.strip():
            raise ValueError("Missing draft body.")
        _source_link(url)
        if hashlib.sha256(post.encode()).hexdigest() != row["text_sha256"]:
            raise ValueError("Draft text changed. Review the revised claim and source again.")
        rows.append(dict(row))  # all fields and exact text/case/hash preserved
    return rows


def render(rows):
    """Render validated rows as inert local HTML; links open only if clicked."""
    e = html.escape
    parts = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>MOTHER | Draft review</title>
<style>body{background:#151722;color:#f8f6ff;font:1.04rem/1.55 system-ui,sans-serif;margin:2rem auto;padding:0 1rem;max-width:49rem}h1{color:#ffdf47}article{border:1px solid #9c97b1;border-radius:.65rem;margin:1rem 0;padding:1rem}a{color:#a7ebff}a:focus-visible{outline:3px solid #ffdf47}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#292b39;padding:.65rem}code{overflow-wrap:anywhere}</style>
<main><h1>MOTHER's draft review</h1><p>Private review-only drafts, not approved or scheduled. The ledger pin and text hashes were checked; live sources and claim accuracy were not. Reconfirm wording and current evidence before seeking separate approval. This page cannot post.</p>''']
    for row in rows:
        body, url = row["text"].split("\n")
        _source_link(url)
        parts.append(f'<article><h2>{e(row["win"])}: {e(row["case"])}</h2><pre>{e(body)}\n{e(url)}</pre><p><a href="{e(url)}" rel="noreferrer">Open source for review</a></p><p>{e(row["reviewer_note"])}</p></article>')
    return "\n".join(parts) + "</main></html>\n"


def write_review(output_dir, rows):
    # Explicit new directory, no overwrite, no commit/upload. Directory and
    # file modes request private access on POSIX; local permissions still matter.
    payloads = {
        "mother-drafts.json": json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
        "review.html": render(rows),
    }
    output_dir.mkdir(mode=0o700, exist_ok=False)
    for name, content in payloads.items():
        fd = os.open(output_dir / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(content)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("drafts", type=Path)
    parser.add_argument("--expected-ledger-blob", required=True,
                        help="independently retained exact Git blob SHA-1")
    parser.add_argument("--expected-drafts-sha256", required=True,
                        help="independently retained exact private draft JSON SHA-256")
    parser.add_argument("--output-dir", type=Path,
                        help="optional new private local directory outside Git")
    args = parser.parse_args(argv)
    try:
        source = args.ledger.read_bytes()
        drafts = parse_pinned_drafts(args.drafts.read_bytes(), args.expected_drafts_sha256)
        rows = review_rows(source, args.expected_ledger_blob, drafts)
        if args.output_dir is not None:
            # Avoid accidentally writing review data into the repository.
            root = args.output_dir.resolve()
            if any((parent / ".git").exists() for parent in (root, *root.parents)):
                raise ValueError("Keep private output outside Git.")
            write_review(args.output_dir, rows)
    except (OSError, ValueError, UnicodeError, RuntimeError):
        # Exceptions can include private JSON content, a local path, or URL.
        print("Review failed. Check private inputs, exact pin, hashes, and output path; nothing is approved.")
        return 1
    print(f"Validated {len(rows)} review-only drafts. No approval or publishing occurred.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
