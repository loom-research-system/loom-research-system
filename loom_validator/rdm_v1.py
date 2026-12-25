"""Draft RDM-1.0 graph validator.

This validator is deliberately separate from the legacy repository validator.
It validates only records explicitly serialized under schemas/rdm-v1 and does
not migrate or reinterpret legacy YAML.
"""
from __future__ import annotations

import hashlib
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

EVENT_TYPE_VALUES = {
    "claim_review", "atomicity_review", "triage_decision", "human_examination",
    "promotion", "correction", "demotion", "g2_disposition", "editorial_approval",
    "external_review", "researcher_response", "correction_evaluation", "erratum_notice",
    "superseding_render", "no_change_decision", "hash_verification",
}
EVENT_TARGET_TYPES = {
    "inquiry": "inquiry", "research_protocol": "research_protocol", "source": "source",
    "evidence": "evidence", "observation": "observation", "claim": "claim",
    "verification": "verification", "review": "review", "diagnostic": "diagnostic",
    "artifact": "artifact", "correction": "correction", "event": "event", "actor": "actor",
}


def _event_envelope(record: dict[str, Any]) -> dict[str, Any]:
    """Project an RDM Event onto the exact SRCVAL v1.0.2 hash envelope."""
    return {
        "event_id": record["id"],
        "event_type": record["event_type"],
        "actor": record["actor_id"],
        "timestamp": record["occurred_at"],
        "references": record["references"],
        "rationale": record["rationale"],
        "prev_event_hash": record["prev_event_hash"],
        "event_hash": record["event_hash"],
    }


def validate_rdm_event_chain(events: list[dict[str, Any]]) -> list[str]:
    """Validate one case's RDM Events against the SRCVAL v1.0.2 hash envelope."""
    errors: list[str] = []
    ordered = sorted(events, key=lambda item: item.get("sequence", -1))
    if not ordered:
        return errors
    sequences = [item.get("sequence") for item in ordered]
    if sequences != list(range(1, len(ordered) + 1)):
        errors.append(f"{ordered[0].get('case_id')}: Event sequence must be contiguous from 1")
    envelopes: list[dict[str, Any]] = []
    for index, event in enumerate(ordered):
        refs = event.get("references", [])
        if not isinstance(refs, list):
            errors.append(f"{event.get('id')}: Event references must be an array")
            continue
        ref_keys: list[tuple[str, str]] = []
        for ref in refs:
            if not isinstance(ref, dict):
                errors.append(f"{event.get('id')}: malformed typed Event reference")
                continue
            target_type, target_id = ref.get("target_type"), ref.get("target_id")
            if target_type not in EVENT_TARGET_TYPES or not isinstance(target_id, str):
                errors.append(f"{event.get('id')}: invalid typed Event reference {ref!r}")
                continue
            ref_keys.append((target_type, target_id))
        if ref_keys != sorted(ref_keys, key=lambda pair: (pair[0].encode("utf-8"), pair[1].encode("utf-8"))):
            errors.append(f"{event.get('id')}: Event references must be byte-wise sorted")
        if len(ref_keys) != len(set(ref_keys)):
            errors.append(f"{event.get('id')}: duplicate typed Event reference")
        target = (event.get("target_object_type"), event.get("target_object_id"))
        if target not in ref_keys:
            errors.append(f"{event.get('id')}: typed references must include the primary target_object")
        input_ids = set(event.get("input_object_ids", []))
        referenced_ids = {target_id for _, target_id in ref_keys}
        if not input_ids.issubset(referenced_ids):
            errors.append(f"{event.get('id')}: typed references omit one or more input_object_ids")
        if index == 0:
            if event.get("previous_event_id") is not None or event.get("prev_event_hash") is not None:
                errors.append(f"{event.get('id')}: genesis Event must have no previous event ID or hash")
        else:
            previous = ordered[index - 1]
            if event.get("previous_event_id") != previous.get("id"):
                errors.append(f"{event.get('id')}: previous_event_id does not match preceding Event")
            if event.get("prev_event_hash") != previous.get("event_hash"):
                errors.append(f"{event.get('id')}: prev_event_hash does not match preceding Event hash")
        try:
            envelopes.append(_event_envelope(event))
        except KeyError as exc:
            errors.append(f"{event.get('id')}: missing SRCVAL envelope field {exc.args[0]}")
    if len(envelopes) == len(ordered):
        for event, envelope in zip(ordered, envelopes):
            payload = dict(envelope)
            supplied_hash = payload.pop("event_hash", None)
            try:
                encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
                actual_hash = "sha256:" + hashlib.sha256(encoded).hexdigest()
            except (TypeError, ValueError) as exc:
                errors.append(f"{event.get('id')}: SRCVAL envelope cannot be canonically serialized: {exc}")
                continue
            if supplied_hash != actual_hash:
                errors.append(f"{event.get('id')}: event_hash does not match canonical SRCVAL envelope")
    return errors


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
            try:
                created = datetime.fromisoformat(record["created_at"].replace("Z", "+00:00"))
                recorded = datetime.fromisoformat(record["recorded_at"].replace("Z", "+00:00"))
                if created > recorded:
                    errors.append(f"{object_id}: created_at is after recorded_at")
            except (TypeError, ValueError):
                errors.append(f"{object_id}: invalid created_at/recorded_at timestamp")
        if kind == "source":
            preservation = record.get("preservation", {})
            if preservation.get("level") == "original_bytes":
                original_hash = preservation.get("original_sha256")
                original_artifacts = [item for item in preservation.get("artifacts", []) if item.get("artifact_type") == "original_source_bytes"]
                if not original_artifacts or any(item.get("sha256") != original_hash for item in original_artifacts):
                    errors.append(f"{object_id}: original-source artifact hash does not match original_sha256")
        if kind == "evidence":
            source = by_id.get(record.get("source_id"))
            if source is not None:
                if source.get("retrieval_status") != "retrieved":
                    errors.append(f"{object_id}: Evidence source is not in retrieved state")
                if record.get("source_version") != source.get("record_version"):
                    errors.append(f"{object_id}: source_version does not match referenced Source record_version")
                preservation = source.get("preservation", {})
                if preservation.get("evidence_eligible") is not True:
                    errors.append(f"{object_id}: Source preservation level is not evidence-eligible")
                artifact_ids = [item.get("artifact_id") for item in preservation.get("artifacts", [])]
                if record.get("preservation_artifact_id") not in artifact_ids:
                    errors.append(f"{object_id}: preservation_artifact_id is not present on referenced Source")
                if preservation.get("original_hash_status") == "verified":
                    if record.get("source_sha256") != preservation.get("original_sha256"):
                        errors.append(f"{object_id}: source_sha256 does not match verified original Source hash")
                if record.get("retrieved_at") and record.get("extracted_at"):
                    try:
                        if datetime.fromisoformat(record["retrieved_at"].replace("Z","+00:00")) > datetime.fromisoformat(record["extracted_at"].replace("Z","+00:00")):
                            errors.append(f"{object_id}: extracted_at precedes retrieved_at")
                    except (TypeError, ValueError):
                        errors.append(f"{object_id}: invalid retrieval/extraction timestamp")
        if kind == "event":
            try:
                if datetime.fromisoformat(record["occurred_at"].replace("Z","+00:00")) > datetime.fromisoformat(record["recorded_at"].replace("Z","+00:00")):
                    errors.append(f"{object_id}: Event occurred_at is after recorded_at")
            except (KeyError, TypeError, ValueError):
                errors.append(f"{object_id}: invalid Event occurrence/recording timestamp")
        if kind == "verification" and record.get("assessed_at"):
            try:
                if datetime.fromisoformat(record["assessed_at"].replace("Z","+00:00")) > datetime.fromisoformat(record["recorded_at"].replace("Z","+00:00")):
                    errors.append(f"{object_id}: Verification assessed_at is after recorded_at")
            except (KeyError, TypeError, ValueError):
                errors.append(f"{object_id}: invalid Verification timestamp")
        if kind == "review" and record.get("reviewed_at"):
            try:
                if datetime.fromisoformat(record["reviewed_at"].replace("Z","+00:00")) > datetime.fromisoformat(record["recorded_at"].replace("Z","+00:00")):
                    errors.append(f"{object_id}: Review reviewed_at is after recorded_at")
            except (KeyError, TypeError, ValueError):
                errors.append(f"{object_id}: invalid Review timestamp")
        if kind == "artifact" and record.get("publication_status") == "published" and not record.get("published_at"):
            errors.append(f"{object_id}: published Artifact requires published_at")
        if kind == "review":
            reviewer = by_id.get(record.get("reviewer_id"))
            if reviewer is not None and reviewer.get("actor_kind") != "human":
                errors.append(f"{object_id}: Review reviewer must be a human Actor")
            if record.get("review_type") == "external_adversarial" and reviewer is not None:
                if reviewer.get("independence_classification") != "external":
                    errors.append(f"{object_id}: external adversarial Review requires an externally independent reviewer")
            approval_event = by_id.get(record.get("approval_event_id"))
            if approval_event is not None and (
                approval_event.get("target_object_id") != object_id
                or approval_event.get("target_object_type") != "review"
            ):
                errors.append(f"{object_id}: approval_event_id must target this Review")
        if kind == "artifact" and record.get("publication_status") in {"approved", "published"}:
            review = by_id.get(record.get("approval_review_id"))
            if review is None:
                errors.append(f"{object_id}: approved/published Artifact requires a resolvable approval Review")
            elif object_id not in review.get("target_object_ids", []) or review.get("disposition") not in {"approved", "approved_with_conditions"}:
                errors.append(f"{object_id}: approval Review must target this Artifact and have an approving disposition")
            approval_event = by_id.get(record.get("approval_event_id"))
            if approval_event is None:
                errors.append(f"{object_id}: approved/published Artifact requires a resolvable approval Event")
            elif approval_event.get("target_object_id") != object_id or approval_event.get("target_object_type") != "artifact":
                errors.append(f"{object_id}: approval Event must target this Artifact")
            elif by_id.get(approval_event.get("actor_id"), {}).get("actor_kind") != "human":
                errors.append(f"{object_id}: Artifact approval Event must be performed by a human Actor")
        if kind == "correction":
            authorized = by_id.get(record.get("authorized_by"))
            if authorized is not None and authorized.get("actor_kind") != "human":
                errors.append(f"{object_id}: Correction authorized_by must be a human Actor")
            target = by_id.get(record.get("target_object_id"))
            replacement = by_id.get(record.get("replacement_object_id"))
            if target is not None and replacement is not None and target.get("type") != replacement.get("type"):
                errors.append(f"{object_id}: Correction replacement must have the same object type as its target")
            if record.get("correction_kind") == "supersession" and replacement is None:
                errors.append(f"{object_id}: supersession Correction requires a resolvable replacement object")
            review = by_id.get(record.get("approval_review_id"))
            if review is not None and (
                object_id not in review.get("target_object_ids", [])
                or review.get("disposition") not in {"approved", "approved_with_conditions"}
            ):
                errors.append(f"{object_id}: Correction approval Review must target this Correction and have an approving disposition")
            approval_event = by_id.get(record.get("approval_event_id"))
            if approval_event is not None and (
                approval_event.get("target_object_id") != object_id
                or approval_event.get("target_object_type") != "correction"
            ):
                errors.append(f"{object_id}: Correction approval Event must target this Correction")
        if kind == "event":
            action = str(record.get("action", "")).lower()
            if any(term in action for term in ("promot", "demot", "approv", "publish", "correct", "retract", "withdraw")):
                actor = by_id.get(record.get("actor_id"))
                if actor is not None and actor.get("actor_kind") != "human":
                    errors.append(f"{object_id}: {action!r} Event requires a human Actor")
        superseded_id = record.get("supersedes")
        if superseded_id:
            predecessor = by_id.get(superseded_id)
            if predecessor is not None:
                if record.get("record_version", 0) <= predecessor.get("record_version", 0):
                    errors.append(f"{object_id}: superseding record_version must exceed predecessor record_version")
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
            for typed_ref in record.get("references", []):
                if not isinstance(typed_ref, dict):
                    continue
                ref_id = typed_ref.get("target_id")
                ref_kind = typed_ref.get("target_type")
                referenced = by_id.get(ref_id)
                if referenced is None:
                    errors.append(f"{object_id}: dangling typed Event reference {ref_id!r}")
                elif referenced.get("type") != ref_kind:
                    errors.append(f"{object_id}: typed Event reference {ref_id!r} declares {ref_kind!r}, actual type is {referenced.get('type')!r}")
                elif ref_kind != "actor" and referenced.get("case_id") != record.get("case_id"):
                    errors.append(f"{object_id}: typed Event reference crosses case boundary to {ref_id!r}")

    # A record may supersede an earlier record, but supersession chains must be acyclic.
    supersession_edges = {
        object_id: record.get("supersedes")
        for object_id, record in by_id.items()
        if isinstance(record.get("supersedes"), str)
    }
    for start_id in supersession_edges:
        visited: set[str] = set()
        current = start_id
        while current in supersession_edges:
            if current in visited:
                errors.append(f"{start_id}: supersession cycle detected")
                break
            visited.add(current)
            current = supersession_edges[current]

    seen_sequences: set[tuple[str, int]] = set()
    events_by_case: dict[str, list[dict[str, Any]]] = {}
    for record in by_id.values():
        if record.get("type") == "event" and isinstance(record.get("sequence"), int):
            key = (record.get("case_id", ""), record["sequence"])
            if key in seen_sequences:
                errors.append(f"{record['id']}: duplicate event sequence {key[1]} in case {key[0]}")
            seen_sequences.add(key)
            events_by_case.setdefault(record.get("case_id", ""), []).append(record)
    for case_id, case_events in events_by_case.items():
        errors.extend(validate_rdm_event_chain(case_events))
    return errors

def validate_filesystem(records: list[dict[str, Any]], repo_root: Path = ROOT) -> list[str]:
    """Verify declared preservation and publication bytes against repository files."""
    errors: list[str] = []
    root = repo_root.resolve()

    def checked_path(object_id: str, relative_path: Any) -> Path | None:
        if not isinstance(relative_path, str) or not relative_path:
            errors.append(f"{object_id}: filesystem path must be a non-empty relative string")
            return None
        candidate = Path(relative_path)
        if candidate.is_absolute() or ".." in candidate.parts:
            errors.append(f"{object_id}: unsafe filesystem path {relative_path!r}")
            return None
        resolved = (root / candidate).resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            errors.append(f"{object_id}: filesystem path escapes repository root")
            return None
        return resolved

    for record in records:
        object_id = str(record.get("id", "<missing-id>"))
        if record.get("type") == "source":
            preservation = record.get("preservation", {})
            for artifact in preservation.get("artifacts", []):
                artifact_id = artifact.get("artifact_id", "<missing-artifact-id>")
                path = checked_path(f"{object_id}/{artifact_id}", artifact.get("path"))
                if path is None:
                    continue
                if not path.is_file():
                    errors.append(f"{object_id}/{artifact_id}: preservation file does not exist")
                    continue
                data = path.read_bytes()
                actual_hash = "sha256:" + hashlib.sha256(data).hexdigest()
                if len(data) != artifact.get("byte_length"):
                    errors.append(f"{object_id}/{artifact_id}: preservation byte_length does not match file")
                if actual_hash != artifact.get("sha256"):
                    errors.append(f"{object_id}/{artifact_id}: preservation sha256 does not match file")
        elif record.get("type") == "artifact":
            relative_path = record.get("path")
            if relative_path is None and record.get("publication_status") in {"approved", "published"}:
                errors.append(f"{object_id}: approved/published Artifact requires a retained output path")
                continue
            if relative_path is None:
                continue
            path = checked_path(object_id, relative_path)
            if path is None:
                continue
            if not path.is_file():
                errors.append(f"{object_id}: Artifact output file does not exist")
                continue
            data = path.read_bytes()
            actual_hash = "sha256:" + hashlib.sha256(data).hexdigest()
            if len(data) != record.get("byte_length"):
                errors.append(f"{object_id}: Artifact byte_length does not match output file")
            if actual_hash != record.get("content_sha256"):
                errors.append(f"{object_id}: Artifact content_sha256 does not match output file")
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
