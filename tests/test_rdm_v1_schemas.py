"""Schema and graph contract tests for the draft RDM v1 object set."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft7Validator

from loom_validator.rdm_v1 import SCHEMA_DIR, load_fixture, validate_filesystem, validate_graph, validate_record

ROOT = Path(__file__).resolve().parents[1]
COMMON = {"id", "type", "schema_version", "case_id", "record_version",
          "created_at", "recorded_at", "created_by"}

class RDMV1SchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = load_fixture()
        cls.by_kind = {record["type"]: record for record in cls.graph}

    def test_all_thirteen_schemas_are_valid_draft7(self):
        files = sorted(SCHEMA_DIR.glob("*.schema.json"))
        self.assertEqual(len(files), 13)
        for path in files:
            with self.subTest(schema=path.name):
                schema = json.loads(path.read_text(encoding="utf-8"))
                Draft7Validator.check_schema(schema)

    def test_each_fixture_record_passes_its_schema(self):
        for record in self.graph:
            with self.subTest(object_id=record["id"]):
                self.assertEqual(validate_record(record), [])

    def test_each_object_rejects_missing_object_specific_required_field(self):
        for record in self.graph:
            with self.subTest(object_id=record["id"]):
                schema_path = SCHEMA_DIR / f"{record['type'].replace('inquiry','request').replace('research_protocol','protocol')}.schema.json"
                schema = json.loads(schema_path.read_text(encoding="utf-8"))
                field = next(name for name in schema["required"] if name not in COMMON)
                broken = dict(record)
                broken.pop(field, None)
                self.assertTrue(validate_record(broken))

    def test_complete_synthetic_fixture_graph_resolves(self):
        self.assertEqual(validate_graph(self.graph), [])

    def test_dangling_source_reference_is_rejected(self):
        graph = [dict(record) for record in self.graph]
        evidence = next(r for r in graph if r["type"] == "evidence")
        evidence["source_id"] = "SRC-FLINT-999"
        self.assertTrue(any("dangling source_id" in error for error in validate_graph(graph)))

    def test_wrong_reference_type_is_rejected(self):
        graph = [dict(record) for record in self.graph]
        evidence = next(r for r in graph if r["type"] == "evidence")
        evidence["source_id"] = "CLM-FLINT-001"
        errors = validate_graph(graph)
        self.assertTrue(any("expected 'source'" in error for error in errors))

    def test_cross_case_reference_is_rejected(self):
        graph = [dict(record) for record in self.graph]
        source = next(r for r in graph if r["type"] == "source")
        source["case_id"] = "OTHER"
        errors = validate_graph(graph)
        self.assertTrue(any("crosses case boundary" in error for error in errors))

    def test_actor_registry_is_global_and_not_case_scoped(self):
        actor = next(r for r in self.graph if r["type"] == "actor")
        self.assertEqual(actor["case_id"], "GLOBAL")
        self.assertEqual(validate_record(actor), [])
        self.assertEqual(validate_graph(self.graph), [])

    def test_actor_rejects_a_research_case_as_its_scope(self):
        actor = dict(next(r for r in self.graph if r["type"] == "actor"))
        actor["case_id"] = "FLINT"
        self.assertTrue(any("GLOBAL" in error for error in validate_record(actor)))

    def test_event_target_type_must_match_referenced_object(self):
        graph = [dict(record) for record in self.graph]
        event = next(r for r in graph if r["type"] == "event")
        event["target_object_type"] = "source"
        errors = validate_graph(graph)
        self.assertTrue(any("target_object_type" in error for error in errors))

    def test_duplicate_event_sequence_is_rejected(self):
        graph = [dict(record) for record in self.graph]
        event = next(r for r in graph if r["type"] == "event")
        duplicate = dict(event)
        duplicate["id"] = "EVT-FLINT-002"
        duplicate["sequence"] = event["sequence"]
        graph.append(duplicate)
        errors = validate_graph(graph)
        self.assertTrue(any("duplicate event sequence" in error for error in errors))

    def test_event_hash_is_bound_to_exact_srcval_envelope(self):
        graph = [dict(record) for record in self.graph]
        event = next(r for r in graph if r["type"] == "event")
        event["rationale"] = "Changed after hashing."
        errors = validate_graph(graph)
        self.assertTrue(any("event_hash does not match canonical SRCVAL envelope" in error for error in errors))

    def test_event_references_must_include_primary_target(self):
        graph = [dict(record) for record in self.graph]
        event = next(r for r in graph if r["type"] == "event")
        event["references"] = []
        errors = validate_graph(graph)
        self.assertTrue(any("typed references must include the primary target_object" in error for error in errors))

    def test_dangling_typed_event_reference_is_rejected(self):
        graph = [dict(record) for record in self.graph]
        event = next(r for r in graph if r["type"] == "event")
        event["references"] = [{"target_type": "claim", "target_id": "CLM-FLINT-999"}]
        errors = validate_graph(graph)
        self.assertTrue(any("dangling typed Event reference" in error for error in errors))

    def test_evidence_rejects_non_evidence_eligible_source(self):
        graph = [dict(record) for record in self.graph]
        source = next(r for r in graph if r["type"] == "source")
        source["preservation"]["evidence_eligible"] = False
        errors = validate_graph(graph)
        self.assertTrue(any("not evidence-eligible" in error for error in errors))

    def test_metadata_only_source_may_have_pending_original_hash(self):
        source = dict(next(r for r in self.graph if r["type"] == "source"))
        preservation = dict(source["preservation"])
        preservation.update({"level":"metadata_only","original_hash_status":"pending",
                             "inspection_method":"metadata_only","evidence_eligible":False,"artifacts":[]})
        preservation.pop("original_sha256", None)
        source["preservation"] = preservation
        self.assertEqual(validate_record(source), [])

    def test_original_source_capture_hash_must_match_original_hash(self):
        graph = [dict(record) for record in self.graph]
        source = next(r for r in graph if r["type"] == "source")
        source["preservation"]["artifacts"][0]["sha256"] = "sha256:" + "d" * 64
        errors = validate_graph(graph)
        self.assertTrue(any("original-source artifact hash does not match" in error for error in errors))

    def test_evidence_source_hash_must_match_original_hash(self):
        graph = [dict(record) for record in self.graph]
        evidence = next(r for r in graph if r["type"] == "evidence")
        evidence["source_sha256"] = "sha256:" + "c" * 64
        errors = validate_graph(graph)
        self.assertTrue(any("does not match verified original Source hash" in error for error in errors))

    def test_event_cannot_be_recorded_before_it_occurs(self):
        graph = [dict(record) for record in self.graph]
        event = next(r for r in graph if r["type"] == "event")
        event["occurred_at"] = "2026-12-23T09:00:00Z"
        errors = validate_graph(graph)
        self.assertTrue(any("occurred_at is after recorded_at" in error for error in errors))

    def test_review_reviewer_must_be_human(self):
        graph = [dict(record) for record in self.graph]
        actor = next(r for r in graph if r["type"] == "actor")
        actor["actor_kind"] = "system"
        errors = validate_graph(graph)
        self.assertTrue(any("Review reviewer must be a human Actor" in error for error in errors))

    def test_external_adversarial_review_requires_package_hash(self):
        review = dict(next(r for r in self.graph if r["type"] == "review"))
        review["review_type"] = "external_adversarial"
        review.pop("package_sha256", None)
        self.assertTrue(any("package_sha256" in error for error in validate_record(review)))

    def test_published_artifact_requires_approval_fields(self):
        artifact = dict(next(r for r in self.graph if r["type"] == "artifact"))
        artifact["publication_status"] = "published"
        self.assertTrue(any("approval_event_id" in error for error in validate_record(artifact)))
        self.assertTrue(any("published_at" in error for error in validate_record(artifact)))

    def test_artifact_approval_must_bind_approved_review_and_human_event(self):
        graph = [dict(record) for record in self.graph]
        artifact = next(r for r in graph if r["type"] == "artifact")
        review = next(r for r in graph if r["type"] == "review")
        review["target_object_ids"] = [artifact["id"]]
        review["disposition"] = "approved"
        approval_event = {
            "id": "EVT-FLINT-002", "type": "event", "schema_version": "RDM-1.0-draft",
            "case_id": "FLINT", "record_version": 1,
            "created_at": "2026-12-22T09:00:00Z", "recorded_at": "2026-12-22T09:00:00Z",
            "created_by": "ACT-0001", "sequence": 2, "action": "artifact_approved",
            "actor_id": "ACT-0001", "occurred_at": "2026-12-22T09:00:00Z",
            "target_object_id": artifact["id"], "target_object_type": "artifact",
            "event_type": "editorial_approval",
            "references": [{"target_type": "artifact", "target_id": artifact["id"]}],
            "rationale": "Synthetic test approval only.",
            "previous_event_id": "EVT-FLINT-001",
            "prev_event_hash": next(r for r in graph if r["type"] == "event")["event_hash"],
            "event_hash": ""
        }
        envelope = {
            "event_id": approval_event["id"],
            "event_type": approval_event["event_type"],
            "actor": approval_event["actor_id"],
            "timestamp": approval_event["occurred_at"],
            "references": approval_event["references"],
            "rationale": approval_event["rationale"],
            "prev_event_hash": approval_event["prev_event_hash"]
        }
        approval_event["event_hash"] = "sha256:" + hashlib.sha256(
            json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        graph.append(approval_event)
        artifact["publication_status"] = "approved"
        artifact["path"] = "outputs/approved-artifact.md"
        artifact["approval_review_id"] = review["id"]
        artifact["approval_event_id"] = approval_event["id"]
        artifact["manifest_hash"] = "sha256:" + "c" * 64
        self.assertEqual(validate_graph(graph), [])
        review["disposition"] = "no_opinion"
        self.assertTrue(any("approval Review must target this Artifact" in e for e in validate_graph(graph)))

    def test_correction_authority_must_be_human(self):
        graph = [dict(record) for record in self.graph]
        actor = next(r for r in graph if r["type"] == "actor")
        actor["actor_kind"] = "system"
        errors = validate_graph(graph)
        self.assertTrue(any("Correction authorized_by must be a human Actor" in error for error in errors))

    def test_supersession_requires_monotonic_version_and_acyclic_chain(self):
        graph = [dict(record) for record in self.graph]
        first = next(r for r in graph if r["type"] == "claim")
        second = dict(first)
        second["id"] = "CLM-FLINT-002"
        second["record_version"] = 1
        graph.append(second)
        first["supersedes"] = second["id"]
        second["supersedes"] = first["id"]
        first["record_version"] = 2
        second["record_version"] = 1
        errors = validate_graph(graph)
        self.assertTrue(any("supersession cycle detected" in error for error in errors))
        self.assertTrue(any("superseding record_version must exceed predecessor" in error for error in errors))

    def test_filesystem_hashes_and_lengths_match_source_and_artifact_bytes(self):
        graph = load_fixture()
        source = next(r for r in graph if r["type"] == "source")
        artifact = next(r for r in graph if r["type"] == "artifact")
        source_bytes = b"synthetic source capture"
        artifact_bytes = b"synthetic artifact output"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "captures").mkdir()
            (root / "outputs").mkdir()
            (root / "captures" / "source.bin").write_bytes(source_bytes)
            (root / "outputs" / "artifact.md").write_bytes(artifact_bytes)
            source_capture = source["preservation"]["artifacts"][0]
            source_capture.update({
                "path": "captures/source.bin",
                "byte_length": len(source_bytes),
                "sha256": "sha256:" + hashlib.sha256(source_bytes).hexdigest(),
            })
            artifact.update({
                "path": "outputs/artifact.md",
                "byte_length": len(artifact_bytes),
                "content_sha256": "sha256:" + hashlib.sha256(artifact_bytes).hexdigest(),
            })
            self.assertEqual(validate_filesystem(graph, root), [])

    def test_filesystem_validation_rejects_hash_and_length_mismatch(self):
        graph = load_fixture()
        source = next(r for r in graph if r["type"] == "source")
        capture = source["preservation"]["artifacts"][0]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "capture.bin").write_bytes(b"actual bytes")
            capture["path"] = "capture.bin"
            capture["byte_length"] = 999
            capture["sha256"] = "sha256:" + "0" * 64
            errors = validate_filesystem(graph, root)
            self.assertTrue(any("byte_length does not match" in error for error in errors))
            self.assertTrue(any("sha256 does not match" in error for error in errors))

    def test_filesystem_validation_rejects_path_traversal(self):
        graph = load_fixture()
        source = next(r for r in graph if r["type"] == "source")
        source["preservation"]["artifacts"][0]["path"] = "../outside.bin"
        errors = validate_filesystem(graph, Path("/tmp"))
        self.assertTrue(any("unsafe filesystem path" in error for error in errors))

if __name__ == "__main__":
    unittest.main()
