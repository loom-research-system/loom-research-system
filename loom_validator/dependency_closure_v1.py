"""Fail-closed transitive dependency closure for RDM and publication v1."""
from __future__ import annotations
from typing import Any

MANIFEST_FIELDS = {"claims": "claim", "evidence": "evidence", "sources": "source", "observations": "observation"}


def derive_transitive_dependency_closure(
    records: list[dict[str, Any]],
    manifest: dict[str, Any],
    inventory: dict[str, Any],
    release_integrity: dict[str, Any] | None = None,
) -> tuple[dict[str, set[str]], list[str]]:
    """Derive closure from rendered Claims; compare inventory, Manifest and S9.

    Closure rule: rendered Claims -> all direct/contradictory/resolution Evidence;
    all Verifications whose claim_id is rendered -> their Evidence; all
    Observations citing any derived Evidence -> their complete Evidence sets;
    and each required Evidence -> its exact Source. All preservation artifacts
    on every required Source must be represented in S9.
    """
    kinds = ("claim", "evidence", "source", "observation", "verification", "event")
    closure = {kind: set() for kind in kinds}
    errors: list[str] = []
    if not isinstance(records, list) or not all(isinstance(x, dict) for x in records):
        return closure, ["G1-MAN-01: records must be an array of objects"]
    if not all(isinstance(x, dict) for x in (manifest, inventory)) or (release_integrity is not None and not isinstance(release_integrity, dict)):
        return closure, ["G1-MAN-01: Manifest and inventory must be objects; release-integrity must be an object when supplied"]

    by_id: dict[str, dict[str, Any]] = {}
    for record in records:
        rid = record.get("id")
        if not isinstance(rid, str):
            errors.append("G1-MAN-01: record without string id")
        elif rid in by_id:
            errors.append(f"G1-MAN-01: duplicate record id {rid!r}")
        else:
            by_id[rid] = record

    scope = manifest.get("case_scope_inventory")
    case_id = scope.get("case_id") if isinstance(scope, dict) else None
    if not isinstance(case_id, str) or inventory.get("case_id") != case_id:
        return closure, errors + ["G1-MAN-01: Manifest and inventory case_id must match"]

    case_records = [r for r in records if r.get("case_id") == case_id and r.get("type") != "actor"]
    case_records.sort(key=lambda r: r["id"].encode("utf-8"))
    inventory_records = inventory.get("records")
    if not isinstance(inventory_records, list):
        errors.append("G1-INV-01: inventory.records must be an array")
    else:
        declared_ids = [x.get("record_id") for x in inventory_records if isinstance(x, dict)]
        actual_ids = [r["id"] for r in case_records]
        if declared_ids != actual_ids:
            errors.append("G1-INV-01: inventory.records does not equal the complete case snapshot")

    rendered = manifest.get("claims")
    if not isinstance(rendered, list) or any(not isinstance(x, str) for x in rendered):
        return closure, errors + ["G1-MAN-01: Manifest.claims must be a string array"]
    if rendered != sorted(set(rendered), key=lambda x: x.encode("utf-8")):
        errors.append("G1-MAN-01: Manifest.claims must be unique and byte-wise sorted")

    queue: list[tuple[str, str]] = []

    def require(ref: Any, expected: str, owner: str, field: str) -> None:
        if not isinstance(ref, str):
            errors.append(f"G1-MAN-01: {owner}.{field} contains a non-string reference")
            return
        target = by_id.get(ref)
        if target is None:
            errors.append(f"G1-MAN-01: dangling {field} reference {ref!r} from {owner}")
            return
        if target.get("type") != expected:
            errors.append(f"G1-MAN-01: {owner}.{field} reference {ref!r} has type {target.get('type')!r}, expected {expected!r}")
            return
        if target.get("case_id") != case_id:
            errors.append(f"G1-MAN-01: {owner}.{field} reference {ref!r} crosses case boundary")
            return
        if ref not in closure[expected]:
            closure[expected].add(ref)
            queue.append((expected, ref))

    def require_evidence(record: dict[str, Any], fields: tuple[str, ...]) -> None:
        for field in fields:
            refs = record.get(field, [])
            if not isinstance(refs, list):
                errors.append(f"G1-MAN-01: {record['id']}.{field} must be an array")
                continue
            if any(not isinstance(x, str) for x in refs):
                errors.append(f"G1-MAN-01: {record['id']}.{field} contains non-string references")
                continue
            if len(refs) != len(set(refs)):
                errors.append(f"G1-MAN-01: {record['id']}.{field} contains duplicate references")
            for ref in refs:
                require(ref, "evidence", record["id"], field)

    for claim_id in rendered:
        require(claim_id, "claim", "Manifest", "claims")

    # Verifications are selected by their own claim_id edge, not by Manifest.
    for record in case_records:
        if record.get("type") == "verification" and record.get("claim_id") in set(rendered):
            require(record.get("id"), "verification", "Claim", "verification.claim_id")

    while queue:
        kind, rid = queue.pop(0)
        record = by_id[rid]
        if kind == "claim":
            require_evidence(record, ("evidence_ids", "contradictory_evidence_ids", "contradiction_resolution_evidence_ids"))
        elif kind in ("verification", "observation"):
            require_evidence(record, ("evidence_ids",))
        elif kind == "evidence":
            source_id = record.get("source_id")
            require(source_id, "source", rid, "source_id")
            source = by_id.get(source_id)
            if source is not None and source.get("type") == "source" and record.get("source_version") != source.get("record_version"):
                errors.append(f"G1-MAN-01: stale Evidence {rid}: source_version does not match Source record_version")

    # Include observations connected to any Evidence in closure; traverse all
    # their Evidence links. Repeat because an Observation can expand the closure.
    changed = True
    while changed:
        before = sum(len(v) for v in closure.values())
        for record in case_records:
            if record.get("type") == "observation":
                refs = record.get("evidence_ids", [])
                if isinstance(refs, list) and any(ref in closure["evidence"] for ref in refs):
                    require(record.get("id"), "observation", "Evidence", "observation.evidence_ids")
        while queue:
            kind, rid = queue.pop(0)
            record = by_id[rid]
            if kind == "observation":
                require_evidence(record, ("evidence_ids",))
            elif kind == "evidence":
                source_id = record.get("source_id")
                require(source_id, "source", rid, "source_id")
                source = by_id.get(source_id)
                if source is not None and source.get("type") == "source" and record.get("source_version") != source.get("record_version"):
                    errors.append(f"G1-MAN-01: stale Evidence {rid}: source_version does not match Source record_version")
        changed = sum(len(v) for v in closure.values()) != before

    for field, kind in MANIFEST_FIELDS.items():
        declared = manifest.get(field)
        if not isinstance(declared, list) or any(not isinstance(x, str) for x in declared):
            errors.append(f"G1-MAN-01: Manifest.{field} must be a string array")
            continue
        expected = sorted(closure[kind], key=lambda x: x.encode("utf-8"))
        if declared != expected:
            missing, extra = sorted(closure[kind] - set(declared)), sorted(set(declared) - closure[kind])
            if missing:
                errors.append(f"G1-MAN-01: Manifest.{field} missing derived dependencies: {missing}")
            if extra:
                errors.append(f"G1-MAN-01: Manifest.{field} contains non-closure records: {extra}")
            if not missing and not extra:
                errors.append(f"G1-MAN-01: Manifest.{field} is not byte-wise sorted")

    events = [r for r in case_records if r.get("type") == "event"]
    events.sort(key=lambda r: r.get("sequence", -1))
    event_ids = [r["id"] for r in events]
    if manifest.get("events") != event_ids:
        errors.append("G1-HIST-01: Manifest.events does not equal the complete case Event chain in sequence order")
    closure["event"].update(event_ids)

    if release_integrity is None:
        return closure, errors

    # S9 rows bind every capture artifact for each derived Source. Compare the
    # schema's source_id and artifact_sha256 fields; actual bytes are checked by
    # validate_release_integrity, which receives the retained-byte mapping.
    expected: dict[str, tuple[str, str]] = {}
    for source_id in closure["source"]:
        preservation = by_id[source_id].get("preservation")
        if not isinstance(preservation, dict) or not isinstance(preservation.get("artifacts"), list):
            errors.append(f"G1-PRES-01: required Source {source_id} has invalid preservation.artifacts")
            continue
        for artifact in preservation["artifacts"]:
            if not isinstance(artifact, dict):
                errors.append(f"G1-PRES-01: malformed preservation artifact on Source {source_id}")
                continue
            aid, digest = artifact.get("artifact_id"), artifact.get("sha256")
            if not isinstance(aid, str) or not isinstance(digest, str):
                errors.append(f"G1-PRES-01: Source {source_id} artifact lacks artifact_id or sha256")
                continue
            if aid in expected:
                errors.append(f"G1-PRES-01: preservation artifact {aid} assigned to multiple Sources")
            expected[aid] = (source_id, digest)

    rows = release_integrity.get("preservation_artifact_hashes")
    if not isinstance(rows, list):
        errors.append("G1-REL-01: preservation_artifact_hashes must be an array")
        rows = []
    actual_ids = [r.get("artifact_id") for r in rows if isinstance(r, dict)]
    if len(actual_ids) != len(set(actual_ids)):
        errors.append("G1-REL-01: duplicate preservation artifact IDs in release-integrity record")
    if set(actual_ids) != set(expected):
        missing, extra = sorted(set(expected) - set(actual_ids)), sorted(set(actual_ids) - set(expected))
        if missing:
            errors.append(f"G1-REL-01: release-integrity record omits required Source preservation artifacts: {missing}")
        if extra:
            errors.append(f"G1-REL-01: release-integrity record contains artifacts outside required Source closure: {extra}")
    for row in rows:
        if not isinstance(row, dict):
            errors.append("G1-REL-01: malformed preservation artifact hash row")
            continue
        aid = row.get("artifact_id")
        if aid not in expected:
            continue
        source_id, digest = expected[aid]
        if row.get("source_id") != source_id:
            errors.append(f"G1-REL-01: preservation artifact {aid} bound to wrong Source")
        if row.get("artifact_sha256") != digest:
            errors.append(f"G1-REL-01: preservation artifact {aid} digest differs from Source declaration")

    return closure, errors
