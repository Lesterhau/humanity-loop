#!/usr/bin/env python3
"""Validate the machine action ledger and its human-readable identity mirror.

Status and outcome descriptions in the mirror are human prose, not a
machine-readable schema or evidence of impact. Compare stable identity fields
only. Validation does not authenticate assertions or authorize action.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_FIELDS = ("id", "date", "category", "status", "scope", "action", "outcome")
REQUIRED = set(TEXT_FIELDS) | {"replicable"}
ACTION_ID = re.compile(r"HL-(?:[0-9]{3}|[1-9][0-9]{3,})\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
MIRROR_HEADING = re.compile(r"## (HL-[0-9]+) — ([0-9]{4}-[0-9]{2}-[0-9]{2}) — (.+)\Z")


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_constant(_value):
    raise ValueError("nonfinite JSON constant")


def check_identity(action_id, day):
    if not ACTION_ID.fullmatch(action_id) or action_id == "HL-000":
        raise ValueError("invalid action ID")
    if not DATE.fullmatch(day):
        raise ValueError("invalid action date")
    try:
        date.fromisoformat(day)
    except ValueError:
        raise ValueError("invalid action date") from None


def read_actions(text):
    rows = {}
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line, object_pairs_hook=unique_object,
                              parse_constant=reject_constant)
            if not isinstance(item, dict):
                raise ValueError("action must be an object")
            if REQUIRED - item.keys():
                raise ValueError("missing required action fields")
            for field in TEXT_FIELDS:
                value = item[field]
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"invalid or empty required field: {field}")
            if type(item["replicable"]) is not bool:
                raise ValueError("replicable must be a JSON boolean")
            action_id = item["id"]
            check_identity(action_id, item["date"])
            if action_id in rows:
                raise ValueError("duplicate action ID")
            rows[action_id] = (item["date"], item["category"])
        except ValueError as exc:
            raise ValueError(f"actions.jsonl line {number}: {exc}") from None
    if not rows:
        raise ValueError("actions.jsonl contains no actions")
    return rows


def read_mirror(text):
    rows = {}
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.startswith("## HL-"):
            continue
        match = MIRROR_HEADING.fullmatch(line)
        if not match:
            raise ValueError(f"ACTION-LEDGER.md line {number}: invalid action heading")
        action_id, day, category = match.groups()
        try:
            check_identity(action_id, day)
            if not category.strip():
                raise ValueError("empty action category")
            if action_id in rows:
                raise ValueError("duplicate action heading")
            rows[action_id] = (day, category)
        except ValueError as exc:
            raise ValueError(f"ACTION-LEDGER.md line {number}: {exc}") from None
    if not rows:
        raise ValueError("ACTION-LEDGER.md contains no action headings")
    return rows


def validate(ledger_text, mirror_text):
    actions = read_actions(ledger_text)
    mirror = read_mirror(mirror_text)
    if actions != mirror:
        missing = len(actions.keys() - mirror.keys())
        extra = len(mirror.keys() - actions.keys())
        changed = sum(actions[k] != mirror[k] for k in actions.keys() & mirror.keys())
        raise ValueError(f"action mirror mismatch: {missing} missing, {extra} extra, {changed} identity differences")
    return len(actions)


def self_test():
    row = {"id": "HL-001", "date": "2026-12-01", "category": "fictional",
           "status": "prepared", "scope": "offline", "action": "Synthetic",
           "outcome": "No external action", "replicable": False}
    good = json.dumps(row)
    mirror = "## HL-001 — 2026-12-01 — fictional\n**Status:** prose differs\n"
    assert validate(good, mirror) == 1
    assert validate(json.dumps({**row, "replicable": True, "lesson": "Optional"}), mirror) == 1
    bad_ledgers = ["", "[]", "null", "{}", good + "\n" + good,
                   good[:-1] + ', "replicable": true}', good[:-1] + ', "x":NaN}']
    for field, value in (("id", ""), ("id", "HL-000"), ("id", "HL-01"),
                         ("id", "HL-0001"), ("id", 1), ("date", "2026-02-30"),
                         ("date", "20261201"), ("status", " "), ("action", ""),
                         ("outcome", None), ("scope", []), ("category", False),
                         ("replicable", "false"), ("replicable", 0)):
        bad_ledgers.append(json.dumps({**row, field: value}))
    for bad in bad_ledgers:
        try:
            validate(bad, mirror)
        except ValueError:
            pass
        else:
            raise AssertionError("Malformed action ledger accepted")
    for bad in ("", mirror + mirror, mirror.replace("HL-001", "HL-002"),
                mirror.replace("2026-12-01", "2026-12-02"),
                mirror.replace("fictional", "different"),
                "## HL-001 — 2026-12-01",
                mirror + "## HL-002 — 2026-12-02 — fictional"):
        try:
            validate(good, bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Malformed or divergent mirror accepted")
    print("PASS: action schema, duplicate keys, dates, literal booleans and mirror identity")


def main(argv):
    if argv == ["--self-test"]:
        self_test()
        return 0
    if argv:
        print("Usage: validate_ledger.py [--self-test]", file=sys.stderr)
        return 2
    try:
        count = validate((ROOT / "actions.jsonl").read_text(encoding="utf-8"),
                         (ROOT / "ACTION-LEDGER.md").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Invalid action ledger: {exc}", file=sys.stderr)
        return 1
    print(f"validated {count} Humanity Loop actions")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
