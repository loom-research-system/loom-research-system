"""Fail-closed transitive dependency closure for the RDM/publication bridge.

The closure is derived from rendered Claims and the RDM record graph. Manifest
arrays and Artifact.dependency_object_ids are compared outputs, never authorities.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

MANIFEST_FIELDS = {
    "claims": "claim",
    "evidence": "evidence",
    "sources": "source",
    "observations": "observation",
}


def derive_transitive_dependency_closure(
    records: list[dict[str, Any]],
    manifest: dict[str, Any],
    release_integrity: dict[str, Any],
) -> tuple[dict[str, set[str]], list[str]]:
    """Derive rendered Claim dependencies and verify Manifest/S9 exactness.

    Observation inclusion rule: an Observation is in closure when it cites at
    least one Evidence object already in the rendered Claim/Verification closure.
    Verification inclusion rule: every Verification whose claim_id is rendered.
    All case Events are checked separately as the complete append-only history;
    they are not treated as Claim evidence dependencies.
    """
    errors: list[str] = []
    if not isinstance(records, list) or not isinstance(manifest, dict) or not isinstance(release_integrity, dict):
        return {}, ["G1-MAN-01: records, Manifest, and release-integrity record must be list/object/object"]
    by_id: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict) or not isinstance(record.get("id"), str):
            errors.append(f"G1-MAN-01: record[{index}] has no string id")
            continue
        object_id = record["id"]
        if object_id in by_id:
            errors.append(f"G1-MAN-01: duplicate record id {object_id!r}")
        else:
            by_id[object_id] = record

    case_id = manifest.get("case_scope_inventory", {}).get("case_id")
    if not isinstance(case_id, str):
        return {}, errors + ["G1-MAN-01: Manifest case_scope_inventory.case_id is required"]
    rendered = manifest.get("claims")
    if not isinstance(rendered, list) or any(not isinstance(x, str) for x in rendered):
        return {}, errors + ["G1-MAN-01: Manifest.claims must be a string array"]

    closure: dict[str, set[str]] = {kind: set() for kind in
        ("claim", "evidence", "source", "observation", "verification", "event")}
    queue: list[tuple[str, str, str]] = []

    def require(ref_id: Any, expected: str, owner: str, field: str) -> None:
        if not isinstance(ref_id, str):
            errors.append(f"G1-MAN-01: {owner}.{field} contains a non-string reference")
            return
        target = by_id.get(ref_id)
        if target is None:
            errors.append(f"G1-MAN-01: dangling {field} reference {ref_id!r} from {owner}")
            return
        if target.get("type") != expected:
            errors.append(f"G1-MAN-01: {owner}.{field} reference {ref_id!r} has type {target.get('type')!r}, expected {expected!r}")
            return
        if expected != "actor" and target.get("case_id") != case_id:
            errors.append(f"G1-MAN-01: {owner}.{field} reference {ref_id!r} crosses case boundary")
            return
        if expected in closure and ref_id not in closure[expected]:
            closure[expected].add(ref_id)
            queue.append((expected, ref_id, owner))

    for claim_id in rendered:
        require(claim_id, "claim", "Manifest", "claims")
    if len(rendered) != len(set(rendered)):
        errors.append("G1-MAN-01: Manifest.claims contains duplicate identifiers")

    # Claims seed Evidence; Verifications are discovered by reverse claim link.
    while queue:
        kind, object_id, _owner = queue.pop(0)
        record = by_id[object_id]
        if kind == "claim":
            for field in ("evidence_ids", "contradictory_evidence_ids", "contradiction_resolution_evidence_ids"):
                values = record.get(field, [])
                if not isinstance(values, list):
                    errors.append(f"G1-MAN-01: {object_id}.{field} must be an array")
                    continue
                for ref in values:
                    require(ref, "evidence", object_id, field)
        elif kind == "evidence":
            require(record.get("source_id"), "source", object_id, "source_id")
            source = by_id.get(record.get("source_id"))
            if source is not None and source.get("type") == "source":
                if record.get("source_version") != source.get("record_version"):
                    errors.append(f"G1-MAN-01: stale Evidence {object_id}: source_version does not match current Source record_version")
                preservation = source.get("preservation", {})
                artifact_ids = [a.get("artifact_id") for a in preservation.get("artifacts", []) if isinstance(a, dict)]
                if record.get("preservation_artifact_id") not in artifact_ids:
                    errors.append(f"G1-MAN-01: Evidence {object_id} preservation_artifact_id is not declared by its Source")
        elif kind == "verification":
            for ref in record.get("evidence_ids", []):
                require(ref, "evidence", object_id, "evidence_ids")
        elif kind == "observation":
            for ref in record.get("evidence_ids", []):
                require(ref, "evidence", object_id, "evidence_ids")

    # Include every Verification tied to a rendered Claim, and all Observations
    # that cite Evidence in the resulting closure; iterate to a fixed point.
    changed = True
    while changed:
        before = sum(len(v) for v in closure.values())
        for record in records:
            if not isinstance(record, dict) or record.get("case_id") != case_id:
                continue
            if record.get("type") == "verification" and record.get("claim_id") in closure["claim"]:
                require(record.get("id"), "verification", "Claim", "verification.claim_id")
            if record.get("type") == "observation":
                refs = record.get("evidence_ids", [])
                if isinstance(refs, list) and any(ref in closure["evidence"] for ref in refs):
                    require(record.get("id"), "observation", "Evidence", "observation.evidence_ids")
        while queue:
            kind, object_id, _owner = queue.pop(0)
            record = by_id[object_id]
            if kind == "verification":
                for ref in record.get("evidence_ids", []):
                    require(ref, "evidence", object_id, "evidence_ids")
            elif kind == "observation":
                for ref in record.get("evidence_ids", []):
                    require(ref, "evidence", object_id, "evidence_ids")
            elif kind == "evidence":
                require(record.get("source_id"), "source", object_id, "source_id")
                source = by_id.get(record.get("source_id"))
                if source is not None and source.get("type") == "source" and record.get("source_version") != source.get("record_version"):
                    errors.append(f"G1-MAN-01: stale Evidence {object_id}: source_version does not match current Source record_version")
        changed = sum(len(v) for v in closure.values()) != before

    # Every declared Manifest member must equal the derived set, not merely be
    # a valid reference. Events are complete case history and checked separately.
    for field, kind in MANIFEST_FIELDS.items():
        declared = manifest.get(field, [])
        if not isinstance(declared, list) or any(not isinstance(x, str) for x in declared):
            errors.append(f"G1-MAN-01: Manifest.{field} must be a string array")
            continue
        if len(declared) != len(set(declared)):
            errors.append(f"G1-MAN-01: Manifest.{field} contains duplicates")
        expected = closure[kind]
        if set(declared) != expected:
            missing = sorted(expected - set(declared))
            extra = sorted(set(declared) - expected)
            if missing:
                errors.append(f"G1-MAN-01: Manifest.{field} missing derived {kind} dependencies: {missing}")
            if extra:
                errors.append(f"G1-MAN-01: Manifest.{field} contains non-closure {kind} records: {extra}")
        for ref_id in declared:
            target = by_id.get(ref_id)
            if target is None:
                errors.append(f"G1-MAN-01: Manifest.{field} contains dangling reference {ref_id!r}")
            elif target.get("type") != kind:
                errors.append(f"G1-MAN-01: Manifest.{field} reference {ref_id!r} has incorrect type {target.get('type')!r}")
            elif target.get("case_id") != case_id:
                errors.append(f"G1-MAN-01: Manifest.{field} reference {ref_id!r} crosses case boundary")

    # Manifest.events is the complete ordered case event log, not a subset
    # inferred from Claim edges. The event-chain validator handles hash/order.
    case_events = [r for r in records if isinstance(r, dict) and r.get("type") == "event" and r.get("case_id") == case_id]
    case_events.sort(key=lambda r: r.get("sequence", -1))
    expected_events = [r.get("id") for r in case_events]
    declared_events = manifest.get("events", [])
    if declared_events != expected_events:
        errors.append("G1-HIST-01: Manifest.events does not equal the complete case Event chain in sequence order")
    closure["event"].update(expected_events)

    # Bind every preservation artifact on every required Source exactly once.
    expected_bindings: dict[str, tuple[str, str]] = {}
    for source_id in closure["source"]:
        source = by_id[source_id]
        preservation = source.get("preservation", {})
        for item in preservation.get("artifacts", []):
            if not isinstance(item, dict):
                errors.append(f"G1-PRES-01: malformed preservation artifact on Source {source_id}")
                continue
            artifact_id, digest = item.get("artifact_id"), item.get("sha256")
            if not isinstance(artifact_id, str) or not isinstance(digest, str):
                errors.append(f"G1-PRES-01: Source {source_id} preservation artifact lacks artifact_id or sha256")
                continue
            if artifact_id in expected_bindings:
                errors.append(f"G1-PRES-01: preservation artifact {artifact_id} is assigned more than once")
            expected_bindings[artifact_id] = (source_id, digest)

    actual_rows = release_integrity.get("preservation_artifact_hashes", [])
    actual_ids = [row.get("artifact_id") for row in actual_rows if isinstance(row, dict)]
    if len(actual_ids) != len(set(actual_ids)):
        errors.append("G1-REL-01: release-integrity record contains duplicate preservation artifact IDs")
    if set(actual_ids) != set(expected_bindings):
        missing = sorted(set(expected_bindings) - set(actual_ids))
        extra = sorted(set(actual_ids) - set(expected_bindings))
        if missing:
            errors.append(f"G1-REL-01: release-integrity record omits required Source preservation artifacts: {missing}")
        if extra:
            errors.append(f"G1-REL-01: release-integrity record contains artifacts outside required Source closure: {extra}")
    for row in actual_rows:
        if not isinstance(row, dict):
            errors.append("G1-REL-01: malformed preservation artifact hash row")
            continue
        artifact_id = row.get("artifact_id")
        expected = expected_bindings.get(artifact_id)
        if expected is None:
            continue
        if row.get("source_id") != expected[0]:
            errors.append(f"G1-REL-01: preservation artifact {artifact_id} is bound to the wrong Source")
        if row.get("artifact_sha256") != expected[1]:
            errors.append(f"G1-REL-01: preservation artifact {artifact_id} digest differs from Source declaration")

    return closure, errors
