#!/usr/bin/env python3
"""Run the Humanity Loop CAP Daily Audit without AppDeploy runtime credits."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

SOURCE_URL = "https://api.weather.gov/alerts/active"
USER_AGENT = "HumanityLoop-CAPAudit/1.0 (https://github.com/Lesterhau/humanity-loop)"
MAX_ALERTS = 250
MAX_FINDINGS = 400


def as_text(value: Any) -> str:
    return "" if value is None else str(value)


def parse_time(value: str) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def add_finding(
    out: list[dict[str, Any]],
    base: dict[str, str],
    severity: str,
    title: str,
    detail: str,
    now: str,
) -> None:
    out.append(
        {
            **base,
            "severity": severity,
            "title": title,
            "detail": detail,
            "status": "open",
            "firstSeen": now,
        }
    )


def audit_feature(feature: dict[str, Any], now: str) -> list[dict[str, Any]]:
    p = feature.get("properties") or {}
    if not isinstance(p, dict):
        p = {}

    alert_id = as_text(feature.get("id") or p.get("id") or p.get("@id"))
    sender = as_text(p.get("sender") or p.get("senderName"))
    event = as_text(p.get("event"))
    sent = as_text(p.get("sent") or p.get("effective"))
    base = {
        "alertId": alert_id,
        "sender": sender,
        "event": event,
        "sent": sent,
        "sourceUrl": alert_id or SOURCE_URL,
    }

    headline = as_text(p.get("headline"))
    description = as_text(p.get("description"))
    instruction = as_text(p.get("instruction"))
    area_desc = as_text(p.get("areaDesc"))
    expires = as_text(p.get("expires"))
    severity = as_text(p.get("severity"))
    certainty = as_text(p.get("certainty"))
    urgency = as_text(p.get("urgency"))

    findings: list[dict[str, Any]] = []

    # Operational test/keepalive events are not public hazard warnings.
    # Retain these messages in raw NWS data and count their records in alertsChecked.
    if event.strip().casefold() == "test message" or as_text(p.get("status")).strip().casefold() == "test":
        return findings

    if not alert_id:
        add_finding(
            findings,
            base,
            "error",
            "Missing alert identifier",
            "The public alert record does not expose a stable identifier.",
            now,
        )
    if not event:
        add_finding(
            findings,
            base,
            "error",
            "Missing event type",
            "Recipients may not be able to identify the hazard type.",
            now,
        )
    if not severity or not certainty or not urgency:
        add_finding(
            findings,
            base,
            "error",
            "Missing core CAP classification",
            "Severity, certainty, and urgency should be present for a usable CAP info block.",
            now,
        )
    if not headline:
        add_finding(
            findings,
            base,
            "warning",
            "Missing headline",
            "A short human-readable headline improves rapid comprehension.",
            now,
        )
    if not description:
        add_finding(
            findings,
            base,
            "warning",
            "Missing description",
            "The alert may lack enough context for recipients to understand the hazard.",
            now,
        )
    if not instruction and urgency.lower() == "immediate":
        add_finding(
            findings,
            base,
            "warning",
            "Immediate alert lacks separate CAP instruction field",
            "The separate CAP instruction field is absent. Review the full alert text and linked guidance before concluding that protective advice is missing.",
            now,
        )
    if not area_desc:
        add_finding(
            findings,
            base,
            "warning",
            "Missing human-readable target area",
            "Recipients may have difficulty knowing whether the alert applies to them.",
            now,
        )

    expires_dt = parse_time(expires)
    sent_dt = parse_time(sent)
    if expires_dt is not None and sent_dt is not None and expires_dt <= sent_dt:
        add_finding(
            findings,
            base,
            "error",
            "Expiration does not follow sent/effective time",
            "The alert appears to expire before or when it becomes effective.",
            now,
        )

    if instruction:
        sentences = [s.strip() for s in re.split(r"[.!?]+", instruction) if s.strip()]
        max_words = max((len(s.split()) for s in sentences), default=0)
        if max_words > 30:
            add_finding(
                findings,
                base,
                "advisory",
                "Long sentence in instruction",
                f"At least one instruction sentence has {max_words} words; shorter sentences may reduce cognitive load during emergencies.",
                now,
            )

    return findings


def fetch_active_alerts_with_coverage() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch one bounded NWS response; disclose sampling and response-shape limits.

    `response_complete` means only that every feature in this HTTP response was
    examined, not that the upstream national alert service was exhaustively read.
    This deliberately does not follow next-page links or increase request volume.
    """
    request = Request(
        SOURCE_URL,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/geo+json, application/json",
        },
    )
    with urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"NWS alerts fetch failed: {response.status}")
        data = json.load(response)

    if not isinstance(data, dict) or not isinstance(data.get("features"), list):
        raise RuntimeError("NWS alerts response does not contain a feature list")

    source_features = data["features"]
    inspected = [f for f in source_features[:MAX_ALERTS] if isinstance(f, dict)]
    invalid = sum(not isinstance(f, dict) for f in source_features)
    pagination = data.get("pagination")
    has_next = isinstance(pagination, dict) and bool(pagination.get("next"))
    omitted = len(source_features) - len(inspected)
    partial = bool(omitted or has_next)
    coverage = {
        "coverageStatus": "partial" if partial else "response_complete",
        "sourceRecordsReturned": len(source_features),
        "recordsNotInspected": omitted,
        "recordsBeyondLimit": max(0, len(source_features) - MAX_ALERTS),
        "invalidSourceRecords": invalid,
        "hasNextPage": has_next,
    }
    return inspected, coverage


def fetch_active_alerts() -> list[dict[str, Any]]:
    """Backward-compatible list-only API; main() uses coverage-aware fetch."""
    features, _coverage = fetch_active_alerts_with_coverage()
    return features


def build_report(
    features: list[dict[str, Any]], now: str, coverage: dict[str, Any] | None = None
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    for feature in features:
        findings.extend(audit_feature(feature, now))

    generated = len(findings)
    findings = findings[:MAX_FINDINGS]
    counts = Counter(item["severity"] for item in findings)
    if coverage is None:
        coverage = {"coverageStatus": "unknown"}
    return {
        "schemaVersion": 1,
        "runAt": now,
        "source": SOURCE_URL,
        "alertsChecked": len(features),
        **coverage,
        "findingsCount": len(findings),
        "findingsGenerated": generated,
        "findingsNotReported": generated - len(findings),
        "bySeverity": {
            "error": counts.get("error", 0),
            "warning": counts.get("warning", 0),
            "advisory": counts.get("advisory", 0),
        },
        "findings": findings,
    }


def write_report(report: dict[str, Any], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    runs_dir = output_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    payload = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    latest = output_dir / "latest.json"
    run_date = report["runAt"][:10]
    archive = runs_dir / f"{run_date}.json"
    latest.write_text(payload, encoding="utf-8")
    archive.write_text(payload, encoding="utf-8")
    return latest, archive


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir",
        default="runtime/cap-daily-audit",
        help="Directory for the latest report and dated run receipts.",
    )
    args = parser.parse_args()

    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    features, coverage = fetch_active_alerts_with_coverage()
    report = build_report(features, now, coverage)
    latest, archive = write_report(report, Path(args.output_dir))

    print(
        json.dumps(
            {
                "status": "ok" if report["coverageStatus"] == "response_complete" and not report["findingsNotReported"] else "partial",
                "coverageStatus": report["coverageStatus"],
                "recordsNotInspected": report.get("recordsNotInspected"),
                "findingsNotReported": report["findingsNotReported"],
                "runAt": report["runAt"],
                "alertsChecked": report["alertsChecked"],
                "findingsCount": report["findingsCount"],
                "bySeverity": report["bySeverity"],
                "latest": str(latest),
                "archive": str(archive),
            },
            sort_keys=True,
        )
    )
    if report["coverageStatus"] != "response_complete" or report["findingsNotReported"]:
        print("::warning::CAP audit is partial; inspect the durable receipt before treating findings as complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
