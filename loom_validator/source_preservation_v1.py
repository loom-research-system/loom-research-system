"""RDM Source preservation adapter for publication-v1 dry-run validation.

The adapter is deliberately lossless about the distinction between original
publisher bytes and preserved captures. It derives publication summaries only
after validating source records and recomputing every declared artifact's
SHA-256 and byte length from repository-contained files.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from loom_validator.rdm_v1 import validate_record

LEVEL_MAP = {
    "original_bytes": "P1",
    "archival_capture": "P2",
    "rendered_capture": "P3",
    "metadata_only": "P0",
}
HASH_STATES = {
    "original_hash_verified",
    "capture_hash_verified",
    "original_hash_pending",
    "preservation_unavailable",
}


def _sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _contained_file(repo_root: Path, relative_path: str) -> tuple[Path | None, str | None]:
    if not isinstance(relative_path, str) or not relative_path:
        return None, "path must be a non-empty repository-relative string"
    candidate_path = Path(relative_path)
    if candidate_path.is_absolute() or ".." in candidate_path.parts:
        return None, "path must not be absolute or contain parent traversal"
    root = repo_root.resolve()
    candidate = (root / candidate_path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None, "resolved path escapes repository root"
    if not candidate.is_file():
        return None, "preservation artifact file does not exist"
    return candidate, None


def derive_preservation_summary(
    sources: list[dict[str, Any]],
    repo_root: str | Path,
    required_source_ids: set[str] | None = None,
) -> tuple[dict[str, Any], dict[str, bytes], list[str]]:
    """Derive Manifest preservation_summary and verified bytes from RDM Sources.

    When required_source_ids is supplied, the supplied Source set must equal
    that exact dependency-closure set. All declared capture files on those
    Sources are checked; none are silently omitted. The function does not
    infer missing Sources or upgrade an original hash status.
    """
    errors: list[str] = []
    root = Path(repo_root)
    if not isinstance(sources, list):
        return {"sources": [], "limitations": []}, {}, ["G1-PRES-01: sources must be an array"]
    if any(not isinstance(source, dict) for source in sources):
        return {"sources": [], "limitations": []}, {}, ["G1-PRES-01: every Source must be an object"]

    by_source: dict[str, dict[str, Any]] = {}
    for source in sources:
        source_id = source.get("id")
        if not isinstance(source_id, str):
            errors.append("G1-PRES-01: Source has no string id")
            continue
        if source_id in by_source:
            errors.append(f"G1-PRES-01: duplicate Source id {source_id}")
            continue
        by_source[source_id] = source
        record_errors = validate_record(source)
        if record_errors:
            errors.extend(f"G1-PRES-01 {source_id}: {item}" for item in record_errors)

    if required_source_ids is not None:
        if not isinstance(required_source_ids, set) or any(not isinstance(item, str) for item in required_source_ids):
            errors.append("G1-PRES-01: required_source_ids must be a set of Source identifiers")
        else:
            missing = required_source_ids - set(by_source)
            extra = set(by_source) - required_source_ids
            if missing:
                errors.append("G1-PRES-01: rendered dependency closure lacks Sources: " + ", ".join(sorted(missing)))
            if extra:
                errors.append("G1-PRES-01: supplied Source set contains undeclared Sources: " + ", ".join(sorted(extra)))

    seen_artifact_ids: set[str] = set()
    preserved_bytes: dict[str, bytes] = {}
    summary_sources: list[dict[str, Any]] = []
    global_limitations: set[str] = set()

    for source_id in sorted(by_source, key=lambda value: value.encode("utf-8")):
        source = by_source[source_id]
        preservation = source.get("preservation")
        if not isinstance(preservation, dict):
            errors.append(f"G1-PRES-01 {source_id}: preservation must be an object")
            continue
        level = preservation.get("level")
        publication_level = LEVEL_MAP.get(level)
        if publication_level is None:
            errors.append(f"G1-PRES-01 {source_id}: unsupported RDM preservation level {level!r}")
            continue

        original_status = preservation.get("original_hash_status")
        original_hash = preservation.get("original_sha256")
        if original_status == "verified" and not isinstance(original_hash, str):
            errors.append(f"G1-PRES-01 {source_id}: verified original_hash_status requires original_sha256")
        if original_status in {"pending", "not_applicable"} and original_hash is not None:
            errors.append(f"G1-PRES-01 {source_id}: {original_status} original_hash_status must not carry original_sha256")
        artifacts = preservation.get("artifacts")
        if not isinstance(artifacts, list):
            errors.append(f"G1-PRES-01 {source_id}: preservation.artifacts must be an array")
            continue

        artifact_summaries: list[dict[str, str]] = []
        original_artifacts = [
            item for item in artifacts
            if isinstance(item, dict) and item.get("artifact_type") == "original_source_bytes"
        ]
        if level == "original_bytes":
            if original_status != "verified" or not isinstance(original_hash, str):
                errors.append(f"G1-PRES-01 {source_id}: P1 requires a verified original_sha256")
            if len(original_artifacts) != 1:
                errors.append(f"G1-PRES-01 {source_id}: P1 requires exactly one original_source_bytes artifact")
            elif original_artifacts[0].get("sha256") != original_hash:
                errors.append(f"G1-PRES-01 {source_id}: original artifact hash must equal original_sha256")

        for artifact in artifacts:
            if not isinstance(artifact, dict):
                errors.append(f"G1-PRES-01 {source_id}: malformed preservation artifact")
                continue
            completeness = artifact.get("completeness")
            artifact_limitations = artifact.get("limitations")
            if publication_level == "P2" and completeness != "complete":
                errors.append(f"G1-PRES-01 {source_id}: P2 archival captures must be marked complete")
            if publication_level == "P3" and completeness in {"partial", "unknown"} and not artifact_limitations:
                errors.append(f"G1-PRES-01 {source_id}: partial/unknown P3 capture requires an explicit limitation")
            if publication_level == "P1" and completeness != "complete":
                errors.append(f"G1-PRES-01 {source_id}: P1 original-source bytes must be marked complete")
            artifact_id = artifact.get("artifact_id")
            if not isinstance(artifact_id, str) or not artifact_id:
                errors.append(f"G1-PRES-01 {source_id}: preservation artifact lacks artifact_id")
                continue
            if artifact_id in seen_artifact_ids:
                errors.append(f"G1-PRES-01: preservation artifact {artifact_id} is assigned more than once")
                continue
            seen_artifact_ids.add(artifact_id)

            file_path, path_error = _contained_file(root, artifact.get("path"))
            if path_error:
                errors.append(f"G1-PRES-01 {source_id}/{artifact_id}: {path_error}")
                continue
            try:
                data = file_path.read_bytes()
            except OSError as exc:
                errors.append(f"G1-PRES-01 {source_id}/{artifact_id}: cannot read artifact: {exc}")
                continue
            actual_hash = _sha256(data)
            if actual_hash != artifact.get("sha256"):
                errors.append(f"G1-PRES-01 {source_id}/{artifact_id}: SHA-256 mismatch")
                continue
            if len(data) != artifact.get("byte_length"):
                errors.append(f"G1-PRES-01 {source_id}/{artifact_id}: byte_length mismatch")
                continue
            preserved_bytes[artifact_id] = data
            artifact_summaries.append({
                "artifact_id": artifact_id,
                "artifact_location": artifact["path"],
            })

        if publication_level == "P0":
            if artifacts:
                errors.append(f"G1-PRES-01 {source_id}: P0 metadata_only Source cannot declare preserved artifacts")
            if preservation.get("evidence_eligible") is not False:
                errors.append(f"G1-PRES-01 {source_id}: P0 must not be evidence eligible")
            hash_state = "preservation_unavailable"
        elif level == "original_bytes":
            hash_state = "original_hash_verified"
        elif original_status == "verified":
            # Original publisher hash status is retained, but this package
            # contains only archival/rendered capture bytes, not original bytes.
            hash_state = "capture_hash_verified"
        elif original_status == "pending":
            hash_state = "capture_hash_verified"
        elif original_status == "not_applicable":
            hash_state = "capture_hash_verified"
        else:
            errors.append(f"G1-PRES-01 {source_id}: unrecognized original_hash_status {original_status!r}")
            hash_state = "original_hash_pending"

        if publication_level in {"P2", "P3"} and not artifacts:
            errors.append(f"G1-PRES-01 {source_id}: {publication_level} requires at least one preserved artifact")
        if publication_level == "P1" and not original_artifacts:
            errors.append(f"G1-PRES-01 {source_id}: P1 lacks original source bytes")

        limitations = preservation.get("limitations", [])
        if isinstance(limitations, list):
            global_limitations.update(item for item in limitations if isinstance(item, str) and item)
        for artifact in artifacts:
            if isinstance(artifact, dict) and isinstance(artifact.get("limitations"), list):
                global_limitations.update(item for item in artifact["limitations"] if isinstance(item, str) and item)

        summary_sources.append({
            "source_id": source_id,
            "preservation_level": publication_level,
            "hash_state": hash_state,
            "artifacts": sorted(artifact_summaries, key=lambda item: item["artifact_id"].encode("utf-8")),
        })

    summary = {
        "sources": summary_sources,
        "limitations": sorted(global_limitations, key=lambda value: value.encode("utf-8")),
    }
    return summary, preserved_bytes, errors
