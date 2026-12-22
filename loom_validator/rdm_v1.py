"""Draft RDM-1.0 graph validator.

This validator is deliberately separate from the legacy repository validator.
It validates only records explicitly serialized under schemas/rdm-v1 and does
not migrate or reinterpret legacy YAML.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import jsonschema
from jsonschema import Draft7Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas" / "rdm-v1"

SCHEMA_BY_KIND = {
    "inquiry": "request", "research_protocol": "protocol", "source": "source",
    "evidence": "evidence", "observation": "observation", "claim": "claim",
    "verification": "verification", "review": "review", "diagnostic": "diagnostic",
    "artifact": "artifact", "correction": "correction", "event": "event", "actor": "actor",
}

# (field, expected object kind, array-valued)
REFERENCE_FIELDS = {
    "inquiry": [("created_by", "actor", False), ("related_protocols", "research_protocol", True),
                ("related_sources", "source", True), ("related_evidence", "evidence", True),
                ("related_claims", "claim", True), ("supersedes", "inquiry", False)],
    "research_protocol": [("created_by", "actor", False), ("request_id", "inquiry", False),
                          ("supersedes", "research_protocol", False)],
    "source": [("created_by", "actor", False)],
    "evidence": [("created_by", "actor", False), ("source_id", "source", False),
                 ("extracted_by", "actor", False), ("human_reexamination_event_id", "event", False)],
    "observation": [("created_by", "actor", False), ("created_by_actor", "actor", False),
                    ("evidence_ids", "evidence", True), ("supersedes", "observation", False)],
    "claim": [("created_by", "actor", False), ("protocol_id", "research_protocol", False),
              ("evidence_ids", "evidence", True), ("contradictory_evidence_ids", "evidence", True),
              ("contradiction_resolution_evidence_ids", "evidence", True), ("supersedes", "claim", False)],
    "verification": [("created_by", "actor", False), ("claim_id", "claim", False),
                     ("evidence_ids", "evidence", True), ("assessed_by", "actor", False),
                     ("supersedes", "verification", False), ("recorded_event_id", "event", False)],
    "review": [("created_by", "actor", False), ("reviewer_id", "actor", False),
               ("approval_event_id", "event", False)],
    "diagnostic": [("created_by", "actor", False), ("supersedes", "diagnostic", False)],
    "artifact": [("created_by", "actor", False), ("approval_review_id", "review", False),
                 ("approval_event_id", "event", False), ("supersedes", "artifact", False)],
    "correction": [("created_by", "actor", False), ("authorized_by", "actor", False),
                   ("approval_review_id", "review", False), ("approval_event_id", "event", False)],
    "event": [("created_by", "actor", False), ("actor_id", "actor", False),
              ("previous_event_id", "event", False), ("correction_id", "correction", False)],
    "actor": [("created_by", "actor", False), ("supersedes", "actor", False)],
}

POLYMORPHIC_FIELDS = {
    "review": ("target_object_ids",),
    "artifact": ("dependency_object_ids",),
    "correction": ("target_object_id", "replacement_object_id", "affected_object_ids"),
    "event": ("target_object_id", "input_object_ids"),
}

def _load_schema(kind: str) -> dict[str, Any]:
    path = SCHEMA_DIR / f"{kind}.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return schema

def validate_record(record: dict[str, Any]) -> list[str]:
    kind = record.get("type")
    schema_name = SCHEMA_BY_KIND.get(kind)
    if not schema_name:
        return [f"unsupported or missing object type: {kind!r}"]
    errors = sorted(Draft7Validator(_load_schema(schema_name), format_checker=FormatChecker()).iter_errors(record),
                    key=lambda e: list(e.absolute_path))
    return [f"{'.'.join(map(str, e.absolute_path)) or '$'}: {e.message}" for e in errors]

def _poly_ids(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, str)]
    return []

def validate_graph(records: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(records):
        object_id = record.get("id")
        if not isinstance(object_id, str):
            errors.append(f"record[{index}] has no string id")
            continue
        if object_id in by_id:
            errors.append(f"duplicate object id: {object_id}")
        else:
            by_id[object_id] = record
        errors.extend(f"{object_id}: {err}" for err in validate_record(record))

    for object_id, record in by_id.items():
        kind = record.get("type")
        if kind not in SCHEMA_BY_KIND:
            continue
        if record.get("created_at") and record.get("recorded_at"):
            if record["created_at"] > record["recorded_at"]:
                errors.append(f"{object_id}: created_at is after recorded_at")
        for field, expected_kind, is_array in REFERENCE_FIELDS.get(kind, []):
            values = record.get(field)
            if values is None:
                continue
            for ref_id in values if is_array else [values]:
                target = by_id.get(ref_id)
                if target is None:
                    errors.append(f"{object_id}: dangling {field} reference {ref_id!r}")
                elif target.get("type") != expected_kind:
                    errors.append(f"{object_id}: {field} reference {ref_id!r} has type {target.get('type')!r}, expected {expected_kind!r}")
                elif expected_kind != "actor" and target.get("case_id") != record.get("case_id"):
                    errors.append(f"{object_id}: {field} crosses case boundary to {ref_id!r}")

        for field in POLYMORPHIC_FIELDS.get(kind, ()):
            for ref_id in _poly_ids(record.get(field)):
                target = by_id.get(ref_id)
                if target is None:
                    errors.append(f"{object_id}: dangling {field} reference {ref_id!r}")
                elif target.get("case_id") != record.get("case_id") and target.get("type") != "actor":
                    errors.append(f"{object_id}: {field} crosses case boundary to {ref_id!r}")

        if kind == "diagnostic":
            for item in record.get("supporting_claims", []):
                ref_id = item.get("claim_id")
                target = by_id.get(ref_id)
                if target is None or target.get("type") != "claim":
                    errors.append(f"{object_id}: invalid supporting claim reference {ref_id!r}")

        if kind == "event":
            target = by_id.get(record.get("target_object_id"))
            expected = record.get("target_object_type")
            if target is not None:
                actual = target.get("type")
                if actual != expected:
                    errors.append(f"{object_id}: target_object_type {expected!r} does not match target type {actual!r}")

    seen_sequences: set[tuple[str, int]] = set()
    for record in by_id.values():
        if record.get("type") == "event" and isinstance(record.get("sequence"), int):
            key = (record.get("case_id", ""), record["sequence"])
            if key in seen_sequences:
                errors.append(f"{record['id']}: duplicate event sequence {key[1]} in case {key[0]}")
            seen_sequences.add(key)
    return errors

def load_fixture(path: Path | None = None) -> list[dict[str, Any]]:
    path = path or ROOT / "tests" / "fixtures" / "rdm-v1" / "valid_minimal_graph.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return list(data.values())

if __name__ == "__main__":
    failures = validate_graph(load_fixture())
    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print("RDM v1 fixture graph passed structural and reference validation.")
