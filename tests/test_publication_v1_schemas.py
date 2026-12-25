import json
import unittest
from pathlib import Path

from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION_SCHEMAS = ROOT / "schemas" / "publication-v1"


def load_schema(name):
    schema = json.loads((PUBLICATION_SCHEMAS / name).read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return schema


def valid_manifest(release_class="interim_dev"):
    value = {
        "manifest_schema_version": "1.0.1",
        "artifact_id": "FLINT-M7",
        "artifact_version": "1.0",
        "release_class": release_class,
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
            "inventory_hash": "sha256:" + "b" * 64,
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
        "disclosures": [{"type": "scope", "content": "Synthetic schema fixture."}],
        "release_metadata": {
            "build_identifier": "fixture-build-1",
            "reconciliation_reference": "pending-fixture"
        }
    }
    if release_class == "m7_public":
        value["external_review_reference"] = {
            "reviewer_id": "ACT-9001",
            "independence_disclosure_ref": "EVT-FLINT-090",
            "review_event_ref": "EVT-FLINT-091",
            "report_ref": "reports/review-1.md",
            "access_package_ref": "sha256:" + "c" * 64
        }
        value["editorial_approval_reference"] = {
            "approval_event_ref": "EVT-FLINT-092",
            "editor": "ACT-0001",
            "approved_manifest_hash": "sha256:" + "d" * 64,
            "approved_final_artifact_hash": "sha256:" + "e" * 64
        }
    return value


def valid_inventory():
    return {
        "case_id": "FLINT",
        "records_head": "a" * 40,
        "scope_definition": {
            "rule_id": "SCOPE-FLINT-1",
            "rule_version": "1",
            "rule_text": "Include records assigned to the Flint case.",
            "selection_expression": "case_id == \"FLINT\""
        },
        "claim_association_rule": {
            "rule_id": "CLAIMS-FLINT-1",
            "rule_version": "1",
            "rule_text": "Include all Claim records in the Flint case universe.",
            "selection_expression": "type == \"claim\""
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
            {"record_id": "SRC-FLINT-001", "states": {}}
        ],
        "claims": [
            {"claim_id": "CLM-FLINT-001", "selection_category": "rendered"}
        ],
        "generation_method": {
            "tool_id": "loom-inventory",
            "tool_version": "0.1",
            "invocation": "fixture"
        },
        "inventory_version": "1.0",
        "inventory_hash": "sha256:" + "b" * 64,
        "generated_at": "2026-12-22T12:00:00Z"
    }


def valid_integrity_record():
    return {
        "records_head": "a" * 40,
        "manifest_hash": "sha256:" + "b" * 64,
        "case_scope_inventory_hash": "sha256:" + "c" * 64,
        "preservation_artifact_hashes": [
            {
                "artifact_id": "CAP-FLINT-001",
                "source_id": "SRC-FLINT-001",
                "preservation_level": "P1",
                "hash_state": "original_hash_verified",
                "artifact_sha256": "sha256:" + "d" * 64
            }
        ],
        "event_head_hash": "sha256:" + "e" * 64,
        "approval_event_ref": "EVT-FLINT-092",
        "build_identifier": "fixture-build-1",
        "build_inputs": {
            "renderer_version": "renderer/1.0",
            "template_hash": "sha256:" + "f" * 64,
            "toolchain_ids": ["python/3"]
        },
        "final_artifact_hash": "sha256:" + "1" * 64,
        "generated_at": "2026-12-22T12:00:00Z",
        "generated_by": "ACT-0001",
        "integrity_record_hash": "sha256:" + "2" * 64
    }


class PublicationSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest_schema = load_schema("manifest.schema.json")
        cls.inventory_schema = load_schema("case-scope-inventory.schema.json")
        cls.integrity_schema = load_schema("release-integrity.schema.json")
        cls.artifact_schema = json.loads(
            (ROOT / "schemas" / "rdm-v1" / "artifact.schema.json").read_text(encoding="utf-8")
        )
        Draft7Validator.check_schema(cls.artifact_schema)

    def test_manifest_interim_dev_requires_absence_not_null_of_m7_references(self):
        validator = Draft7Validator(self.manifest_schema)
        self.assertEqual(list(validator.iter_errors(valid_manifest("interim_dev"))), [])
        invalid = valid_manifest("interim_dev")
        invalid["external_review_reference"] = None
        self.assertTrue(list(validator.iter_errors(invalid)))

    def test_manifest_m7_requires_both_review_and_approval_references(self):
        validator = Draft7Validator(self.manifest_schema)
        self.assertEqual(list(validator.iter_errors(valid_manifest("m7_public"))), [])
        invalid = valid_manifest("m7_public")
        del invalid["editorial_approval_reference"]
        self.assertTrue(list(validator.iter_errors(invalid)))

    def test_manifest_rejects_superseded_schema_version_and_wrong_exclusion_token(self):
        validator = Draft7Validator(self.manifest_schema)
        invalid_version = valid_manifest()
        invalid_version["manifest_schema_version"] = "1.0"
        self.assertTrue(list(validator.iter_errors(invalid_version)))
        invalid_token = valid_manifest()
        invalid_token["claim_exclusions"] = [{
            "claim_id": "CLM-FLINT-002",
            "reason": "fixture",
            "disposition": "excluded_from_rendered_scope"
        }]
        self.assertTrue(list(validator.iter_errors(invalid_token)))

    def test_inventory_requires_four_pl307_dimensions_only_for_claim_records(self):
        validator = Draft7Validator(self.inventory_schema)
        self.assertEqual(list(validator.iter_errors(valid_inventory())), [])
        invalid_claim = valid_inventory()
        del invalid_claim["records"][0]["states"]["promotion_stage"]
        self.assertTrue(list(validator.iter_errors(invalid_claim)))
        invalid_source = valid_inventory()
        invalid_source["records"][1]["states"] = {"epistemic_status": "unknown"}
        self.assertTrue(list(validator.iter_errors(invalid_source)))

    def test_inventory_selection_categories_require_their_rationales(self):
        validator = Draft7Validator(self.inventory_schema)
        invalid_exclusion = valid_inventory()
        invalid_exclusion["claims"].append({
            "claim_id": "CLM-FLINT-002",
            "selection_category": "excluded_from_rendered"
        })
        self.assertTrue(list(validator.iter_errors(invalid_exclusion)))
        invalid_scope = valid_inventory()
        invalid_scope["claims"].append({
            "claim_id": "CLM-FLINT-002",
            "selection_category": "outside_declared_scope"
        })
        self.assertTrue(list(validator.iter_errors(invalid_scope)))

    def test_release_integrity_record_requires_all_release_bindings(self):
        validator = Draft7Validator(self.integrity_schema)
        self.assertEqual(list(validator.iter_errors(valid_integrity_record())), [])
        invalid = valid_integrity_record()
        del invalid["event_head_hash"]
        self.assertTrue(list(validator.iter_errors(invalid)))

    def test_approved_artifact_requires_manifest_hash(self):
        validator = Draft7Validator(self.artifact_schema)
        draft = {
            "id": "ART-FLINT-001",
            "type": "artifact",
            "schema_version": "RDM-1.0-draft",
            "case_id": "FLINT",
            "record_version": 1,
            "created_at": "2026-12-22T12:00:00Z",
            "recorded_at": "2026-12-22T12:00:00Z",
            "created_by": "ACT-0001",
            "title": "Synthetic draft",
            "artifact_version": "0.1",
            "media_type": "text/markdown",
            "content_sha256": "sha256:" + "a" * 64,
            "byte_length": 1,
            "manifest_id": "MANIFEST-FLINT-001",
            "dependency_object_ids": ["CLM-FLINT-001"],
            "publication_status": "draft"
        }
        self.assertEqual(list(validator.iter_errors(draft)), [])
        candidate = dict(draft)
        candidate["publication_status"] = "candidate"
        self.assertTrue(list(validator.iter_errors(candidate)))
        candidate["manifest_hash"] = "sha256:" + "b" * 64
        self.assertEqual(list(validator.iter_errors(candidate)), [])
        approved = dict(draft)
        approved.update({
            "publication_status": "approved",
            "approval_review_id": "REV-FLINT-001",
            "approval_event_id": "EVT-FLINT-001",
            "path": "artifacts/flint/final.md"
        })
        self.assertTrue(list(validator.iter_errors(approved)))
        approved["manifest_hash"] = "sha256:" + "b" * 64
        self.assertEqual(list(validator.iter_errors(approved)), [])


if __name__ == "__main__":
    unittest.main()
