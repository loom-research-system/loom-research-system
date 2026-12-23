"""Dry-run publication interface validation for Project Loom.

This module implements deterministic document hashing, the SRCVAL event envelope,
and the Manifest/inventory derivation checks that can be performed against an
RDM record snapshot. It does not claim full G1/S9 conformance; the unresolved
RDM Event, Review, and preservation adapters are documented separately.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any

from jsonschema import Draft7Validator

from loom_validator.selection_expression import SelectionExpressionError, evaluate_expression

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas" / "publication-v1"
MANIFEST_ID_RE = re.compile(r"^MANIFEST-([A-Z0-9]+)-([0-9]{3,})$")
SHA256_RE = re.compile(r"^sha256:[a-f0-9]{64}$")

EVENT_TYPES = {
    "claim_review", "atomicity_review", "triage_decision", "human_examination",
    "promotion", "correction", "demotion", "g2_disposition", "editorial_approval",
    "external_review", "researcher_response", "correction_evaluation", "erratum_notice",
    "superseding_render", "no_change_decision", "hash_verification",
}

MANIFEST_ARRAY_TYPES = {
    "claims": "claim",
    "evidence": "evidence",
    "sources": "source",
    "observations": "observation",
    "events": "event",
}

ID_PREFIX_TYPES = {
    "INQ": "inquiry", "PROT": "research_protocol", "SRC": "source",
    "EVD": "evidence", "OBS": "observation", "CLM": "claim",
    "VER": "verification", "REV": "review", "DIAG": "diagnostic",
    "ART": "artifact", "COR": "correction", "EVT": "event", "ACT": "actor",
}


def _schema(name: str) -> dict[str, Any]:
    schema = json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return schema


def _schema_errors(value: Any, schema_name: str, label: str) -> list[str]:
    validator = Draft7Validator(_schema(schema_name))
    return [
        f"{label}: schema {'.'.join(map(str, error.absolute_path)) or '$'}: {error.message}"
        for error in sorted(validator.iter_errors(value), key=lambda item: list(item.absolute_path))
    ]


def _reject_non_jcs_values(value: Any, path: str = "$") -> None:
    """Enforce the JSON subset used by the frozen publication contracts.

    Contract payloads use ASCII property names and integer counts/versions.
    Floating-point values are rejected rather than serialized with Python-specific
    number formatting. Unicode string values are retained and UTF-8 encoded.
    """
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str) or not key.isascii():
                raise ValueError(f"{path}: JCS contract keys must be ASCII strings")
            _reject_non_jcs_values(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _reject_non_jcs_values(item, f"{path}[{index}]")
    elif isinstance(value, float):
        raise ValueError(f"{path}: floating-point values are outside the publication contract subset")
    elif value is not None and not isinstance(value, (str, int, bool)):
        raise ValueError(f"{path}: unsupported canonical JSON value {type(value).__name__}")


def canonical_json_bytes(value: Any) -> bytes:
    """Serialize the contract's canonical JSON subset as UTF-8 bytes."""
    _reject_non_jcs_values(value)
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def canonical_sha256(value: dict[str, Any], hash_field: str | None = None) -> str:
    payload = dict(value)
    if hash_field is not None:
        payload.pop(hash_field, None)
    return "sha256:" + hashlib.sha256(canonical_json_bytes(payload)).hexdigest()


def bytes_sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        return None
    return parsed


def validate_event_chain(events: list[dict[str, Any]]) -> list[str]:
    """Validate the SRCVAL v1.0.2 append-only event envelope in supplied chain order."""
    errors: list[str] = []
    if not events:
        return ["G1-HIST-01: event log must contain exactly one genesis event; found none"]
    seen: set[str] = set()
    previous_hash: str | None = None
    genesis_count = 0

    for index, event in enumerate(events):
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id:
            errors.append(f"G1-HIST-01: event at chain index {index} has no event_id")
            continue
        if event_id in seen:
            errors.append(f"G1-HIST-01: duplicate event identifier {event_id}")
        seen.add(event_id)

        required = ("event_type", "actor", "timestamp", "references", "rationale", "prev_event_hash", "event_hash")
        missing = [field for field in required if field not in event]
        if missing:
            errors.append(f"G1-HIST-01: {event_id} missing event fields: {', '.join(missing)}")
            continue
        if event["event_type"] not in EVENT_TYPES:
            errors.append(f"G1-HIST-01: {event_id} has unknown event_type {event['event_type']!r}")
        if not isinstance(event["actor"], str) or not event["actor"]:
            errors.append(f"G1-HIST-01: {event_id} has invalid actor")
        if _parse_utc(event["timestamp"]) is None:
            errors.append(f"G1-HIST-01: {event_id} timestamp must be an RFC3339 UTC instant")

        refs = event["references"]
        if not isinstance(refs, list):
            errors.append(f"G1-HIST-01: {event_id} references must be an array")
        else:
            keys = [(str(ref.get("target_type", "")), str(ref.get("target_id", ""))) for ref in refs if isinstance(ref, dict)]
            if len(keys) != len(refs):
                errors.append(f"G1-HIST-01: {event_id} contains a malformed typed reference")
            if keys != sorted(keys):
                errors.append(f"G1-HIST-01: {event_id} references are not in target_type/target_id order")
            for ref in refs:
                if not isinstance(ref, dict) or not isinstance(ref.get("target_type"), str) or not isinstance(ref.get("target_id"), str):
                    errors.append(f"G1-HIST-01: {event_id} contains a malformed typed reference")

        previous = event["prev_event_hash"]
        if index == 0:
            if previous is not None:
                errors.append(f"G1-HIST-01: first event {event_id} must be the sole genesis with prev_event_hash null")
            else:
                genesis_count += 1
        else:
            if previous is None:
                genesis_count += 1
                errors.append(f"G1-HIST-01: non-genesis event {event_id} has null prev_event_hash")
            elif previous != previous_hash:
                errors.append(f"G1-HIST-01: {event_id} prev_event_hash does not match immediately preceding event")

        supplied_hash = event["event_hash"]
        if not isinstance(supplied_hash, str) or not SHA256_RE.fullmatch(supplied_hash):
            errors.append(f"G1-HIST-01: {event_id} event_hash is not a lowercase SHA-256 value")
        else:
            try:
                computed = canonical_sha256(event, "event_hash")
                if computed != supplied_hash:
                    errors.append(f"G1-HIST-01: {event_id} event_hash does not match canonical payload")
            except ValueError as exc:
                errors.append(f"G1-HIST-01: {event_id} cannot be canonically serialized: {exc}")
        previous_hash = supplied_hash if isinstance(supplied_hash, str) else None

    if genesis_count != 1:
        errors.append(f"G1-HIST-01: event log must contain exactly one genesis event; found {genesis_count}")
    return errors


def _id_type(object_id: str) -> str | None:
    prefix = object_id.split("-", 1)[0] if isinstance(object_id, str) else ""
    return ID_PREFIX_TYPES.get(prefix)


def _ordered_ids(values: Any, label: str, errors: list[str]) -> None:
    if not isinstance(values, list):
        return
    if any(not isinstance(value, str) for value in values):
        errors.append(f"{label}: all identifiers must be strings")
        return
    if values != sorted(values, key=lambda value: value.encode("utf-8")):
        errors.append(f"{label}: identifiers are not in byte-wise ascending order")
    if len(values) != len(set(values)):
        errors.append(f"{label}: duplicate identifier")


def _scope_counts(claim_ids: list[str], by_id: dict[str, dict[str, Any]]) -> dict[str, int]:
    return {
        "unresolved_count": sum(by_id[item].get("epistemic_status") == "unresolved" for item in claim_ids),
        "contested_count": sum(by_id[item].get("epistemic_status") == "contested" for item in claim_ids),
        "contradicted_count": sum(by_id[item].get("epistemic_status") == "contradicted" for item in claim_ids),
    }


def validate_manifest_inventory(
    manifest: dict[str, Any],
    inventory: dict[str, Any],
    records: list[dict[str, Any]],
    manifest_id: str,
) -> list[str]:
    """Validate the Manifest/inventory pair against a complete RDM case snapshot.

    The records argument must contain every case record at manifest.records_head;
    global Actor records may also be supplied. This routine re-executes both
    recorded selection expressions with the existing bounded expression engine.
    """
    if not isinstance(manifest, dict) or not isinstance(inventory, dict) or not isinstance(records, list):
        return ["G1-INV-01: Manifest, inventory, and records must be object/object/array inputs"]
    errors = _schema_errors(manifest, "manifest.schema.json", "Manifest")
    errors.extend(_schema_errors(inventory, "case-scope-inventory.schema.json", "Inventory"))
    if errors:
        return errors
    if any(not isinstance(record, dict) for record in records):
        return ["G1-INV-01: every snapshot record must be an object"]
    match = MANIFEST_ID_RE.fullmatch(manifest_id or "")
    if match is None:
        errors.append("G1-INV-01: Manifest identity must use MANIFEST-{CASE}-{NNN}")
    elif match.group(1) != inventory.get("case_id"):
        errors.append("G1-INV-01: Manifest filename case token does not match inventory.case_id")

    try:
        actual_inventory_hash = canonical_sha256(inventory, "inventory_hash")
        if inventory.get("inventory_hash") != actual_inventory_hash:
            errors.append("G1-INV-01: inventory_hash does not match canonical inventory payload")
    except ValueError as exc:
        errors.append(f"G1-INV-01: inventory cannot be canonically serialized: {exc}")

    try:
        actual_manifest_hash = canonical_sha256(manifest)
    except ValueError as exc:
        actual_manifest_hash = None
        errors.append(f"G1-MAN-01: Manifest cannot be canonically serialized: {exc}")

    if manifest.get("records_head") != inventory.get("records_head"):
        errors.append("G1-INV-01: Manifest records_head differs from inventory records_head")
    if manifest.get("case_scope_inventory", {}).get("case_id") != inventory.get("case_id"):
        errors.append("G1-INV-01: Manifest case_scope_inventory.case_id differs from inventory")
    if manifest.get("case_scope_inventory", {}).get("inventory_version") != inventory.get("inventory_version"):
        errors.append("G1-INV-01: Manifest inventory_version differs from inventory")
    if manifest.get("case_scope_inventory", {}).get("inventory_hash") != inventory.get("inventory_hash"):
        errors.append("G1-INV-01: Manifest inventory_hash differs from inventory")
    if manifest.get("case_scope_inventory", {}).get("scope_definition_ref") != inventory.get("scope_definition", {}).get("rule_id"):
        errors.append("G1-INV-01: Manifest scope_definition_ref does not resolve to inventory scope rule_id")

    by_id: dict[str, dict[str, Any]] = {}
    for record in records:
        object_id = record.get("id")
        if isinstance(object_id, str):
            if object_id in by_id:
                errors.append(f"G1-INV-01: duplicate record id in snapshot: {object_id}")
            by_id[object_id] = record

    case_id = inventory.get("case_id")
    case_records = [
        record for record in records
        if record.get("case_id") == case_id and record.get("type") != "actor"
    ]
    case_records.sort(key=lambda record: record.get("id", "").encode("utf-8"))
    inventory_record_ids = [item.get("record_id") for item in inventory.get("records", []) if isinstance(item, dict)]
    _ordered_ids(inventory_record_ids, "G1-INV-01 inventory.records", errors)
    snapshot_ids = [record.get("id") for record in case_records]
    if inventory_record_ids != snapshot_ids:
        errors.append("G1-INV-01: inventory membership differs from complete case snapshot")

    claim_records = [record for record in case_records if record.get("type") == "claim"]
    claim_records.sort(key=lambda record: record["id"].encode("utf-8"))
    claim_ids = [record["id"] for record in claim_records]
    inventory_claims = inventory.get("claims", [])
    inventory_claim_ids = [item.get("claim_id") for item in inventory_claims if isinstance(item, dict)]
    _ordered_ids(inventory_claim_ids, "G1-INV-01 inventory.claims", errors)

    snapshot = {
        "records": case_records,
        "claims": claim_records,
        "evidence": sorted([r for r in case_records if r.get("type") == "evidence"], key=lambda r: r["id"].encode("utf-8")),
        "sources": sorted([r for r in case_records if r.get("type") == "source"], key=lambda r: r["id"].encode("utf-8")),
        "observations": sorted([r for r in case_records if r.get("type") == "observation"], key=lambda r: r["id"].encode("utf-8")),
    }
    scope_rule = inventory.get("scope_definition", {})
    claim_rule = inventory.get("claim_association_rule", {})
    try:
        reproduced_records = [
            record["id"] for record in case_records
            if evaluate_expression(scope_rule["selection_expression"], {**snapshot, **record})
        ]
        reproduced_claims = [
            record["id"] for record in claim_records
            if evaluate_expression(claim_rule["selection_expression"], {**snapshot, **record})
        ]
        if reproduced_records != inventory_record_ids:
            errors.append("G1-INV-01: scope selection_expression does not reproduce inventory.records")
        if reproduced_claims != inventory_claim_ids:
            errors.append("G1-INV-01: claim_association_rule selection_expression does not reproduce inventory.claims")
    except (KeyError, SelectionExpressionError, TypeError) as exc:
        errors.append(f"G1-INV-01: selection expression cannot be executed: {exc}")

    inventory_claim_by_id = {
        item.get("claim_id"): item for item in inventory_claims if isinstance(item, dict)
    }
    for claim in claim_records:
        item = inventory_claim_by_id.get(claim["id"])
        if item is None:
            continue
        category = item.get("selection_category")
        if category not in {"rendered", "excluded_from_rendered", "outside_declared_scope"}:
            errors.append(f"G1-SEL-01: {claim['id']} has invalid selection category")
        if category == "excluded_from_rendered" and not item.get("exclusion_reason"):
            errors.append(f"G1-SEL-01: {claim['id']} exclusion lacks a reason")
        if category == "outside_declared_scope" and not item.get("scope_rationale"):
            errors.append(f"G1-SEL-01: {claim['id']} outside-scope disposition lacks scope_rationale")

    for item in inventory.get("records", []):
        if not isinstance(item, dict):
            continue
        object_id = item.get("record_id")
        record = by_id.get(object_id)
        if record is None:
            continue
        states = item.get("states", {})
        if record.get("type") == "claim":
            expected = {
                "workflow_status": record.get("status"),
                "epistemic_status": record.get("epistemic_status"),
                "verification_level": record.get("verification_level"),
                "promotion_stage": record.get("promotion_stage"),
            }
            if states != expected:
                errors.append(f"G1-INV-01: {object_id} inventory state vector differs from Claim record")
        elif states != {}:
            errors.append(f"G1-INV-01: non-Claim {object_id} must not carry PL-307 Claim dimensions")

    rendered_ids = sorted(
        [item["claim_id"] for item in inventory_claims if item.get("selection_category") == "rendered"],
        key=lambda value: value.encode("utf-8"),
    )
    excluded = sorted(
        [item for item in inventory_claims if item.get("selection_category") == "excluded_from_rendered"],
        key=lambda item: item["claim_id"].encode("utf-8"),
    )
    outside = [item for item in inventory_claims if item.get("selection_category") == "outside_declared_scope"]
    manifest_claims = manifest.get("claims", [])
    _ordered_ids(manifest_claims, "G1-SEL-01 Manifest claims", errors)
    if manifest_claims != rendered_ids:
        errors.append("G1-SEL-01: Manifest claims do not equal inventory rendered Claim set")

    expected_exclusions = [
        {
            "claim_id": item["claim_id"],
            "reason": item.get("exclusion_reason"),
            "disposition": "excluded_from_rendered",
        }
        for item in excluded
    ]
    if manifest.get("claim_exclusions") != expected_exclusions:
        errors.append("G1-SEL-01: Manifest claim_exclusions do not exactly match inventory exclusions and reasons")
    if any(item.get("claim_id") in manifest_claims for item in outside):
        errors.append("G1-SEL-01: outside_declared_scope Claim appears in Manifest claims")

    for field, expected_type in MANIFEST_ARRAY_TYPES.items():
        values = manifest.get(field, [])
        if field != "events":
            _ordered_ids(values, f"G1-MAN-01 Manifest {field}", errors)
        for object_id in values:
            record = by_id.get(object_id)
            if record is None:
                errors.append(f"G1-MAN-01: {field} reference {object_id!r} does not resolve at records_head")
            elif record.get("type") != expected_type:
                errors.append(f"G1-MAN-01: {field} reference {object_id!r} has type {record.get('type')!r}, expected {expected_type!r}")
            elif record.get("case_id") != case_id:
                errors.append(f"G1-MAN-01: {field} reference {object_id!r} crosses case boundary")
        if field == "events":
            sequences = [by_id[item].get("sequence") for item in values if item in by_id]
            if sequences != sorted(sequences):
                errors.append("G1-HIST-01: Manifest events[] does not preserve event chain sequence order")

    for field, epistemic_value in (
        ("declared_unresolved", "unresolved"),
        ("declared_contested", "contested"),
        ("declared_contradicted", "contradicted"),
    ):
        _ordered_ids(manifest.get(field, []), f"G1-MAN-01 Manifest {field}", errors)
        expected = sorted(
            [claim_id for claim_id in rendered_ids if by_id.get(claim_id, {}).get("epistemic_status") == epistemic_value],
            key=lambda value: value.encode("utf-8"),
        )
        if manifest.get(field, []) != expected:
            errors.append(f"G1-MAN-01: {field} does not declare the rendered Claim set with epistemic_status={epistemic_value}")

    expected_case_counts = _scope_counts(inventory_claim_ids, by_id)
    expected_rendered_counts = _scope_counts(rendered_ids, by_id)
    if manifest.get("case_scope_summary") != expected_case_counts:
        errors.append("G1-INV-01: case_scope_summary differs from recomputed Claim epistemic-status counts")
    if manifest.get("rendered_scope_summary") != expected_rendered_counts:
        errors.append("G1-INV-01: rendered_scope_summary differs from recomputed Claim epistemic-status counts")

    # S7: derive complete closure from the snapshot, never from Manifest declarations.
    # S9 preservation-artifact binding is checked when the integrity record exists.
    from loom_validator.dependency_closure_v1 import derive_transitive_dependency_closure
    _closure, closure_errors = derive_transitive_dependency_closure(records, manifest, inventory)
    errors.extend(closure_errors)

    return errors


def validate_manifest_preservation(
    manifest: dict[str, Any],
    sources: list[dict[str, Any]],
    repo_root: str | Path,
) -> tuple[dict[str, Any], dict[str, bytes], list[str]]:
    """Derive and compare the Manifest preservation summary from RDM Sources.

    The supplied Sources must exactly equal Manifest.sources. This validates
    declared preservation bytes, but does not prove that Manifest.sources is
    the complete transitive dependency closure; that is a separate G1-MAN-01
    closure gate.
    """
    from loom_validator.source_preservation_v1 import derive_preservation_summary

    if not isinstance(manifest, dict):
        return {"sources": [], "limitations": []}, {}, ["G1-PRES-01: Manifest must be an object"]
    manifest_source_ids = manifest.get("sources")
    if not isinstance(manifest_source_ids, list) or any(not isinstance(item, str) for item in manifest_source_ids):
        return {"sources": [], "limitations": []}, {}, ["G1-PRES-01: Manifest.sources must be a string array"]
    if manifest_source_ids != sorted(set(manifest_source_ids), key=lambda value: value.encode("utf-8")):
        return {"sources": [], "limitations": []}, {}, ["G1-PRES-01: Manifest.sources must be unique and byte-wise sorted"]
    summary, preserved_bytes, errors = derive_preservation_summary(
        sources, repo_root, set(manifest_source_ids)
    )
    if manifest.get("preservation_summary") != summary:
        errors.append("G1-PRES-01: Manifest.preservation_summary differs from the derived RDM Source preservation summary")
    return summary, preserved_bytes, errors


def validate_release_integrity(
    integrity: dict[str, Any],
    manifest: dict[str, Any],
    inventory: dict[str, Any],
    final_artifact_bytes: bytes,
    preservation_bytes: dict[str, bytes],
    event_head_hash: str,
    approval_event: dict[str, Any],
    reviewer_package_bytes: bytes | None = None,
    reviewer_package_custody_receipt: dict[str, Any] | None = None,
) -> list[str]:
    """Validate S9 release-integrity bindings for the supplied byte snapshot.

    External-review completeness and editorial judgment remain human responsibilities.
    The approval_event input must already be resolved and authenticated as a human
    editorial approval event by the caller; its candidate hash bindings are checked here.
    """
    if not all(isinstance(value, dict) for value in (integrity, manifest, inventory, approval_event)):
        return ["G1-REL-01: integrity, Manifest, inventory, and approval event must be objects"]
    if not isinstance(final_artifact_bytes, bytes) or not isinstance(preservation_bytes, dict):
        return ["G1-REL-01: final Artifact and preservation inputs must be bytes and an artifact-byte mapping"]
    errors = _schema_errors(integrity, "release-integrity.schema.json", "Release integrity record")
    if errors:
        return errors
    try:
        computed_integrity_hash = canonical_sha256(integrity, "integrity_record_hash")
        if integrity.get("integrity_record_hash") != computed_integrity_hash:
            errors.append("G1-REL-01: integrity_record_hash does not match canonical payload")
    except ValueError as exc:
        errors.append(f"G1-REL-01: integrity record cannot be canonically serialized: {exc}")

    try:
        manifest_hash = canonical_sha256(manifest)
        inventory_hash = canonical_sha256(inventory, "inventory_hash")
    except ValueError as exc:
        return errors + [f"G1-REL-01: bound document cannot be canonically serialized: {exc}"]

    if integrity.get("records_head") != manifest.get("records_head") or integrity.get("records_head") != inventory.get("records_head"):
        errors.append("G1-REL-01: records_head binding mismatch")
    if integrity.get("manifest_hash") != manifest_hash:
        errors.append("G1-REL-01: manifest_hash binding mismatch")
    if integrity.get("case_scope_inventory_hash") != inventory_hash:
        errors.append("G1-REL-01: case_scope_inventory_hash binding mismatch")
    if integrity.get("event_head_hash") != event_head_hash:
        errors.append("G1-REL-01: event_head_hash differs from the verified event-chain head")
    if integrity.get("final_artifact_hash") != bytes_sha256(final_artifact_bytes):
        errors.append("G1-REL-01: final_artifact_hash does not match final Artifact bytes")

    preservation = integrity.get("preservation_artifact_hashes", [])
    artifact_ids = [item.get("artifact_id") for item in preservation if isinstance(item, dict)]
    if artifact_ids != sorted(artifact_ids, key=lambda value: value.encode("utf-8") if isinstance(value, str) else b""):
        errors.append("G1-REL-01: preservation_artifact_hashes are not in artifact_id order")
    if len(artifact_ids) != len(set(artifact_ids)):
        errors.append("G1-REL-01: duplicate preservation artifact binding")
    if set(artifact_ids) != set(preservation_bytes):
        errors.append("G1-REL-01: preservation artifact byte set does not equal the integrity record binding set")
    for item in preservation:
        if not isinstance(item, dict):
            continue
        artifact_id = item.get("artifact_id")
        data = preservation_bytes.get(artifact_id)
        if data is None:
            errors.append(f"G1-REL-01: bound preservation bytes unavailable for {artifact_id!r}")
            continue
        if item.get("artifact_sha256") != bytes_sha256(data):
            errors.append(f"G1-REL-01: preservation artifact hash mismatch for {artifact_id}")
        if item.get("hash_state") == "preservation_unavailable":
            errors.append(f"G1-REL-01: P0/reference-only artifact {artifact_id} cannot be bound as preserved evidence")

    approval_ref = integrity.get("approval_event_ref")
    if approval_event.get("event_id") != approval_ref:
        errors.append("G1-REL-01: approval_event_ref does not resolve to supplied approval event")
    if approval_event.get("approved_manifest_hash") != integrity.get("manifest_hash"):
        errors.append("G1-REL-01: approval event approved_manifest_hash differs from release Manifest hash")
    if approval_event.get("approved_final_artifact_hash") != integrity.get("final_artifact_hash"):
        errors.append("G1-REL-01: approval event approved_final_artifact_hash differs from released Artifact hash")
    if manifest.get("release_class") == "m7_public":
        if approval_event.get("event_type") != "editorial_approval":
            errors.append("G1-REL-01: m7_public approval_event_ref does not identify an editorial_approval event")

    if manifest.get("release_class") == "m7_public":
        receipt = reviewer_package_custody_receipt
        if receipt is None or reviewer_package_bytes is None:
            errors.append("G1-REL-01: m7_public requires reviewer-package custody receipt and retained package bytes")
        else:
            package_hash = bytes_sha256(reviewer_package_bytes)
            if receipt.get("package_sha256") != package_hash:
                errors.append("G1-REL-01: reviewer-package custody receipt digest does not match retained package")
            if receipt.get("package_sha256") != manifest.get("external_review_reference", {}).get("access_package_ref"):
                errors.append("G1-REL-01: reviewer-package custody digest differs from Manifest access_package_ref")
            if receipt.get("event_head_hash") != integrity.get("event_head_hash"):
                errors.append("G1-REL-01: reviewer-package custody receipt event head differs from release event head")
            if not isinstance(receipt.get("custodian_id"), str) or not receipt.get("custodian_id"):
                errors.append("G1-REL-01: reviewer-package custody receipt lacks custodian identity")
            receipt_errors = _schema_errors(receipt, "reviewer-package-custody.schema.json", "Reviewer-package custody receipt")
            errors.extend(receipt_errors)
            if not receipt_errors:
                try:
                    receipt_hash = canonical_sha256(receipt, "receipt_hash")
                    if receipt.get("receipt_hash") != receipt_hash:
                        errors.append("G1-REL-01: reviewer-package custody receipt hash mismatch")
                    if integrity.get("reviewer_package_custody_receipt_hash") != receipt_hash:
                        errors.append("G1-REL-01: release-integrity record does not bind the custody receipt hash")
                    if _parse_utc(receipt.get("received_at")) is None or _parse_utc(integrity.get("generated_at")) is None:
                        errors.append("G1-REL-01: custody receipt and release-integrity timestamps must be UTC instants")
                    elif _parse_utc(receipt["received_at"]) > _parse_utc(integrity["generated_at"]):
                        errors.append("G1-REL-01: custody receipt must precede release-integrity generation")
                except ValueError as exc:
                    errors.append(f"G1-REL-01: custody receipt cannot be canonically serialized: {exc}")
    return errors


def validate_s9_anchor_binding(
    gate_result: dict[str, Any],
    reviewer_package_custody_receipt: dict[str, Any] | None,
    release_integrity: dict[str, Any],
    verified_event_head_hash: str,
    release_class: str,
) -> list[str]:
    """Validate the ordered S9 anchor chain: custody receipt -> integrity -> gate result.

    All anchors bind the same already-verified Event-chain head. The gate result
    hash-binds the release-integrity record; M7 integrity hash-binds custody.
    """
    if not isinstance(gate_result, dict) or not isinstance(release_integrity, dict):
        return ["G1-REL-01: gate result and release-integrity record must be objects"]
    errors = _schema_errors(gate_result, "gate-result.schema.json", "S9 gate result")
    errors.extend(_schema_errors(release_integrity, "release-integrity.schema.json", "Release integrity record"))
    if errors:
        return errors
    try:
        gate_hash = canonical_sha256(gate_result, "gate_result_hash")
        if gate_result.get("gate_result_hash") != gate_hash:
            errors.append("G1-REL-01: gate_result_hash does not match canonical gate-result payload")
        integrity_hash = canonical_sha256(release_integrity, "integrity_record_hash")
        if release_integrity.get("integrity_record_hash") != integrity_hash:
            errors.append("G1-REL-01: integrity_record_hash does not match canonical release-integrity payload")
    except ValueError as exc:
        return errors + [f"G1-REL-01: S9 anchor cannot be canonically serialized: {exc}"]

    expected_head = verified_event_head_hash
    if not isinstance(expected_head, str) or not SHA256_RE.fullmatch(expected_head):
        errors.append("G1-REL-01: supplied Event-chain head is not a lowercase SHA-256 value")
    for label, anchor in (("gate result", gate_result), ("release-integrity record", release_integrity)):
        if anchor.get("event_head_hash") != expected_head:
            errors.append(f"G1-REL-01: {label} does not bind the verified Event-chain head")
    if gate_result.get("release_integrity_hash") != integrity_hash:
        errors.append("G1-REL-01: gate result does not bind the exact release-integrity record hash")
    if gate_result.get("status") != "passed":
        errors.append("G1-REL-01: S9 gate result is not passed")
    checks = gate_result.get("checks", [])
    check_ids = [item.get("rule_id") for item in checks]
    if len(check_ids) != len(set(check_ids)):
        errors.append("G1-REL-01: gate result contains duplicate rule identifiers")
    failed_checks = [item.get("rule_id") for item in checks if item.get("status") == "failed"]
    if failed_checks:
        errors.append(f"G1-REL-01: passed gate result contains failed checks: {failed_checks}")
    if "G1-REL-01" not in check_ids or not any(item.get("rule_id") == "G1-REL-01" and item.get("status") == "passed" for item in checks):
        errors.append("G1-REL-01: gate result must record a passed G1-REL-01 check")

    integrity_time = _parse_utc(release_integrity.get("generated_at"))
    gate_time = _parse_utc(gate_result.get("evaluated_at"))
    if integrity_time is None or gate_time is None:
        errors.append("G1-REL-01: release-integrity and gate-result timestamps must be UTC instants")
    elif gate_time < integrity_time:
        errors.append("G1-REL-01: gate result must be generated after the release-integrity record")

    if release_class == "m7_public":
        if reviewer_package_custody_receipt is None:
            errors.append("G1-REL-01: m7_public requires reviewer-package custody receipt anchor")
        else:
            receipt = reviewer_package_custody_receipt
            errors.extend(_schema_errors(receipt, "reviewer-package-custody.schema.json", "Reviewer-package custody receipt"))
            try:
                receipt_hash = canonical_sha256(receipt, "receipt_hash")
                if receipt.get("receipt_hash") != receipt_hash:
                    errors.append("G1-REL-01: reviewer-package custody receipt hash mismatch")
                if receipt.get("event_head_hash") != expected_head:
                    errors.append("G1-REL-01: custody receipt does not bind the verified Event-chain head")
                if release_integrity.get("reviewer_package_custody_receipt_hash") != receipt_hash:
                    errors.append("G1-REL-01: release-integrity record does not bind the exact custody receipt hash")
                receipt_time = _parse_utc(receipt.get("received_at"))
                if receipt_time is None or integrity_time is None:
                    errors.append("G1-REL-01: custody receipt and release-integrity timestamps must be UTC instants")
                elif receipt_time > integrity_time:
                    errors.append("G1-REL-01: custody receipt must precede release-integrity generation")
            except ValueError as exc:
                errors.append(f"G1-REL-01: custody receipt cannot be canonically serialized: {exc}")
    return errors


def validate_s9_anchors_against_event_chain(
    events: list[dict[str, Any]],
    gate_result: dict[str, Any],
    reviewer_package_custody_receipt: dict[str, Any] | None,
    release_integrity: dict[str, Any],
    release_class: str,
) -> list[str]:
    """Verify the RDM Event chain, derive its head, then validate all S9 anchors."""
    if not isinstance(events, list) or not events:
        return ["G1-HIST-01: S9 anchor validation requires a non-empty RDM Event chain"]
    if any(not isinstance(event, dict) for event in events):
        return ["G1-HIST-01: every RDM Event must be an object"]
    case_ids = {event.get("case_id") for event in events}
    if len(case_ids) != 1 or None in case_ids:
        return ["G1-HIST-01: S9 Event chain must contain Events from exactly one case"]
    from loom_validator.rdm_v1 import validate_rdm_event_chain
    errors = validate_rdm_event_chain(events)
    ordered = sorted(events, key=lambda item: item.get("sequence", -1))
    head_hash = ordered[-1].get("event_hash")
    if not isinstance(head_hash, str) or not SHA256_RE.fullmatch(head_hash):
        errors.append("G1-HIST-01: verified Event-chain head is not a lowercase SHA-256 value")
    if errors:
        return errors
    return validate_s9_anchor_binding(
        gate_result, reviewer_package_custody_receipt, release_integrity, head_hash, release_class
    )


def validate_manifest_dependency_closure(
    records: list[dict[str, Any]],
    manifest: dict[str, Any],
    inventory: dict[str, Any],
    release_integrity: dict[str, Any] | None = None,
) -> list[str]:
    """Run S7 closure derivation and, when supplied, S9 preservation binding."""
    from loom_validator.dependency_closure_v1 import derive_transitive_dependency_closure

    _closure, errors = derive_transitive_dependency_closure(
        records, manifest, inventory, release_integrity
    )
    return errors
