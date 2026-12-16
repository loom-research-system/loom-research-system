"""Validate persisted inquiry and plan records before workflow commits.

The repository check is intentionally non-vacuous: CI must find at least one
persisted inquiry AND one persisted plan. Unit tests cover generated records in
temporary directories; they do not substitute for persisted-record validation.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
TARGETS = (
    ("inquiries", "research/inquiries", "schemas/inquiry.schema.yaml"),
    ("plans", "research/plans", "schemas/research_plan.schema.yaml"),
)


def main() -> int:
    errors = []
    counts = {}
    for label, relative_dir, relative_schema in TARGETS:
        directory = ROOT / relative_dir
        schema_path = ROOT / relative_schema
        if not schema_path.is_file():
            errors.append(f"{relative_schema}: required schema is missing")
            counts[label] = 0
            continue
        schema = yaml.safe_load(schema_path.read_text(encoding="utf-8"))
        validator = jsonschema.Draft7Validator(
            schema, format_checker=jsonschema.FormatChecker())
        records = sorted(directory.glob("*.json")) if directory.is_dir() else []
        counts[label] = len(records)
        if not records:
            errors.append(
                f"{relative_dir}: no persisted {label} JSON records found; "
                "refusing a vacuous validation pass")
            continue
        for record_path in records:
            try:
                record = json.loads(record_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"{record_path.relative_to(ROOT)}: cannot parse JSON: {exc}")
                continue
            for error in sorted(validator.iter_errors(record),
                                key=lambda e: list(map(str, e.absolute_path))):
                location = ".".join(str(part) for part in error.absolute_path) or "<root>"
                errors.append(
                    f"{record_path.relative_to(ROOT)} [{location}]: {error.message}")

    checked = sum(counts.values())
    if errors:
        print("Research-record validation failed:")
        for error in errors:
            print(f"- {error}")
        print(f"Records discovered: {counts}; total validated: {checked}")
        return 1
    print(f"Validated {counts['inquiries']} inquiry and {counts['plans']} plan JSON records.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
