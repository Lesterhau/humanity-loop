#!/usr/bin/env python3
"""Credit-free, triage-only backup for Humanity Loop Evidence Integrity Sentinel.

Reads public Crossref retraction metadata and Europe PMC citation links.
Writes candidate leads for HUMAN verification. No clinical/legal conclusions,
no email, no external writes besides the canonical GitHub runtime receipts.
This does NOT sync with the separate AppDeploy database/UI.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ROOT = Path("runtime/evidence-integrity-backup")
CROSSREF = ("https://api.crossref.org/works?"
            "filter=update-type%3Aretraction&sort=updated&order=desc&rows=25"
            "&mailto=mother.humanityloop%40agentmail.to")
USER_AGENT = "HumanityLoop-EvidenceIntegrityBackup/0.1 (mailto:mother.humanityloop@agentmail.to)"
MAX_DOIS = 15
MAX_CITATIONS = 1000


def get_json(url: str) -> dict:
    request = Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    # One bounded retry for transient upstream server failures; never retry rate limits
    # or a response with Retry-After. The caller still fails closed and preserves
    # unprocessed DOIs if the provider remains unavailable.
    for attempt in range(2):
        try:
            with urlopen(request, timeout=25) as response:
                return json.load(response)
        except HTTPError as exc:
            if (attempt == 1 or exc.code not in (502, 503, 504)
                    or (exc.headers and exc.headers.get("Retry-After"))):
                raise
            time.sleep(2)
    raise AssertionError("Unreachable retry state")


def candidate_kind(citation: dict) -> tuple[str, str] | None:
    types = " ".join((citation.get("pubTypeList") or {}).get("pubType") or []).lower()
    title = (citation.get("title") or "").lower()
    if citation.get("source") == "HIR":
        return "Clinical guideline", "Europe PMC HIR source"
    for term, label in (("practice guideline", "Clinical guideline"),
                        ("guideline", "Clinical guideline"),
                        ("meta-analysis", "Meta-analysis"),
                        ("systematic review", "Systematic review"),
                        ("review", "Review")):
        if term in types:
            return label, "Publication type matched"
    for term, label in (("guideline", "Possible guideline"),
                        ("meta-analysis", "Possible meta-analysis"),
                        ("meta analysis", "Possible meta-analysis"),
                        ("systematic review", "Possible systematic review"),
                        ("consensus", "Possible consensus/review")):
        if term in title:
            return label, "Title keyword only; needs human verification"
    return None


def extract_retractions(data: dict) -> list[tuple[str, str]]:
    items = (data.get("message") or {}).get("items") or []
    if not isinstance(items, list):
        raise ValueError("Crossref items must be a list")
    found = {}
    for work in items:
        if not isinstance(work, dict):
            raise ValueError("Invalid Crossref work")
        for update in (work.get("update-to") or []):
            if not isinstance(update, dict):
                raise ValueError("Invalid Crossref update")
            doi = update.get("DOI")
            if update.get("type") == "retraction" and isinstance(doi, str) and doi.strip():
                found.setdefault(doi.strip().lower(), str(work.get("DOI") or ""))
    # The per-run cap applies to unseen attempts, not the first Crossref rows.
    return list(found.items())


def scan(fetch=get_json, previous=None, now=None) -> tuple[dict, dict]:
    previous = previous or {}
    seen = list(previous.get("seenDois") or [])
    known = set(seen)
    finding_keys = set(previous.get("findingKeys") or [])
    timestamp = now or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    failures = []
    coverage_gaps = []
    findings = []
    checked = 0
    citation_count = 0
    new_processed = []
    unseen_attempts = 0
    try:
        candidates = extract_retractions(fetch(CROSSREF))
    except Exception as exc:
        candidates = []
        failures.append({"stage": "crossref", "reason": str(exc)[:240]})

    for doi, notice_doi in candidates:
        if doi in known:
            continue
        if unseen_attempts >= MAX_DOIS:
            break
        unseen_attempts += 1
        try:
            search_url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
                          + urlencode({"query": 'DOI:"' + doi + '"',
                                       "format": "json", "resultType": "core", "pageSize": 1}))
            results = (fetch(search_url).get("resultList") or {}).get("result") or []
            if not results:
                # Not finding a DOI in Europe PMC is not proof it has no downstream impact.
                coverage_gaps.append({"stage": "not_indexed", "doi": doi,
                                      "reason": "No Europe PMC match; scientific coverage limited; retry later"})
                continue
            record = results[0]
            source, ident = record.get("source"), record.get("id")
            if not source or not ident:
                raise ValueError("Europe PMC record lacks source/id")
            citations_url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/"
                             + quote(str(source), safe="") + "/" + quote(str(ident), safe="")
                             + "/citations?format=json&pageSize=1000")
            response = fetch(citations_url)
            listing = response.get("citationList") or {}
            citations = listing.get("citation") or []
            if not isinstance(citations, list):
                raise ValueError("Malformed Europe PMC citation list")
            hit_count = int(response.get("hitCount") or listing.get("hitCount") or len(citations))
            if hit_count > len(citations):
                raise ValueError("Europe PMC citations truncated; require pagination before marking seen")
            checked += 1
            citation_count += len(citations)
            for citation in citations:
                if not isinstance(citation, dict):
                    continue
                kind = candidate_kind(citation)
                if kind is None or not citation.get("source") or not citation.get("id"):
                    continue
                key = "|".join((doi, str(citation["source"]), str(citation["id"])))
                if key in finding_keys:
                    continue
                finding_keys.add(key)
                # Crossref/Retraction Watch can expose an update relation whose
                # notice DOI is the original DOI itself. Preserve the lead but
                # never present that relationship as a verified retraction.
                self_referential = bool(notice_doi and notice_doi.lower() == doi.lower())
                findings.append({
                    "retractedDoi": doi,
                    "noticeDoi": notice_doi,
                    "crossrefUpdateSelfReferential": self_referential,
                    "noticeStatus": "unverified",
                    "metadataCaveat": (
                        "Self-referential Crossref retraction-type update: the notice DOI "
                        "matches the original DOI. Independently verify the publisher "
                        "notice and its actual status before asserting retraction."
                        if self_referential else
                        "Crossref retraction-type metadata is a discovery lead, not "
                        "independent verification of the publisher notice or status."
                    ),
                    "citingSource": str(citation["source"]),
                    "citingId": str(citation["id"]),
                    "citingTitle": str(citation.get("title") or "")[:500],
                    "candidateType": kind[0],
                    "reason": kind[1],
                    "europePmcUrl": ("https://europepmc.org/article/"
                                     + quote(str(citation["source"]), safe="") + "/"
                                     + quote(str(citation["id"]), safe="")),
                    "status": "unreviewed",
                })
            known.add(doi)
            new_processed.append(doi)
        except HTTPError as exc:
            failures.append({"stage": "europepmc_http", "doi": doi,
                             "reason": f"HTTP {exc.code}: Europe PMC metadata lookup unavailable"})
            if exc.code in (429, 502, 503, 504):
                # Shared service pressure/outage: avoid hammering the provider for every DOI.
                # This DOI and all unvisited DOIs stay unmarked and retry on a later run.
                break
            continue
        except Exception as exc:
            failures.append({"stage": "citation_lookup", "doi": doi, "reason": str(exc)[:240]})
            # Crucial: failed DOI is NOT marked seen, so the next run can retry.
            continue

    next_seen = (seen + new_processed)[-600:]
    state = {"schemaVersion": 1, "seenDois": next_seen,
             "findingKeys": sorted(finding_keys)[-3000:], "updatedAt": timestamp}
    report = {
        "schemaVersion": 1, "runAt": timestamp,
        "status": ("failed" if failures and not checked and not new_processed else
                   "partial" if failures else "limited" if coverage_gaps else "ok"),
        "source": "Crossref retraction-type update metadata + Europe PMC citation metadata",
        "sourceLimit": {"crossrefRows": 25, "newDoisPerRun": MAX_DOIS,
                        "citationsPerDoi": MAX_CITATIONS},
        "newRetractionsChecked": checked, "citationsExamined": citation_count,
        "candidateFindingsCount": len(findings), "candidateFindings": findings,
        "failuresCount": len(failures), "failures": failures,
        "coverageGapsCount": len(coverage_gaps), "coverageGaps": coverage_gaps,
        "clinicalConclusions": None,
        "notice": ("Triage only. Incomplete citation coverage is possible. "
                   "Candidate citations are not proof that any guideline or review "
                   "relies on invalid evidence. Crossref update-type metadata, especially "
                   "self-referential notice DOIs, does not independently establish "
                   "a formal retraction. Human source-level validation required."),
        "nativeAppDeployStateSynced": False,
    }
    return report, state


LEGACY_REVIEW_QUEUE_LIMIT = 500


def merge_review_queue(existing: dict, candidates: list[dict], detected_at: str, *, append_only: bool = False) -> dict:
    items = list(existing.get("items") or [])
    keys = {(f.get("retractedDoi"), f.get("citingSource"), f.get("citingId")) for f in items}
    for finding in candidates:
        key = (finding.get("retractedDoi"), finding.get("citingSource"), finding.get("citingId"))
        if key not in keys:
            items.append({**finding, "detectedAt": detected_at})
            keys.add(key)
    if not append_only and len(items) > LEGACY_REVIEW_QUEUE_LIMIT:
        raise ValueError("evidence_queue_capacity_hold: legacy review queue would exceed 500 items; custodian review required")
    return {"schemaVersion": 1,
            "description": "Unreviewed citation candidates, not verified clinical or misconduct findings",
            "items": items}


def main(*, append_only: bool = False, root: Path | None = None) -> None:
    # Preserve the legacy ceiling until cutover without discarding existing items.
    root = ROOT if root is None else root
    root.mkdir(parents=True, exist_ok=True)
    state_path = root / "state.json"
    try:
        previous = json.loads(state_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        previous = {}
    report, state = scan(previous=previous)
    queue_path = root / "review-queue.json"
    try:
        queue = json.loads(queue_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        queue = {"schemaVersion": 1, "items": []}
    merged_queue = merge_review_queue(queue, report["candidateFindings"], report["runAt"], append_only=append_only)
    queue_text = json.dumps(merged_queue, indent=2) + "\n"
    # Match the receipt store file ceiling. Hold BEFORE persisting any receipt
    # or marking new DOIs seen. No machine eviction, silent loss or auto-rotation.
    if append_only and len(queue_text.encode("utf-8")) > 4 * 1024 * 1024:
        raise ValueError("evidence_queue_capacity_hold: custodian review required")
    # Preserve the candidate queue before marking DOIs fully seen.
    queue_path.write_text(queue_text, encoding="utf-8")
    # State changes only after successful, fully checked DOI lookups.
    (root / "latest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "newRetractionsChecked": report["newRetractionsChecked"],
                      "candidateFindingsCount": report["candidateFindingsCount"],
                      "failuresCount": report["failuresCount"],
                      "coverageGapsCount": report["coverageGapsCount"]}))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    parser.add_argument("--append-only-queue", action="store_true")
    args = parser.parse_args()
    main(append_only=args.append_only_queue, root=args.output_dir)
