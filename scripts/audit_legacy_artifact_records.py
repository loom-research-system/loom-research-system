#!/usr/bin/env python3
"""Audit legacy artifacts against their existing schemas without rewriting records."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import jsonschema
import yaml

SCHEMA_BY_PREFIX = {
    "ACT": "actor.schema.yaml",
    "CLM": "claim.schema.yaml",
    "DEP": "dependency.schema.yaml",
    "DIAG": "diagnostic.schema.yaml",
    "EVD": "evidence.schema.yaml",
    "EVT": "provenance-event.schema.yaml",
    "LEV": "mechanism.schema.yaml",
    "MECH": "mechanism.schema.yaml",
    "SRC": "source.schema.yaml",
    "TRANS": "transition.schema.yaml",
}
RDM_COMMON = ("schema_version", "case_id", "record_version", "created_at", "recorded_at", "created_by")


def audit(repo_root: Path) -> dict:
    schema_dir = repo_root / "schemas"
    artifact_root = repo_root / "artifacts"
    schema_cache = {}
    records = []
    duplicate_ids = {}
    type_counts = Counter()
    prefix_counts = Counter()

    for path in sorted(artifact_root.rglob("*.yaml")):
        relative = path.relative_to(repo_root).as_posix()
        prefix = path.stem.split("-", 1)[0]
        prefix_counts[prefix] += 1
        try:
            obj = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        except (OSError, yaml.YAMLError) as exc:
            records.append({"path": relative, "classification": "parse_error", "errors": [str(exc)]})
            continue
        if not isinstance(obj, dict):
            records.append({"path": relative, "classification": "non_object", "errors": ["YAML document is not a mapping"]})
            continue

        object_id = obj.get("id") or obj.get("event_id")
        object_type = obj.get("type")
        if isinstance(object_type, str):
            type_counts[object_type] += 1
        if object_id:
            duplicate_ids.setdefault(str(object_id), []).append(relative)

        schema_name = SCHEMA_BY_PREFIX.get(prefix)
        errors = []
        classification = "legacy_schema_valid"
        if not object_id:
            errors.append("missing id/event_id")
        if prefix == "MANIFEST":
            classification = "unmapped_manifest"
            errors.append("No dedicated legacy Manifest schema is present")
        elif schema_name is None:
            classification = "unmapped_prefix"
            errors.append(f"No legacy schema mapping for filename prefix {prefix}")
        else:
            schema_path = schema_dir / schema_name
            try:
                if schema_name not in schema_cache:
                    schema_cache[schema_name] = yaml.safe_load(schema_path.read_text(encoding="utf-8-sig"))
                    jsonschema.Draft7Validator.check_schema(schema_cache[schema_name])
                validator = jsonschema.Draft7Validator(
                    schema_cache[schema_name], format_checker=jsonschema.FormatChecker())
                for error in sorted(validator.iter_errors(obj), key=lambda e: list(map(str, e.absolute_path))):
                    location = ".".join(map(str, error.absolute_path)) or "<root>"
                    errors.append(f"{location}: {error.message}")
                if errors:
                    classification = "legacy_schema_invalid"
            except (OSError, yaml.YAMLError, jsonschema.SchemaError) as exc:
                classification = "schema_error"
                errors.append(f"{schema_name}: {exc}")

        if prefix == "LEV":
            errors.append("LEV identifier family does not satisfy mechanism.schema.yaml MECH-* ID pattern; preserve ID and require explicit migration disposition")
            classification = "legacy_schema_invalid"

        missing_rdm = [field for field in RDM_COMMON if field not in obj]
        case_inference = {
            "actors": "global_actor_registry",
            "eros-ndaa219": "eros-ndaa219 (directory-derived; requires explicit case registry mapping)",
            "flint": "flint (directory-derived; requires explicit case registry mapping)",
            "ndaa": "ndaa (directory-derived; requires explicit case registry mapping)",
        }.get(path.parent.name, "unresolved")
        filename_id_mismatch = bool(object_id and not path.stem.startswith(str(object_id)))
        records.append({
            "path": relative,
            "filename_prefix": prefix,
            "id": object_id,
            "type": object_type,
            "legacy_schema": schema_name,
            "classification": classification,
            "case_inference": case_inference,
            "filename_id_mismatch": filename_id_mismatch,
            "missing_rdm_v1_common_fields": missing_rdm,
            "errors": errors,
        })

    duplicates = {key: paths for key, paths in duplicate_ids.items() if len(paths) > 1}
    summary = Counter(record["classification"] for record in records)
    return {
        "audit_id": "RDM-LEGACY-AUDIT-001",
        "status": "inventory_and_legacy_schema_audit",
        "normative": False,
        "artifact_yaml_count": len(records),
        "prefix_counts": dict(sorted(prefix_counts.items())),
        "type_counts": dict(sorted(type_counts.items())),
        "classification_counts": dict(sorted(summary.items())),
        "duplicate_ids": duplicates,
        "filename_internal_id_mismatches": [r["path"] for r in records if r.get("filename_id_mismatch")],
        "records_missing_rdm_v1_common_fields": sum(bool(r.get("missing_rdm_v1_common_fields")) for r in records),
        "records": records,
        "limitations": [
            "Directory-derived case inference is provisional, not an asserted historical field.",
            "The audit does not rewrite, normalize, migrate or re-identify any record.",
            "Legacy schema validity is not RDM v1 conformance or semantic correctness.",
            "A missing first-class object file does not prove that no corresponding activity occurred.",
            "File-byte preservation and source hash recomputation are outside this YAML audit.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    parser.add_argument("--strict", action="store_true", help="return non-zero for schema errors, unmapped records or duplicate IDs")
    args = parser.parse_args()
    report = audit(args.repo_root.resolve())
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    failed = bool(report["duplicate_ids"]) or any(
        r["classification"] not in {"legacy_schema_valid"} for r in report["records"])
    return 1 if args.strict and failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
