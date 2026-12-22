from loom_validator.dependency_closure_v1 import derive_transitive_dependency_closure


def _graph():
    return [
        {"id": "CLM-CASE-001", "type": "claim", "case_id": "CASE", "evidence_ids": ["EVD-CASE-001"]},
        {"id": "EVD-CASE-001", "type": "evidence", "case_id": "CASE", "source_id": "SRC-CASE-001",
         "source_version": 1, "preservation_artifact_id": "CAP-CASE-001"},
        {"id": "SRC-CASE-001", "type": "source", "case_id": "CASE", "record_version": 1,
         "preservation": {"artifacts": [{"artifact_id": "CAP-CASE-001", "sha256": "sha256:" + "a" * 64}]}},
        {"id": "OBS-CASE-001", "type": "observation", "case_id": "CASE", "evidence_ids": ["EVD-CASE-001"]},
        {"id": "VER-CASE-001", "type": "verification", "case_id": "CASE",
         "claim_id": "CLM-CASE-001", "evidence_ids": ["EVD-CASE-001"]},
        {"id": "EVT-CASE-001", "type": "event", "case_id": "CASE", "sequence": 1},
    ]


def _manifest():
    return {
        "case_scope_inventory": {"case_id": "CASE"},
        "claims": ["CLM-CASE-001"],
        "evidence": ["EVD-CASE-001"],
        "sources": ["SRC-CASE-001"],
        "observations": ["OBS-CASE-001"],
        "events": ["EVT-CASE-001"],
    }


def _integrity():
    return {"preservation_artifact_hashes": [{
        "artifact_id": "CAP-CASE-001", "source_id": "SRC-CASE-001",
        "artifact_sha256": "sha256:" + "a" * 64,
    }]}


def test_complete_transitive_closure_passes():
    closure, errors = derive_transitive_dependency_closure(_graph(), _manifest(), _integrity())
    assert errors == []
    assert closure["claim"] == {"CLM-CASE-001"}
    assert closure["evidence"] == {"EVD-CASE-001"}
    assert closure["source"] == {"SRC-CASE-001"}
    assert closure["observation"] == {"OBS-CASE-001"}
    assert closure["verification"] == {"VER-CASE-001"}


def test_manifest_missing_source_is_rejected():
    manifest = _manifest()
    manifest["sources"] = []
    _, errors = derive_transitive_dependency_closure(_graph(), manifest, _integrity())
    assert any("missing derived source dependencies" in error for error in errors)


def test_manifest_extra_evidence_is_rejected():
    records = _graph() + [{"id": "EVD-CASE-002", "type": "evidence", "case_id": "CASE"}]
    manifest = _manifest()
    manifest["evidence"].append("EVD-CASE-002")
    _, errors = derive_transitive_dependency_closure(records, manifest, _integrity())
    assert any("non-closure evidence records" in error for error in errors)


def test_stale_source_version_is_rejected():
    records = _graph()
    records[1]["source_version"] = 2
    _, errors = derive_transitive_dependency_closure(records, _manifest(), _integrity())
    assert any("stale Evidence" in error for error in errors)


def test_missing_preservation_artifact_binding_is_rejected():
    _, errors = derive_transitive_dependency_closure(_graph(), _manifest(), {"preservation_artifact_hashes": []})
    assert any("omits required Source preservation artifacts" in error for error in errors)


def test_wrong_source_binding_is_rejected():
    integrity = _integrity()
    integrity["preservation_artifact_hashes"][0]["source_id"] = "SRC-CASE-999"
    _, errors = derive_transitive_dependency_closure(_graph(), _manifest(), integrity)
    assert any("bound to the wrong Source" in error for error in errors)


def test_cross_case_claim_dependency_is_rejected():
    records = _graph()
    records[1]["case_id"] = "OTHER"
    _, errors = derive_transitive_dependency_closure(records, _manifest(), _integrity())
    assert any("crosses case boundary" in error for error in errors)


def test_dangling_claim_evidence_is_rejected():
    records = _graph()
    records[0]["evidence_ids"] = ["EVD-CASE-404"]
    _, errors = derive_transitive_dependency_closure(records, _manifest(), _integrity())
    assert any("dangling evidence_ids" in error for error in errors)
