#!/usr/bin/env python3
"""Offline public WIC income-table crosswalk; no scraping or eligibility decisions.

Usage: python wic-income-table-compare.py canonical.json local.json
Both JSON files require source_url, period, and rows (positive household-size
keys -> periodic income fields). Only complete matching evidence exits 0.
Confirmed differences exit 1; invalid or incomplete evidence exits 2.
"""
import json
import re
import sys
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path

FIELDS = ("hourly", "weekly", "biweekly", "monthly", "annual")
SIZE = re.compile(r"[1-9][0-9]*\Z")
MONEY = re.compile(r"\$?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?\Z")


def money(value):
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise ValueError("Invalid monetary amount")
    try:
        if isinstance(value, str):
            value = value.strip()
            if not MONEY.fullmatch(value):
                raise ValueError("Invalid monetary amount")
            value = value.replace("$", "").replace(",", "")
        amount = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid monetary amount") from exc
    # Bound decimal representation before arithmetic to avoid precision loss,
    # resource exhaustion or nonfinite results on untrusted transcription.
    if (not amount.is_finite() or amount.is_signed()
            or len(amount.as_tuple().digits) > 100
            or abs(amount.as_tuple().exponent) > 100
            or abs(amount.adjusted()) > 100):
        raise ValueError("Invalid or unreasonably large monetary amount")
    return amount


def normalize(table):
    if not isinstance(table, dict):
        raise ValueError("Table must be an object")
    for field in ("source_url", "period"):
        value = table.get(field)
        if not isinstance(value, str) or not value.strip() or value != value.strip():
            raise ValueError(f"Nonempty {field} required")
    rows = table.get("rows")
    if not isinstance(rows, dict):
        raise ValueError("rows must be a household-size-to-values object")
    normalized = {}
    for size, fields in rows.items():
        if not isinstance(size, str) or not SIZE.fullmatch(size):
            raise ValueError("Household size must be a positive integer string")
        if not isinstance(fields, dict):
            raise ValueError("Household-size fields must be an object")
        if set(fields) - set(FIELDS):
            raise ValueError("Unknown income period field")
        normalized[size] = {field: money(value) for field, value in fields.items()}
    return normalized


def compare(canonical, local):
    expected, observed = normalize(canonical), normalize(local)
    if canonical["period"] != local["period"]:
        raise ValueError("Matching, nonempty guideline periods are required")
    findings = []
    if not expected:
        findings.append({"status": "missing_baseline_rows"})
    if not observed:
        findings.append({"status": "missing_observed_rows"})
    for size in sorted(expected.keys() | observed.keys(), key=lambda x: (len(x), x)):
        if size not in expected:
            findings.append({"size": size, "status": "no_baseline"})
            continue
        if size not in observed:
            findings.append({"size": size, "status": "missing_observed_row"})
            continue
        baseline, actual = expected[size], observed[size]
        fields = baseline.keys() | actual.keys()
        if not fields:
            findings.append({"size": size, "status": "missing_fields"})
        for field in FIELDS:
            if field not in fields:
                continue  # No field claimed by either source (outside comparison scope).
            a, b = baseline.get(field), actual.get(field)
            if a is None:
                findings.append({"size": size, "field": field, "status": "missing_baseline"})
            if b is None:
                findings.append({"size": size, "field": field, "status": "missing_observed"})
            if a is not None and b is not None and a != b:
                with localcontext() as ctx:
                    ctx.prec = 210
                    difference = b - a
                findings.append({"size": size, "field": field,
                                 "canonical": str(a), "observed": str(b),
                                 "difference": str(difference), "status": "mismatch"})
    return findings


def exit_status(findings):
    if any(f["status"] != "mismatch" for f in findings):
        return 2
    return 1 if findings else 0


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("Nonfinite JSON number")


def load_table(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_float=Decimal,
                      parse_constant=reject_constant)


def self_test():
    baseline = {"source_url": "https://www.michigan.gov/mdhhs/", "period": "2026-27",
                "rows": {"7": {"hourly": "44.50", "weekly": 1781,
                               "biweekly": 3561, "monthly": 7715, "annual": 92574}}}
    county = {"source_url": "https://www.oaklandcountymi.gov/", "period": "2026-27",
              "rows": {"7": {"hourly": "44.55", "weekly": 1781,
                             "biweekly": 3651, "monthly": 7715, "annual": 92574}}}
    result = compare(baseline, county)
    assert [(x["field"], x["difference"]) for x in result] == [
        ("hourly", "0.05"), ("biweekly", "90")], result
    assert exit_status(result) == 1
    assert compare(baseline, baseline) == []
    assert exit_status([]) == 0
    partial = compare(baseline, {**county, "rows": {"7": {"hourly": "44.55"}}})
    assert exit_status(partial) == 2
    assert any(x["status"] == "mismatch" for x in partial)
    assert any(x["status"] == "missing_observed" for x in partial)
    assert exit_status(compare(baseline, {**county, "rows": {}})) == 2
    assert exit_status(compare({**baseline, "rows": {}}, {**county, "rows": {}})) == 2
    assert exit_status(compare(baseline, {**county, "rows": {"8": {"weekly": 1700}}})) == 2
    assert exit_status(compare(baseline, {**county, "rows": {"7": {}}})) == 2
    minimal = {**baseline, "rows": {"7": {"weekly": 1781}}}
    assert exit_status(compare(minimal, minimal)) == 0
    extra = {**minimal, "rows": {"7": {"weekly": 1781, "annual": 92574}}}
    assert exit_status(compare(minimal, extra)) == 2
    empty = {**baseline, "rows": {"7": {}}}
    assert exit_status(compare(empty, empty)) == 2
    nulls = {**baseline, "rows": {"7": {"weekly": None}}}
    assert exit_status(compare(nulls, nulls)) == 2
    assert money("$1,234.50") == Decimal("1234.50")
    assert money(Decimal("1.2300")) == Decimal("1.2300")
    bad_tables = [{**county, "period": "2025-26"}, {**county, "source_url": " "},
                  {**county, "period": None}, {**county, "rows": None}]
    for size in ("0", "-1", "01", "1.5", "x", ""):
        bad_tables.append({**county, "rows": {size: {"weekly": 1}}})
    bad_tables.extend([{**county, "rows": {"7": []}},
                       {**county, "rows": {"7": {"dayly": 1}}}])
    for value in ("NaN", "Infinity", "-1", "1,2", -1, True, [], {}, float("nan"),
                  Decimal("Infinity"), Decimal("1e1000")):
        bad_tables.append({**county, "rows": {"7": {"weekly": value}}})
    for bad in bad_tables:
        try:
            compare(baseline, bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Malformed evidence must be rejected")
    for raw in ('{"rows":{"7":{},"7":{}}}', '{"weekly":1,"weekly":2}', '{"x":NaN}'):
        try:
            json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
        except ValueError:
            pass
        else:
            raise AssertionError("Duplicate or nonfinite JSON must be rejected")
    print("PASS: complete, mismatch, incomplete coverage and malformed evidence assertions")


def main(argv):
    if argv == ["--self-test"]:
        self_test()
        return 0
    if len(argv) != 2:
        print("Usage: wic-income-table-compare.py canonical.json local.json | --self-test", file=sys.stderr)
        return 2
    try:
        a, b = (load_table(p) for p in argv)
        findings = compare(a, b)
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"canonical_source": a["source_url"], "local_source": b["source_url"],
                      "period": a["period"], "findings": findings}, indent=2))
    return exit_status(findings)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
