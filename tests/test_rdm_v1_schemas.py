"""Schema and graph contract tests for the draft RDM v1 object set."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft7Validator

from loom_validator.rdm_v1 import SCHEMA_DIR, load_fixture, validate_graph, validate_record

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

if __name__ == "__main__":
    unittest.main()
