"""Repository-wide loading and schema enforcement regression tests."""
import json
import tempfile
import unittest
from pathlib import Path

from loom_validator.validator import LoomValidator


INQUIRY_SCHEMA = """
$schema: "http://json-schema.org/draft-07/schema#"
type: object
required: [id, type, question]
properties:
  id: {type: string}
  type: {const: inquiry}
  question: {type: string, minLength: 5}
additionalProperties: false
"""


class RepositoryLoadingTests(unittest.TestCase):
    def test_loads_json_research_records_and_validates_matching_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "schemas").mkdir()
            (root / "research" / "inquiries").mkdir(parents=True)
            (root / "schemas" / "inquiry.schema.yaml").write_text(
                INQUIRY_SCHEMA, encoding="utf-8")
            record = {"id": "INQ-TEST-0001", "type": "inquiry",
                      "question": "Where is the record?"}
            (root / "research" / "inquiries" / "one.json").write_text(
                json.dumps(record), encoding="utf-8")
            validator = LoomValidator(root)
            validator.load_repository()
            self.assertIn("INQ-TEST-0001", validator.objects)
            self.assertEqual(validator.schema_errors, [])

    def test_external_package_mode_uses_repository_schemas(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "schemas").mkdir()
            package = root / "heritage-package"
            (package / "inquiries").mkdir(parents=True)
            (root / "schemas" / "inquiry.schema.yaml").write_text(
                INQUIRY_SCHEMA, encoding="utf-8")
            record = {"id": "INQ-TEST-0003", "type": "inquiry",
                      "question": "Can the panel count be reconciled?"}
            (package / "inquiries" / "inquiry.json").write_text(
                json.dumps(record), encoding="utf-8")
            validator = LoomValidator(root)
            validator.load_repository(package_root=package)
            self.assertIn("INQ-TEST-0003", validator.objects)
            self.assertEqual(validator.schema_errors, [])


    def test_package_manifest_is_not_treated_as_a_research_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "schemas").mkdir()
            package = root / "heritage-package"
            (package / "inquiries").mkdir(parents=True)
            (root / "schemas" / "inquiry.schema.yaml").write_text(
                INQUIRY_SCHEMA, encoding="utf-8")
            (package / "MANIFEST.json").write_text(json.dumps({
                "bundle_status": "draft", "records": {"inquiries": 1}
            }), encoding="utf-8")
            record = {"id": "INQ-TEST-0004", "type": "inquiry",
                      "question": "Can the panel count be reconciled?"}
            (package / "inquiries" / "inquiry.json").write_text(
                json.dumps(record), encoding="utf-8")
            validator = LoomValidator(root)
            validator.load_repository(package_root=package)
            self.assertIn("INQ-TEST-0004", validator.objects)
            self.assertEqual(validator.schema_errors, [])

    def test_malformed_json_in_research_is_not_silently_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "research" / "claims"
            target.mkdir(parents=True)
            (target / "broken.json").write_text("{not json", encoding="utf-8")
            validator = LoomValidator(root)
            validator.load_repository()
            self.assertIn("REPOSITORY-001",
                          {error.rule_code for error in validator.schema_errors})

    def test_research_record_without_schema_mapping_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "research" / "misc"
            target.mkdir(parents=True)
            (target / "unknown.json").write_text(json.dumps({
                "id": "CUSTOM-0001", "type": "unregistered_object"
            }), encoding="utf-8")
            validator = LoomValidator(root)
            validator.load_repository()
            self.assertIn("SCHEMA-001",
                          {error.rule_code for error in validator.schema_errors})

    def test_schema_violation_is_reported_with_record_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "schemas").mkdir()
            (root / "research" / "inquiries").mkdir(parents=True)
            (root / "schemas" / "inquiry.schema.yaml").write_text(
                INQUIRY_SCHEMA, encoding="utf-8")
            (root / "research" / "inquiries" / "bad.json").write_text(
                json.dumps({"id": "INQ-TEST-0002", "type": "inquiry",
                            "question": "no"}), encoding="utf-8")
            validator = LoomValidator(root)
            validator.load_repository()
            self.assertIn("SCHEMA-003",
                          {error.rule_code for error in validator.schema_errors})
            self.assertIn("INQ-TEST-0002",
                          {error.object_id for error in validator.schema_errors})


if __name__ == "__main__":
    unittest.main()
