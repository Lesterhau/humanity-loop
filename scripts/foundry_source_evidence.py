#!/usr/bin/env python3
"""Source-grounded, cross-border review *candidates* for G3/G4.

All input is operator-supplied untrusted text. No network, account access,
model call, file writes, task claims, approval, or remote verification occurs.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import ipaddress
import re
import urllib.parse
from typing import Any

from triage_node_submission import _url_flags

MAX_OBSERVATIONS = 6
MAX_EXCERPT_CHARS = 700
LANGUAGE_RE = re.compile(r"^[a-z]{2,3}(?:-[A-Za-z]{2,8})?$")
CASE_RE = re.compile(r"^OT-[0-9]{3}$")
ALLOWED_METHODS = {"public_text_retrieval", "public_browser", "official_pdf_text"}
SAFE_STATUSES = {"candidate", "source_blocked", "uncertain"}
SENSITIVE_KEYS = {"access_token", "api_key", "password", "secret", "session", "authorization"}


def utc_timestamp(value: Any, *, now: datetime | None = None) -> datetime:
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError("invalid_observation_time")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("invalid_observation_time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise ValueError("timestamp_must_be_utc")
    if parsed > (now or datetime.now(timezone.utc)):
        raise ValueError("future_observation_refused")
    return parsed


def public_https(url: Any) -> str:
    if not isinstance(url, str) or not 1 <= len(url) <= 800:
        raise ValueError("invalid_public_url")
    if any(ord(char) < 32 or ord(char) == 127 for char in url):
        raise ValueError("control_character_in_source_url")
    if "#" in url:
        raise ValueError("fragment_in_source_url_forbidden")
    try:
        parsed = urllib.parse.urlsplit(url)
        host = (parsed.hostname or "").lower()
        _ = parsed.port  # Force validation of malformed or out-of-range ports.
    except ValueError:
        raise ValueError("invalid_public_url") from None
    if parsed.scheme != "https" or not host or parsed.username or parsed.password:
        raise ValueError("public_https_required")
    if host == "localhost" or host.endswith((".local", ".internal", ".localhost", ".test")):
        raise ValueError("nonpublic_source_forbidden")
    try:
        # Retain Foundry's stricter no-IP-literal rule after DNS/IDNA
        # normalization too, including globally routable numeric hosts.
        numeric_host = host.rstrip(".")
        if ":" not in numeric_host:
            numeric_host = numeric_host.encode("idna").decode("ascii").lower().rstrip(".")
        ipaddress.ip_address(numeric_host)
    except UnicodeError:
        raise ValueError("invalid_public_url") from None
    except ValueError:
        pass
    else:
        raise ValueError("numeric_source_host_forbidden")
    if any(key in k.lower() for k,_ in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
           for key in SENSITIVE_KEYS):
        raise ValueError("secret_bearing_url_forbidden")
    # Reuse the canonical offline contributor triage screening. No checking
    # DNS, redirects or source content is implied by this syntactic guard.
    flags = _url_flags(url)
    if "credentials_in_source_url" in flags:
        raise ValueError("public_https_required")
    if "sensitive_query_in_source_url" in flags:
        raise ValueError("secret_bearing_url_forbidden")
    if "nonpublic_source_url" in flags:
        raise ValueError("nonpublic_source_forbidden")
    if flags:
        raise ValueError("invalid_public_url")
    return url


def arithmetic_check(item: Any, *, source_count: int) -> dict[str, Any]:
    if not isinstance(item, dict) or set(item) != {
        "kind", "source_index", "part", "whole", "claimed_percent"
    } or item["kind"] != "percentage":
        raise ValueError("unsupported_arithmetic_claim")
    index = item["source_index"]
    if type(index) is not int or not (0 <= index < source_count):
        raise ValueError("missing_arithmetic_source")
    def number(value: Any) -> Decimal:
        if type(value) not in (int, float, str):
            raise ValueError("invalid_arithmetic_numbers")
        try:
            representation = str(value)
            if len(representation) > 128:
                raise ValueError("invalid_arithmetic_numbers")
            result = Decimal(representation)
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("invalid_arithmetic_numbers") from exc
        if not result.is_finite():
            raise ValueError("invalid_arithmetic_numbers")
        parts = result.as_tuple()
        if len(parts.digits) > 64 or not -64 <= parts.exponent <= 64:
            raise ValueError("invalid_arithmetic_numbers")
        return result

    part, whole, claimed = [number(item[k]) for k in ("part","whole","claimed_percent")]
    if whole <= 0 or part < 0 or part > whole or claimed < 0 or claimed > 100:
        raise ValueError("invalid_arithmetic_range")
    # Use an exact bounded rational so ambient Decimal precision/traps and
    # double rounding near a half-tenth cannot change evidence classification.
    scaled = Fraction(part) * 1000 / Fraction(whole)
    tenths, remainder = divmod(scaled.numerator, scaled.denominator)
    if 2 * remainder >= scaled.denominator:
        tenths += 1
    expected = f"{tenths // 10}.{tenths % 10}"
    mismatch = abs(Fraction(tenths, 10) - Fraction(claimed)) > Fraction(1, 10)
    return {
        "source_index": index,
        "kind": "percentage",
        "part": str(part), "whole": str(whole),
        "claimed_percent": str(claimed),
        "calculated_percent_1dp": str(expected),
        "arithmetic_status": "discrepancy_candidate" if mismatch else "agrees_arithmetically",
        "interpretation": "math only: does not establish the underlying count, data provenance, or a public error",
        "independent_source_verification": False,
    }


def validate_source_packet(raw: Any, task: dict[str, Any], *,
                           now: datetime | None = None) -> dict[str, Any]:
    """Validate input shape and consistency, NOT whether a source was fetched."""
    if not isinstance(raw, dict) or raw.get("schema_version") != 1:
        raise ValueError("unsupported_source_packet")
    if raw.get("task_id") != task.get("task_id"):
        raise ValueError("packet_task_mismatch")
    if not all(k in task for k in ("case_id", "country", "languages")):
        raise ValueError("task_jurisdiction_not_declared")
    if any(raw.get(k) != task[k] for k in ("case_id", "country", "languages")):
        raise ValueError("packet_jurisdiction_mismatch")
    case_id, country = raw.get("case_id"), raw.get("country")
    if not isinstance(case_id, str) or not CASE_RE.fullmatch(case_id):
        raise ValueError("invalid_case_id")
    if not isinstance(country, str) or not re.fullmatch(r"[A-Z]{2}",country):
        raise ValueError("invalid_country")
    languages = raw.get("languages")
    if not isinstance(languages, list) or not 1 <= len(languages) <= 3:
        raise ValueError("invalid_languages")
    if any(not isinstance(x,str) or not LANGUAGE_RE.fullmatch(x) for x in languages):
        raise ValueError("invalid_languages")
    if len(set(languages)) != len(languages):
        raise ValueError("duplicate_language")
    if raw.get("tier") != 0 or type(raw.get("tier")) is not int:
        raise ValueError("tier0_only")
    if raw.get("external_actions") is not False or raw.get("consent_to_publish") is not False:
        raise ValueError("no_external_actions_or_publication")
    if raw.get("review_state") != "pending_independent_review":
        raise ValueError("review_not_preapproved")
    if raw.get("fixture_only") not in (True,False) or type(raw.get("fixture_only")) is not bool:
        raise ValueError("fixture_flag_required")
    observations = raw.get("observations")
    if not isinstance(observations,list) or not 1 <= len(observations) <= MAX_OBSERVATIONS:
        raise ValueError("invalid_observations")
    listed_urls = set(task.get("public_source_urls", []))
    if not listed_urls:
        raise ValueError("task_source_urls_required")
    normalized = []
    for obs in observations:
        if not isinstance(obs,dict) or set(obs) != {
            "source_url","observed_at_utc","method","language","status","excerpt","review_question"
        }:
            raise ValueError("invalid_observation_fields")
        url = public_https(obs["source_url"])
        if url not in listed_urls:
            raise ValueError("source_not_approved_in_task")
        method, language, status = obs["method"],obs["language"],obs["status"]
        if method not in ALLOWED_METHODS:
            raise ValueError("unsupported_observation_method")
        if language not in languages or status not in SAFE_STATUSES:
            raise ValueError("language_or_status_invalid")
        utc_timestamp(obs["observed_at_utc"], now=now)
        excerpt, question=obs["excerpt"],obs["review_question"]
        if not isinstance(excerpt,str) or not 10 <= len(excerpt) <= MAX_EXCERPT_CHARS:
            raise ValueError("invalid_observation_excerpt")
        if not isinstance(question,str) or not 12 <= len(question) <= 350:
            raise ValueError("invalid_review_question")
        if any(x in excerpt.lower() for x in ("-----begin private key-----", "bearer eyj", "api_key=", "password=")):
            raise ValueError("sensitive_excerpt_forbidden")
        normalized.append(dict(obs))
    # A lineage handle is optional for legacy packets, and never a source attestation.
    provenance = raw.get("snapshot_provenance")
    if "snapshot_provenance" in raw:
        if (raw["fixture_only"] or case_id != "OT-013" or not isinstance(provenance,dict)
            or set(provenance) != {"source_url","observed_at_utc","retrieval_method",
                                  "snapshot_canonical_json_sha256","asserted_raw_html_sha256",
                                  "asserted_raw_html_bytes","status"}):
            raise ValueError("invalid_snapshot_provenance")
        if (provenance["retrieval_method"] != "one_explicit_direct_https_get"
            or provenance["status"] != "operator_supplied_archival_lineage_not_independently_verified"):
            raise ValueError("invalid_snapshot_provenance")
        for field in ("snapshot_canonical_json_sha256","asserted_raw_html_sha256"):
            value=provenance[field]
            if not isinstance(value,str) or not re.fullmatch(r"[0-9a-f]{64}",value):
                raise ValueError("invalid_snapshot_provenance")
        size=provenance["asserted_raw_html_bytes"]
        # Match the existing public_source_snapshot.py acquisition ceiling.
        if type(size) is not int or not 0 < size <= 1_500_000:
            raise ValueError("invalid_snapshot_provenance")
        source=public_https(provenance["source_url"])
        utc_timestamp(provenance["observed_at_utc"],now=now)
        if any((obs["source_url"],obs["observed_at_utc"],obs["method"]) !=
               (source,provenance["observed_at_utc"],"public_text_retrieval") for obs in normalized):
            raise ValueError("snapshot_provenance_observation_mismatch")
    # Report gaps without discarding partial packets or treating labels as proof.
    status_priority = {"missing": 0, "source_blocked": 1, "uncertain": 2, "candidate": 3}
    coverage = dict.fromkeys(languages, "missing")
    for obs in normalized:
        language, status = obs["language"], obs["status"]
        if status_priority[status] > status_priority[coverage[language]]:
            coverage[language] = status
    checks=raw.get("arithmetic_checks",[])
    if not isinstance(checks,list) or len(checks)>3:
        raise ValueError("invalid_arithmetic_checks")
    computed=[arithmetic_check(x, source_count=len(normalized)) for x in checks]
    if any(c["arithmetic_status"]=="discrepancy_candidate" for c in computed) and not normalized:
        raise ValueError("missing_source_provenance")
    return {
        "schema_version": 1,
        "task_id":task["task_id"],"case_id":case_id,"country":country,
        "languages":languages,"fixture_only":raw["fixture_only"],
        "review_state":"pending_independent_review",
        "source_claim_status":"operator_supplied_not_independently_verified",
        "externally_verified":False,"eligible_for_win_ledger":False,
        "external_actions":0,"model_calls":0,"new_schedulers":0,
        "observations":normalized,"arithmetic_checks":computed,
        **({"snapshot_provenance":dict(provenance)} if provenance is not None else {}),
        "source_candidate_coverage": coverage,
        "candidate_present_in_every_required_language": all(
            status == "candidate" for status in coverage.values()
        ),
        "language_competence_required":any(x.split("-",1)[0]!="en" for x in languages),
        "note":"Source snippets and timestamps are untrusted operator inputs. Arithmetic checks verify math only. Independent public-source and qualified-language review are prerequisites for accepted outcomes.",
    }
