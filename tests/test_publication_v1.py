import unittest

from loom_validator.publication_v1 import (
    bytes_sha256,
    canonical_sha256,
    validate_event_chain,
    validate_manifest_inventory,
    validate_release_integrity,
    validate_s9_anchor_binding,
    validate_s9_anchors_against_event_chain,
)


def make_snapshot():
    records = [
        {
            "id": "CLM-FLINT-001", "type": "claim", "case_id": "FLINT",
            "status": "under_review", "epistemic_status": "proposed",
            "verification_level": "none", "promotion_stage": "candidate",
            "evidence_ids": ["EVD-FLINT-001"]
        },
        {
            "id": "EVD-FLINT-001", "type": "evidence", "case_id": "FLINT",
            "source_id": "SRC-FLINT-001", "source_version": 1
        },
        {
            "id": "EVT-FLINT-001", "type": "event", "case_id": "FLINT",
            "sequence": 1
        },
        {
            "id": "OBS-FLINT-001", "type": "observation", "case_id": "FLINT",
            "evidence_ids": ["EVD-FLINT-001"]
        },
        {
            "id": "SRC-FLINT-001", "type": "source", "case_id": "FLINT",
            "record_version": 1, "preservation": {"artifacts": []}
        }
    ]
    inventory = {
        "case_id": "FLINT",
        "records_head": "a" * 40,
        "scope_definition": {
            "rule_id": "SCOPE-FLINT-1",
            "rule_version": "1",
            "rule_text": "Include every record assigned to the Flint case.",
            "selection_expression": 'case_id == "FLINT"'
        },
        "claim_association_rule": {
            "rule_id": "CLAIMS-FLINT-1",
            "rule_version": "1",
            "rule_text": "Include Claim records in the Flint case universe.",
            "selection_expression": 'type == "claim"'
        },
        "records": [
            {
                "record_id": "CLM-FLINT-001",
                "states": {
                    "workflow_status": "under_review",
                    "epistemic_status": "proposed",
                    "verification_level": "none",
                    "promotion_stage": "candidate"
                }
            },
            {"record_id": "EVD-FLINT-001", "states": {}},
            {"record_id": "EVT-FLINT-001", "states": {}},
            {"record_id": "OBS-FLINT-001", "states": {}},
            {"record_id": "SRC-FLINT-001", "states": {}}
        ],
        "claims": [
            {"claim_id": "CLM-FLINT-001", "selection_category": "rendered"}
        ],
        "generation_method": {
            "tool_id": "loom-selection-expression",
            "tool_version": "1.0",
            "invocation": "fixture"
        },
        "inventory_version": "1.0",
        "inventory_hash": "sha256:" + "0" * 64,
        "generated_at": "2026-12-22T12:00:00Z"
    }
    inventory["inventory_hash"] = canonical_sha256(inventory, "inventory_hash")
    manifest = {
        "manifest_schema_version": "1.0.1",
        "artifact_id": "FLINT-M7",
        "artifact_version": "1.0",
        "release_class": "interim_dev",
        "records_head": "a" * 40,
        "claims": ["CLM-FLINT-001"],
        "evidence": ["EVD-FLINT-001"],
        "sources": ["SRC-FLINT-001"],
        "observations": ["OBS-FLINT-001"],
        "events": ["EVT-FLINT-001"],
        "declared_unresolved": [],
        "declared_contested": [],
        "declared_contradicted": [],
        "case_scope_inventory": {
            "case_id": "FLINT",
            "inventory_version": "1.0",
            "inventory_hash": inventory["inventory_hash"],
            "scope_definition_ref": "SCOPE-FLINT-1"
        },
        "claim_exclusions": [],
        "case_scope_summary": {
            "unresolved_count": 0,
            "contested_count": 0,
            "contradicted_count": 0
        },
        "rendered_scope_summary": {
            "unresolved_count": 0,
            "contested_count": 0,
            "contradicted_count": 0
        },
        "preservation_summary": {"sources": [], "limitations": []},
        "limitations_input": {"global": [], "per_claim": []},
        "disclosures": [{"type": "scope", "content": "Synthetic test fixture."}],
        "release_metadata": {
            "build_identifier": "build-1",
            "reconciliation_reference": "reconciliation-1"
        }
    }
    return manifest, inventory, records


def make_event(event_id, previous_hash, timestamp):
    event = {
        "event_id": event_id,
        "event_type": "correction",
        "actor": "ACT-0001",
        "timestamp": timestamp,
        "references": [
            {"target_type": "claim", "target_id": "CLM-FLINT-001"}
        ],
        "rationale": "Synthetic test event.",
        "prev_event_hash": previous_hash
    }
    event["event_hash"] = canonical_sha256(event, "event_hash")
    return event


class PublicationCanonicalizationTests(unittest.TestCase):
    def test_canonical_hash_ignores_mapping_insertion_order(self):
        self.assertEqual(canonical_sha256({"b": 2, "a": 1}), canonical_sha256({"a": 1, "b": 2}))

    def test_canonical_hash_rejects_floating_point_values(self):
        with self.assertRaises(ValueError):
            canonical_sha256({"value": 1.25})


class PublicationEventChainTests(unittest.TestCase):
    def test_valid_genesis_and_linked_event_chain_passes(self):
        first = make_event("EVT-FLINT-001", None, "2026-12-22T12:00:00Z")
        second = make_event("EVT-FLINT-002", first["event_hash"], "2026-12-22T12:01:00Z")
        self.assertEqual(validate_event_chain([first, second]), [])

    def test_second_genesis_and_tampered_event_hash_fail(self):
        first = make_event("EVT-FLINT-001", None, "2026-12-22T12:00:00Z")
        second = make_event("EVT-FLINT-002", None, "2026-12-22T12:01:00Z")
        second["rationale"] = "tampered after hashing"
        errors = validate_event_chain([first, second])
        self.assertTrue(any("non-genesis" in error for error in errors))
        self.assertTrue(any("event_hash does not match" in error for error in errors))


class PublicationManifestInventoryTests(unittest.TestCase):
    def test_manifest_and_inventory_reproduce_against_snapshot(self):
        manifest, inventory, records = make_snapshot()
        self.assertEqual(
            validate_manifest_inventory(manifest, inventory, records, "MANIFEST-FLINT-001"),
            []
        )

    def test_transitive_dependency_closure_is_enforced_by_s7_inventory_gate(self):
        manifest, inventory, records = make_snapshot()
        manifest["evidence"] = []
        errors = validate_manifest_inventory(manifest, inventory, records, "MANIFEST-FLINT-001")
        self.assertTrue(any("Manifest.evidence missing derived dependencies" in error for error in errors))

    def test_changed_claim_selection_or_inventory_membership_fails(self):
        manifest, inventory, records = make_snapshot()
        inventory["claims"][0]["selection_category"] = "excluded_from_rendered"
        inventory["claims"][0]["exclusion_reason"] = "Not rendered in this candidate."
        inventory["inventory_hash"] = canonical_sha256(inventory, "inventory_hash")
        manifest["case_scope_inventory"]["inventory_hash"] = inventory["inventory_hash"]
        manifest["claim_exclusions"] = [{
            "claim_id": "CLM-FLINT-001",
            "reason": "Not rendered in this candidate.",
            "disposition": "excluded_from_rendered"
        }]
        errors = validate_manifest_inventory(manifest, inventory, records, "MANIFEST-FLINT-001")
        self.assertTrue(any("Manifest claims do not equal" in error for error in errors))

    def test_unexecutable_record_universe_rule_fails_closed(self):
        manifest, inventory, records = make_snapshot()
        inventory["scope_definition"]["selection_expression"] = "id in record_universe"
        inventory["inventory_hash"] = canonical_sha256(inventory, "inventory_hash")
        manifest["case_scope_inventory"]["inventory_hash"] = inventory["inventory_hash"]
        errors = validate_manifest_inventory(manifest, inventory, records, "MANIFEST-FLINT-001")
        self.assertTrue(any("selection expression cannot be executed" in error for error in errors))


class PublicationReleaseIntegrityTests(unittest.TestCase):
    def test_release_integrity_hash_bindings_pass(self):
        manifest, inventory, _ = make_snapshot()
        artifact_bytes = b"synthetic final artifact"
        manifest_hash = canonical_sha256(manifest)
        approval = {
            "event_id": "EVT-FLINT-092",
            "event_type": "editorial_approval",
            "approved_manifest_hash": manifest_hash,
            "approved_final_artifact_hash": bytes_sha256(artifact_bytes)
        }
        integrity = {
            "records_head": manifest["records_head"],
            "manifest_hash": manifest_hash,
            "case_scope_inventory_hash": inventory["inventory_hash"],
            "preservation_artifact_hashes": [],
            "event_head_hash": "sha256:" + "e" * 64,
            "approval_event_ref": approval["event_id"],
            "build_identifier": "build-1",
            "build_inputs": {
                "renderer_version": "renderer/1.0",
                "template_hash": "sha256:" + "f" * 64,
                "toolchain_ids": ["python/3"]
            },
            "final_artifact_hash": bytes_sha256(artifact_bytes),
            "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001",
            "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        self.assertEqual(
            validate_release_integrity(
                integrity, manifest, inventory, artifact_bytes, {},
                integrity["event_head_hash"], approval
            ),
            []
        )

    def test_final_artifact_substitution_fails_release_integrity(self):
        manifest, inventory, _ = make_snapshot()
        artifact_bytes = b"synthetic final artifact"
        manifest_hash = canonical_sha256(manifest)
        approval = {
            "event_id": "EVT-FLINT-092",
            "event_type": "editorial_approval",
            "approved_manifest_hash": manifest_hash,
            "approved_final_artifact_hash": bytes_sha256(artifact_bytes)
        }
        integrity = {
            "records_head": manifest["records_head"],
            "manifest_hash": manifest_hash,
            "case_scope_inventory_hash": inventory["inventory_hash"],
            "preservation_artifact_hashes": [],
            "event_head_hash": "sha256:" + "e" * 64,
            "approval_event_ref": approval["event_id"],
            "build_identifier": "build-1",
            "build_inputs": {
                "renderer_version": "renderer/1.0",
                "template_hash": "sha256:" + "f" * 64,
                "toolchain_ids": ["python/3"]
            },
            "final_artifact_hash": bytes_sha256(artifact_bytes),
            "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001",
            "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        errors = validate_release_integrity(
            integrity, manifest, inventory, b"substituted bytes", {},
            integrity["event_head_hash"], approval
        )
        self.assertTrue(any("final_artifact_hash does not match" in error for error in errors))

    def test_m7_requires_review_package_custody_receipt(self):
        manifest, inventory, _ = make_snapshot()
        manifest["release_class"] = "m7_public"
        package = b"reviewer access package"
        package_hash = bytes_sha256(package)
        manifest["external_review_reference"] = {
            "reviewer_id": "ACT-9001",
            "independence_disclosure_ref": "EVT-FLINT-090",
            "review_event_ref": "EVT-FLINT-091",
            "report_ref": "reports/review.md",
            "access_package_ref": package_hash
        }
        artifact_bytes = b"final M7 artifact"
        manifest_hash = canonical_sha256(manifest)
        approval = {
            "event_id": "EVT-FLINT-092",
            "event_type": "editorial_approval",
            "approved_manifest_hash": manifest_hash,
            "approved_final_artifact_hash": bytes_sha256(artifact_bytes)
        }
        integrity = {
            "records_head": manifest["records_head"],
            "manifest_hash": manifest_hash,
            "case_scope_inventory_hash": inventory["inventory_hash"],
            "preservation_artifact_hashes": [],
            "event_head_hash": "sha256:" + "e" * 64,
            "approval_event_ref": approval["event_id"],
            "build_identifier": "build-m7",
            "build_inputs": {
                "renderer_version": "renderer/1.0",
                "template_hash": "sha256:" + "f" * 64,
                "toolchain_ids": ["python/3"]
            },
            "final_artifact_hash": bytes_sha256(artifact_bytes),
            "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001",
            "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        receipt = {
            "receipt_id": "CUST-FLINT-001",
            "custodian_id": "ACT-9002",
            "package_sha256": package_hash,
            "event_head_hash": integrity["event_head_hash"],
            "received_at": "2026-12-22T12:04:00Z",
            "receipt_hash": "sha256:" + "0" * 64
        }
        receipt["receipt_hash"] = canonical_sha256(receipt, "receipt_hash")
        integrity["reviewer_package_custody_receipt_hash"] = receipt["receipt_hash"]
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        errors = validate_release_integrity(
            integrity, manifest, inventory, artifact_bytes, {},
            integrity["event_head_hash"], approval, package, receipt
        )
        self.assertEqual(errors, [])
        errors = validate_release_integrity(
            integrity, manifest, inventory, artifact_bytes, {},
            integrity["event_head_hash"], approval
        )
        self.assertTrue(any("custody receipt" in error for error in errors))

    def test_s9_anchor_chain_binds_same_head_and_exact_prior_hashes(self):
        head = "sha256:" + "e" * 64
        receipt = {
            "receipt_id": "CUST-FLINT-002",
            "package_sha256": "sha256:" + "a" * 64,
            "event_head_hash": head,
            "custodian_id": "ACT-9002",
            "received_at": "2026-12-22T12:04:00Z",
            "receipt_hash": "sha256:" + "0" * 64
        }
        receipt["receipt_hash"] = canonical_sha256(receipt, "receipt_hash")
        integrity = {
            "records_head": "b" * 40,
            "manifest_hash": "sha256:" + "c" * 64,
            "case_scope_inventory_hash": "sha256:" + "d" * 64,
            "preservation_artifact_hashes": [],
            "event_head_hash": head,
            "approval_event_ref": "EVT-FLINT-092",
            "reviewer_package_custody_receipt_hash": receipt["receipt_hash"],
            "build_identifier": "build-1",
            "build_inputs": {"renderer_version": "renderer/1.0", "template_hash": "sha256:" + "f" * 64, "toolchain_ids": ["python/3"]},
            "final_artifact_hash": "sha256:" + "1" * 64,
            "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001",
            "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        gate = {
            "gate_result_id": "GATE-FLINT-001",
            "status": "passed",
            "event_head_hash": head,
            "release_integrity_hash": integrity["integrity_record_hash"],
            "evaluated_at": "2026-12-22T12:06:00Z",
            "evaluated_by": "ACT-0001",
            "checks": [{"rule_id": "G1-REL-01", "status": "passed"}],
            "gate_result_hash": "sha256:" + "0" * 64
        }
        gate["gate_result_hash"] = canonical_sha256(gate, "gate_result_hash")
        self.assertEqual(validate_s9_anchor_binding(gate, receipt, integrity, head, "m7_public"), [])

        gate["event_head_hash"] = "sha256:" + "9" * 64
        gate["gate_result_hash"] = canonical_sha256(gate, "gate_result_hash")
        errors = validate_s9_anchor_binding(gate, receipt, integrity, head, "m7_public")
        self.assertTrue(any("gate result does not bind the verified Event-chain head" in error for error in errors))

    def test_s9_anchor_mutation_invalidates_downstream_hash_bindings(self):
        head = "sha256:" + "e" * 64
        receipt = {
            "receipt_id": "CUST-FLINT-003", "package_sha256": "sha256:" + "a" * 64,
            "event_head_hash": head, "custodian_id": "ACT-9002",
            "received_at": "2026-12-22T12:04:00Z", "receipt_hash": "sha256:" + "0" * 64
        }
        receipt["receipt_hash"] = canonical_sha256(receipt, "receipt_hash")
        integrity = {
            "records_head": "b" * 40, "manifest_hash": "sha256:" + "c" * 64,
            "case_scope_inventory_hash": "sha256:" + "d" * 64, "preservation_artifact_hashes": [],
            "event_head_hash": head, "approval_event_ref": "EVT-FLINT-092",
            "reviewer_package_custody_receipt_hash": receipt["receipt_hash"],
            "build_identifier": "build-1",
            "build_inputs": {"renderer_version": "renderer/1.0", "template_hash": "sha256:" + "f" * 64, "toolchain_ids": ["python/3"]},
            "final_artifact_hash": "sha256:" + "1" * 64, "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001", "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        gate = {
            "gate_result_id": "GATE-FLINT-003", "status": "passed", "event_head_hash": head,
            "release_integrity_hash": integrity["integrity_record_hash"], "evaluated_at": "2026-12-22T12:06:00Z",
            "evaluated_by": "ACT-0001", "checks": [{"rule_id": "G1-REL-01", "status": "passed"}],
            "gate_result_hash": "sha256:" + "0" * 64
        }
        gate["gate_result_hash"] = canonical_sha256(gate, "gate_result_hash")
        receipt["custodian_id"] = "ACT-9003"
        receipt["receipt_hash"] = canonical_sha256(receipt, "receipt_hash")
        errors = validate_s9_anchor_binding(gate, receipt, integrity, head, "m7_public")
        self.assertTrue(any("release-integrity record does not bind the exact custody receipt hash" in error for error in errors))

    def test_s9_anchor_wrapper_derives_head_from_verified_rdm_event_chain(self):
        envelope = {
            "event_id": "EVT-FLINT-100",
            "event_type": "claim_review",
            "actor": "ACT-0001",
            "timestamp": "2026-12-22T12:03:00Z",
            "references": [{"target_type": "claim", "target_id": "CLM-FLINT-001"}],
            "rationale": "S9 anchor chain test",
            "prev_event_hash": None
        }
        event_hash = canonical_sha256(envelope)
        event = {
            "id": "EVT-FLINT-100", "type": "event", "case_id": "FLINT", "sequence": 1,
            "event_type": "claim_review", "actor_id": "ACT-0001",
            "occurred_at": "2026-12-22T12:03:00Z",
            "references": [{"target_type": "claim", "target_id": "CLM-FLINT-001"}],
            "rationale": "S9 anchor chain test", "prev_event_hash": None, "event_hash": event_hash,
            "target_object_type": "claim", "target_object_id": "CLM-FLINT-001",
            "input_object_ids": [], "previous_event_id": None
        }
        integrity = {
            "records_head": "b" * 40, "manifest_hash": "sha256:" + "c" * 64,
            "case_scope_inventory_hash": "sha256:" + "d" * 64, "preservation_artifact_hashes": [],
            "event_head_hash": event_hash, "approval_event_ref": "EVT-FLINT-100",
            "build_identifier": "build-1",
            "build_inputs": {"renderer_version": "renderer/1.0", "template_hash": "sha256:" + "f" * 64, "toolchain_ids": ["python/3"]},
            "final_artifact_hash": "sha256:" + "1" * 64, "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001", "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        gate = {
            "gate_result_id": "GATE-FLINT-004", "status": "passed", "event_head_hash": event_hash,
            "release_integrity_hash": integrity["integrity_record_hash"], "evaluated_at": "2026-12-22T12:06:00Z",
            "evaluated_by": "ACT-0001", "checks": [{"rule_id": "G1-REL-01", "status": "passed"}],
            "gate_result_hash": "sha256:" + "0" * 64
        }
        gate["gate_result_hash"] = canonical_sha256(gate, "gate_result_hash")
        self.assertEqual(validate_s9_anchors_against_event_chain([event], gate, None, integrity, "interim_dev"), [])

    def test_s9_anchor_chain_rejects_gate_result_before_integrity(self):
        head = "sha256:" + "e" * 64
        integrity = {
            "records_head": "b" * 40, "manifest_hash": "sha256:" + "c" * 64,
            "case_scope_inventory_hash": "sha256:" + "d" * 64, "preservation_artifact_hashes": [],
            "event_head_hash": head, "approval_event_ref": "EVT-FLINT-092",
            "build_identifier": "build-1",
            "build_inputs": {"renderer_version": "renderer/1.0", "template_hash": "sha256:" + "f" * 64, "toolchain_ids": ["python/3"]},
            "final_artifact_hash": "sha256:" + "1" * 64, "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001", "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        gate = {
            "gate_result_id": "GATE-FLINT-002", "status": "passed", "event_head_hash": head,
            "release_integrity_hash": integrity["integrity_record_hash"], "evaluated_at": "2026-12-22T12:04:00Z",
            "evaluated_by": "ACT-0001", "checks": [{"rule_id": "G1-REL-01", "status": "passed"}],
            "gate_result_hash": "sha256:" + "0" * 64
        }
        gate["gate_result_hash"] = canonical_sha256(gate, "gate_result_hash")
        errors = validate_s9_anchor_binding(gate, None, integrity, head, "interim_dev")
        self.assertTrue(any("gate result must be generated after" in error for error in errors))

    def test_release_integrity_rejects_approval_hash_mismatch(self):
        manifest, inventory, _ = make_snapshot()
        artifact_bytes = b"synthetic final artifact"
        manifest_hash = canonical_sha256(manifest)
        approval = {
            "event_id": "EVT-FLINT-092",
            "event_type": "build_approval",
            "approved_manifest_hash": "sha256:" + "9" * 64,
            "approved_final_artifact_hash": bytes_sha256(artifact_bytes)
        }
        integrity = {
            "records_head": manifest["records_head"],
            "manifest_hash": manifest_hash,
            "case_scope_inventory_hash": inventory["inventory_hash"],
            "preservation_artifact_hashes": [],
            "event_head_hash": "sha256:" + "e" * 64,
            "approval_event_ref": approval["event_id"],
            "build_identifier": "build-1",
            "build_inputs": {
                "renderer_version": "renderer/1.0",
                "template_hash": "sha256:" + "f" * 64,
                "toolchain_ids": ["python/3"]
            },
            "final_artifact_hash": bytes_sha256(artifact_bytes),
            "generated_at": "2026-12-22T12:05:00Z",
            "generated_by": "ACT-0001",
            "integrity_record_hash": "sha256:" + "0" * 64
        }
        integrity["integrity_record_hash"] = canonical_sha256(integrity, "integrity_record_hash")
        errors = validate_release_integrity(
            integrity, manifest, inventory, artifact_bytes, {},
            integrity["event_head_hash"], approval
        )
        self.assertTrue(any("approved_manifest_hash differs" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
