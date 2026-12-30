#!/usr/bin/env python3
"""Humanity Loop outcome-first mission gate.

Offline, read-only selector. Rejects invented win counts and gates. Produces ONE
due public-source check, not a new schedule or autonomous external write.
"""
from __future__ import annotations

import argparse
import hashlib
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import urlsplit

MILESTONES = ("G1", "G2", "G3", "G4", "G5")
STATES = {"active", "not_started", "blocked", "achieved"}
CASE_STATES = {"pending_external_publication", "ready_for_review", "closed", "parked_event_only"}
REQUIRED_ROLES = ("source_url", "next_due_utc", "next_action", "id", "last_contact_utc")


def utc_date(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp_not_string")
    try:
        date = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("invalid_timestamp") from exc
    if date.tzinfo is None or date.utcoffset() != timezone.utc.utcoffset(date):
        raise ValueError("timestamp_not_utc")
    return date


SCOUT_CELLS = ("global-en-ai-infra", "latam-es-public-health", "west-africa-fr-climate",
               "se-asia-id-civic", "south-asia-en-education", "global-en-science-integrity")
SCOUT_REVIEW_CADENCE = timedelta(hours=24)
SCOUT_RECEIPT_MAX_BYTES = 131072


def read_scout_receipt(relative_path: str) -> bytes:
    """Read a bounded canonical checkout file, never follow a symlink."""
    root = Path(__file__).resolve().parent.parent
    path = root / relative_path
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("scout_receipt_not_regular_checkout_file")
    with path.open("rb") as source:
        return source.read(SCOUT_RECEIPT_MAX_BYTES + 1)


def bind_scout_receipt_header(raw: bytes, record: dict[str, Any]) -> None:
    """Match the indexed metadata to a supported exact receipt header."""
    lines = [line.rstrip() for line in raw.decode("utf-8").splitlines()[:8]]
    if len(lines) < 5 or lines[1] != "":
        raise ValueError("receipt_header_binding_invalid")
    cell = re.fullmatch(r"\*\*Cell:\*\* \x60([a-z-]+)\x60(?: \([^\n]+\))?", lines[2])
    time = re.fullmatch(r"\*\*Public-source review completed:\*\* (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)", lines[3])
    decision = re.fullmatch(r"\*\*Decision:\*\* \x60(no_signal|verified_candidate|rejected)\x60(?: — .+)?", lines[4])
    if lines[0].startswith("# Scout Mesh — ") and cell and time and decision:
        bound = (cell[1], time[1], "second", decision[1])
    else:
        legacy_cell = re.fullmatch(r"# (se-asia-id-civic) — .+", lines[0])
        legacy_time = re.fullmatch(r"\*\*Completed UTC:\*\* (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) UTC \(Director reviewed with independent source readback\)\.", lines[2])
        legacy_decision = re.fullmatch(r"\*\*Disposition:\*\* NO QUALIFIED DISTINCT ACTIONABLE SIGNAL in two bounded project reviews\. This is a public research receipt, not Worker completion, private Scout clock advancement, adoption, or evidence that Indonesian civic-access needs are absent\.", lines[3])
        if not (legacy_cell and legacy_time and legacy_decision):
            raise ValueError("receipt_header_binding_invalid")
        bound = (legacy_cell[1], f"{legacy_time[1]}T{legacy_time[2]}:00Z", "minute", "no_signal")
    if bound != (record["cell"], record["completed_utc"], record["timestamp_precision"], record["decision"]):
        raise ValueError("receipt_header_binding_invalid")


def scout_public_review_advisory(records: Any, *, now: datetime,
                                 read=read_scout_receipt) -> dict[str, Any]:
    """Public receipt nonduplication advice only, not private completion.

    An indexed, independently read-back record binds reviewed metadata to exact
    checkout bytes; it does not authenticate the investigation, read a private
    due list, or authorize assignment.
    """
    result = {
        "status": "not_configured" if records is None else "indexed_public_receipts",
        "active_cell_exclusions": [], "receipts": [], "errors": [],
        "private_completion_verified": False, "private_due_order_checked": False,
        "worker_completion_verified": False, "durable_scheduler_recovery_verified": False,
        "assignment_authorized": False,
        "scope": "Advisory only: apply to a separately observed private due list, not its completion clock. No outcome, G2, worker, or cadence credit.",
    }
    if records is None:
        return result
    if not isinstance(records, list) or len(records) > len(SCOUT_CELLS):
        result.update(status="invalid_index", errors=["invalid_receipt_index"])
        return result
    seen_cells = set()
    fields = {"cell", "path", "sha256", "completed_utc", "timestamp_precision", "decision"}
    for index, record in enumerate(records):
        try:
            if not isinstance(record, dict) or set(record) != fields:
                raise ValueError("invalid_receipt_fields")
            cell = record["cell"]
            if not isinstance(cell, str) or cell not in SCOUT_CELLS or cell in seen_cells:
                raise ValueError("unknown_or_duplicate_cell")
            seen_cells.add(cell)
            path, digest, timestamp, precision = (record[k] for k in ("path", "sha256", "completed_utc", "timestamp_precision"))
            if not isinstance(timestamp, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", timestamp):
                raise ValueError("invalid_completion_timestamp")
            completed = utc_date(timestamp)
            if precision not in ("second", "minute") or (precision == "minute" and completed.second != 0):
                raise ValueError("invalid_timestamp_precision")
            if record["decision"] not in ("no_signal", "verified_candidate", "rejected"):
                raise ValueError("noncompleted_review_decision")
            prefix = f"research/scout-mesh/{completed.date().isoformat()}-{cell}-"
            if not isinstance(path, str) or not re.fullmatch(re.escape(prefix) + r"[a-z0-9][a-z0-9-]*\.md", path):
                raise ValueError("receipt_path_cell_or_date_mismatch")
            if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
                raise ValueError("invalid_receipt_digest")
            raw = read(path)
            if not isinstance(raw, bytes) or not raw or len(raw) > SCOUT_RECEIPT_MAX_BYTES:
                raise ValueError("receipt_size_or_type_invalid")
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError("receipt_digest_mismatch")
            bind_scout_receipt_header(raw, record)
            upper = completed + (timedelta(minutes=1) if precision == "minute" else timedelta())
            expiry = upper + SCOUT_REVIEW_CADENCE
            state = "future_or_unclosed_completion_minute" if now < upper else "expired" if now >= expiry else "active"
            result["receipts"].append({
                "cell": cell, "receipt_path": path, "sha256": digest,
                "completion_timestamp_as_indexed": timestamp, "timestamp_precision": precision,
                "decision": record["decision"], "exclude_until_utc": expiry.isoformat().replace("+00:00", "Z"),
                "status": state,
            })
            if state == "active":
                result["active_cell_exclusions"].append(cell)
        except (OSError, ValueError, TypeError, OverflowError, RuntimeError):
            result["errors"].append(f"invalid_receipt_at_index_{index}")
    if result["errors"]:
        result["status"] = "invalid_index"
        result["active_cell_exclusions"] = []
    return result


def ledger_win_ids(text: str) -> list[str]:
    return re.findall(r"^## (WIN-\d{3,})\b", text, flags=re.MULTILINE)


def rolling_win_record_summary(text: str, *, now: datetime, target: int) -> dict[str, Any]:
    """Report the first dated ledger verification; never authenticate a win.

    Dates in the ledger have day precision, not a timestamp. Count the current
    UTC date and preceding 27 UTC dates; identify the preceding boundary date
    separately because an exact elapsed-28-day window may include part of it.
    Missing/ambiguous dates must not turn into a misleading zero.
    """
    today = now.astimezone(timezone.utc).date()
    start = today - timedelta(days=27)
    boundary = start - timedelta(days=1)
    counted, incomplete, later, at_boundary = [], [], [], []
    headings = list(re.finditer(r"^#{1,2} [^\n]*", text, re.MULTILINE))
    for index, heading in enumerate(headings):
        win = re.match(r"^## (WIN-\d{3,})\b", heading.group())
        if win is None:
            continue
        win_id = win.group(1)
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        block = text[heading.end():end]
        fields = re.findall(r"^- \*\*Date (?:independently )?verified:\*\*[^\S\n]*(.*)$", block, re.MULTILINE)
        try:
            if len(fields) != 1:
                raise ValueError("missing or duplicate first verification date")
            parsed = re.fullmatch(r"(\d{4}-\d{2}-\d{2})(?: UTC)?\.?", fields[0].strip())
            if parsed is None:
                raise ValueError("ambiguous first verification date")
            verified = date.fromisoformat(parsed.group(1))
        except ValueError:
            incomplete.append(win_id)
            continue
        if verified > today:
            later.append(win_id)
        elif start <= verified:
            counted.append(win_id)
        elif verified == boundary:
            at_boundary.append(win_id)
    return {
        "as_of_utc_date": today.isoformat(),
        "first_included_utc_date": start.isoformat(),
        "calendar_days": 28,
        "target_ledger_records": target,
        "dated_win_records_in_calendar_window": None if incomplete else len(counted),
        "counted_win_record_ids": counted,
        "missing_or_ambiguous_date_record_ids": incomplete,
        "later_than_as_of_record_ids": later,
        "elapsed_window_boundary_uncertain_record_ids": at_boundary,
        "scope": "Calendar-day approximation from existing ledger first verification dates; not independent outcome authentication or gate acceptance.",
    }


def g2_receipt_link_identity(url: Any) -> tuple:
    """Recognize obvious aliases without merging distinct comment anchors.

    This is a syntactic check only, not authentication, redirect resolution,
    content comparison or evidence of independent reviewers.
    """
    if (not isinstance(url, str) or not url or
            any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url)
            or "\\" in url):
        raise ValueError("invalid_g2_receipt_source")
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        port = parsed.port
        if (parsed.scheme != "https" or not host or
                parsed.username is not None or parsed.password is not None):
            raise ValueError("invalid_g2_receipt_source")
        host = host.lower().rstrip(".")
        if not host:
            raise ValueError("invalid_g2_receipt_source")
    except ValueError as exc:
        raise ValueError("invalid_g2_receipt_source") from exc
    # A GitHub comment permalink identifies the same record regardless of
    # tracking query, repo-name case, or the issue/pull route alias.
    if host == "github.com" and port in (None, 443):
        comment = re.fullmatch(r"issuecomment-([1-9][0-9]*)", parsed.fragment)
        thread = re.fullmatch(r"/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/(?:issues|pull)/([1-9][0-9]*)/?", parsed.path)
        if comment and thread:
            return (host, None, f"/{thread[1].lower()}/{thread[2].lower()}/issues/{thread[3]}", "", parsed.fragment)
    return (host, None if port == 443 else port, parsed.path or "/", parsed.query, parsed.fragment)


def validate_g2_receipts(stage: dict[str, Any]) -> None:
    """Check review-record completeness, never authenticate external evidence."""
    receipts = stage.get("case_receipts", [])
    measured = stage.get("measured_case_completions_under_gate")
    if not isinstance(receipts, list) or type(measured) is not int or measured != len(receipts):
        raise ValueError("g2_receipt_count_mismatch")
    cases, links = set(), set()
    any_founder_independent = False
    for receipt in receipts:
        if not isinstance(receipt, dict):
            raise ValueError("invalid_g2_case_receipt")
        key = receipt.get("case_ref")
        if not isinstance(key, str) or not re.fullmatch(
            r"OT-\d{3}|research/(?:[a-z0-9][a-z0-9-]*/)*[a-z0-9][a-z0-9-]*\.md", key
        ):
            raise ValueError("invalid_g2_case_ref")
        urls = [g2_receipt_link_identity(receipt.get(field))
                for field in ("receipt_url", "verification_url")]
        record_link, review_link = urls
        if key in cases or any(link in links for link in urls):
            raise ValueError("duplicate_g2_case_or_receipt")
        if record_link == review_link:
            raise ValueError("g2_missing_separate_verification")
        cases.add(key)
        links.update(urls)
        if receipt.get("disposition") not in ("correction_verified", "adoption_verified"):
            raise ValueError("g2_disposition_not_verified")
        for name in ("paid_model_calls", "new_cash_spend_cents"):
            if type(receipt.get(name)) is not int or receipt[name] != 0:
                raise ValueError("g2_case_not_zero_cost")
        founder = receipt.get("founder_operated_every_step")
        if type(founder) is not bool:
            raise ValueError("invalid_g2_founder_flag")
        any_founder_independent |= not founder
    if stage.get("status") == "achieved":
        if len(receipts) < 2:
            raise ValueError("g2_requires_two_case_receipts")
        if not any_founder_independent:
            raise ValueError("g2_founder_independence_not_recorded")


def validate_and_select(config: dict[str, Any], win_ledger: str,
                        *, now: datetime, scout_read_receipt=read_scout_receipt) -> dict[str, Any]:
    if not isinstance(config, dict) or config.get("schema_version") != 1:
        raise ValueError("unrecognized_schema")
    if now.tzinfo is None:
        raise ValueError("naive_now_forbidden")
    utc_date(config.get("updated_utc"))
    end = config.get("end_state")
    if not isinstance(end, dict) or not isinstance(end.get("acceptance"), dict):
        raise ValueError("missing_end_state")
    acceptance = end["acceptance"]
    finish_line = {
        "verified_outcomes_per_rolling_28_days": 4,
        "independently_checked_regions": 3,
        "reviewed_languages": 3,
        "consecutive_days_operating_without_owner_manual_steps": 30,
    }
    for attr, target in finish_line.items():
        if type(acceptance.get(attr)) is not int or acceptance[attr] != target:
            raise ValueError("invalid_finish_line")
    for attr in ("unapproved_spend_usd", "unapproved_high_risk_actions"):
        if type(acceptance.get(attr)) is not int or acceptance[attr] != 0:
            raise ValueError("safety_budget_floor_relaxed")
    baseline = config.get("baseline")
    if not isinstance(baseline, dict) or baseline.get("ledger") != "WIN-LEDGER.md":
        raise ValueError("missing_baseline_ledger")
    utc_date(baseline.get("verified_at_utc"))
    wins = ledger_win_ids(win_ledger)
    if len(wins) != len(set(wins)):
        raise ValueError("duplicate_win_id")
    if type(baseline.get("verified_outcomes")) is not int or baseline["verified_outcomes"] != len(wins):
        raise ValueError("win_count_mismatch")
    stages = config.get("milestones")
    if not isinstance(stages, list) or [x.get("id") for x in stages if isinstance(x, dict)] != list(MILESTONES):
        raise ValueError("milestone_sequence_invalid")
    active = [x for x in stages if x.get("status") == "active"]
    if len(active) != 1:
        raise ValueError("require_one_active_gate")
    achieved = set()
    for index, stage in enumerate(stages):
        if stage.get("status") not in STATES:
            raise ValueError("invalid_gate_state")
        if stage.get("prerequisites") != ([] if index == 0 else [stages[index-1]["id"]]):
            raise ValueError("broken_prerequisite_chain")
        if stage.get("independent_volunteer_required") is not False:
            raise ValueError("external_volunteer_is_blocking")
        if stage["id"] == "G2":
            validate_g2_receipts(stage)
        if stage.get("status") == "achieved":
            if not isinstance(stage.get("proof_urls"), list) or not stage["proof_urls"]:
                raise ValueError("achieved_gate_missing_proof")
            if set(stage["prerequisites"]) - achieved:
                raise ValueError("achieved_without_prerequisite")
            if stage["id"] == "G1":
                if type(stage.get("target_outcomes")) is not int or stage["target_outcomes"] != 4:
                    raise ValueError("g1_target_changed")
                if len(wins) < stage["target_outcomes"]:
                    raise ValueError("outcome_gate_without_external_win")
            if stage["id"] in ("G3", "G4", "G5"):
                # Until each gate has an explicit acceptance contract, a link cannot close it.
                raise ValueError("later_gate_acceptance_contract_required")
            achieved.add(stage["id"])
        if stage.get("status") == "active" and set(stage["prerequisites"]) - achieved:
            raise ValueError("active_gate_before_prerequisite")
    # Development work can happen in parallel; RELEASE acceptance remains sequential.
    # Treat readiness as independently testable artifacts, not achieved outcome gates.
    parallel_readiness = []
    for stage in stages[2:]:
        dev = stage.get("development")
        if not isinstance(dev, dict):
            raise ValueError("parallel_development_missing")
        if dev.get("status") not in {"not_started", "scoped", "in_progress", "ready_for_acceptance_review"}:
            raise ValueError("invalid_development_state")
        if dev.get("release_claimed") is not False:
            raise ValueError("premature_release_claim")
        artifacts = dev.get("evidence_artifacts")
        if not isinstance(artifacts, list) or not artifacts or any(
            not isinstance(x, str) or not x or x.startswith("/") or ".." in x.split("/")
            for x in artifacts
        ):
            raise ValueError("invalid_development_artifacts")
        if not isinstance(dev.get("next_verifiable_result"), str) or len(dev["next_verifiable_result"]) < 20:
            raise ValueError("development_has_no_next_test")
        if stage["id"] == "G3" and dev.get("complete_eight_stage_model_runs_independently_reviewed") != 0:
            raise ValueError("invented_model_acceptance")
        if stage["id"] == "G4" and dev.get("independently_verified_non_us_outcomes") != 0:
            raise ValueError("invented_international_outcome")
        if stage["id"] == "G5" and dev.get("acceptance_metrics_all_met") is not False:
            raise ValueError("invented_global_readiness")
        parallel_readiness.append({
            "gate": stage["id"], "gate_status": stage["status"],
            "development_status": dev["status"],
            "artifact_count_not_an_outcome": len(artifacts),
            "next_test": dev["next_verifiable_result"],
            "release_accepted": stage["status"] == "achieved",
        })
    policy = config.get("operating_rules", {}).get("parallel_track_policy")
    if not isinstance(policy, dict) or policy.get("development_is_allowed_before_prerequisites") is not True:
        raise ValueError("parallel_build_policy_missing")
    if policy.get("release_gate_completion_still_requires_prerequisites") is not True:
        raise ValueError("gate_precedence_bypassed")
    if policy.get("allowed_parallel_tracks") != ["G3", "G4", "G5"]:
        raise ValueError("parallel_track_scope_changed")
    if policy.get("no_new_scheduled_workers") is not True:
        raise ValueError("new_schedulers_not_authorized")
    rules = config.get("operating_rules")
    if not isinstance(rules, dict) or rules.get("wip_case_limit") != 2:
        raise ValueError("wip_limit_changed_without_review")
    if rules.get("independent_volunteer_blocking") is not False:
        raise ValueError("dependency_on_volunteer")
    if rules.get("routine_external_contact") is None:
        raise ValueError("contact_boundary_missing")
    cases = config.get("focus_cases")
    if not isinstance(cases, list) or len(cases) > 2 or len(cases) < 1:
        raise ValueError("invalid_case_wip")
    ids = []
    runnable = []
    future = []
    for case in cases:
        if not isinstance(case, dict) or any(k not in case for k in REQUIRED_ROLES):
            raise ValueError("case_missing_field")
        case_id = case["id"]
        candidate_ref = case.get("candidate_ref")
        if case_id is None:
            if not isinstance(candidate_ref, str) or not re.fullmatch(
                r"research/(?:[a-z0-9][a-z0-9-]*/)*[a-z0-9][a-z0-9-]*\.md",
                candidate_ref,
            ):
                raise ValueError("invalid_candidate_ref")
        elif not isinstance(case_id, str) or not re.fullmatch(r"OT-\d{3}", case_id):
            raise ValueError("invalid_case_id")
        elif candidate_ref is not None:
            raise ValueError("ambiguous_case_identity")
        case_key = case_id if case_id is not None else candidate_ref
        ids.append(case_key)
        if case.get("status") not in CASE_STATES:
            raise ValueError("invalid_case_state")
        url = urlsplit(case["source_url"])
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("unsafe_public_source")
        if case.get("do_not_count_as_win") is not True:
            raise ValueError("unverified_case_claimed_as_win")
        if case.get("contact_limit_exhausted") is not True:
            raise ValueError("unsupervised_repeat_contact")
        if not isinstance(case["next_action"], str) or len(case["next_action"]) < 70:
            raise ValueError("unclear_action")
        last = utc_date(case["last_contact_utc"])
        if case["status"] == "parked_event_only":
            if case["next_due_utc"] is not None:
                raise ValueError("parked_case_due_must_be_null")
            if case.get("reopen_trigger") != "substantive_agency_response_or_planned_disposition":
                raise ValueError("parked_case_reopen_trigger_invalid")
            receipt = case.get("last_check_receipt")
            if not isinstance(receipt, str) or not re.fullmatch(
                r"https://github\.com/Lesterhau/humanity-loop/(?:pull|issues)/[1-9]\d*#issuecomment-[1-9]\d*",
                receipt,
            ):
                raise ValueError("parked_case_receipt_invalid")
            continue
        if "reopen_trigger" in case or "last_check_receipt" in case:
            raise ValueError("parked_metadata_on_dated_case")
        due = utc_date(case["next_due_utc"])
        if last > due:
            raise ValueError("review_due_before_last_contact")
        if case["status"] != "closed":
            (runnable if due <= now else future).append((due,case_key,case))
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_case")
    runnable.sort(key=lambda item:(item[0],item[1]))
    future.sort(key=lambda item:(item[0],item[1]))
    result = {
        "validated": True, "status": "due" if runnable else "wait_for_due_or_new_evidence",
        "end_state_target_not_claimed": True,
        "active_gate": active[0]["id"],
        "verified_win_records": len(wins),
        "rolling_28_day_ledger": rolling_win_record_summary(
            win_ledger, now=now, target=acceptance["verified_outcomes_per_rolling_28_days"]
        ),
        "scout_public_review_advisory": scout_public_review_advisory(
            config.get("scout_public_review_receipts"), now=now, read=scout_read_receipt
        ),
        "focus_case_count": len(cases),
        "external_volunteers_required": False,
        "new_model_calls": 0, "new_scheduled_jobs": 0,
        "can_autocontact_institutions": False,
        "parallel_readiness": parallel_readiness,
        "parallel_build_does_not_advance_release_gates": True,
    }
    if runnable:
        case = runnable[0][2]
        result.update({"case_id": case["id"], "due_at":case["next_due_utc"],
                       "source_url":case["source_url"],
                       "next_action":case["next_action"],"action_type":"read_only_primary_source_check",
                       "risk_tier":0})
        if case["id"] is None:
            result["candidate_ref"] = case["candidate_ref"]
    else:
        result["next_due_at"] = future[0][0].isoformat() if future else None
        result["next_action"] = (
            "Re-evaluate a focus case only on substantive incoming evidence or its due source check. "
            "In the meantime, consider one authorized, testable G3/G4 readiness item that does not "
            "depend on the blocked case; park only if no useful item is executable. "
            "A listed readiness test does not grant permission. No routine repeat checks or email."
        )
    return result


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--control",default="ops/mission-control.json")
    p.add_argument("--win-ledger",default="WIN-LEDGER.md")
    p.add_argument("--at",help="Optional UTC ISO timestamp for deterministic testing")
    args=p.parse_args(argv)
    try:
        now=utc_date(args.at) if args.at else datetime.now(timezone.utc)
        cfg=json.loads(Path(args.control).read_text(encoding="utf-8"))
        wins=Path(args.win_ledger).read_text(encoding="utf-8")
        result=validate_and_select(cfg,wins,now=now)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError,json.JSONDecodeError) as exc:
        print("MISSION GATE BLOCKED: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
