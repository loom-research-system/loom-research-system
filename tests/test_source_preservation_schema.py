"""Schema-level regression tests for source preservation policy v1.0."""
import copy
import unittest
from pathlib import Path

import jsonschema
import yaml


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = yaml.safe_load((ROOT / "schemas" / "source.schema.yaml").read_text(encoding="utf-8"))
VALIDATOR = jsonschema.Draft7Validator(SCHEMA, format_checker=jsonschema.FormatChecker())

HASH_A = "sha256:" + "a" * 64
HASH_B = "sha256:" + "b" * 64


def source_record():
    return {
        "id": "SRC-TEST-001",
        "type": "source",
        "title": "Test secondary webpage",
        "publisher": "Test publisher",
        "date": "2026-12-01",
        "primary_secondary": "secondary",
        "independence": True,
        "independence_basis": "Different authoring institution and underlying research process.",
        "retrieved": True,
        "retrieval_method": "web_page",
        "source_format": "html",
        "url": "https://example.org/report",
        "document_hash": None,
        "copyright_status": "unknown",
        "source_assessment": {
            "quality_rating": "moderate",
            "factors": ["test fixture"],
            "rationale": "Schema test only; not a factual source assessment."
        },
        "preservation": {
            "policy_version": "LOOM-PRES-1.0",
            "level": "rendered_capture",
            "original_hash_status": "pending",
            "inspected_at": "2026-12-16T10:00:00Z",
            "inspection_method": "rendered_capture_review",
            "evidence_eligible": True,
            "artifacts": [{
                "artifact_id": "CAP-TEST-001",
                "artifact_type": "pdf_capture",
                "path": "sources/captures/report.pdf",
                "media_type": "application/pdf",
                "byte_length": 1024,
                "sha256": HASH_A,
                "captured_at": "2026-12-16T09:59:00Z",
                "capture_method": "Browser print-to-PDF; all pages reviewed",
                "capture_tool_version": "Browser print engine version recorded by operator",
                "capture_url": "https://example.org/report",
                "completeness": "complete",
                "limitations": ["Does not authenticate the publisher's original server-side bytes."]
            }],
            "limitations": ["Rendered view only; dynamic or hidden content may not be represented."]
        }
    }


class SourcePreservationSchemaTests(unittest.TestCase):
    def assert_valid(self, record):
        errors = list(VALIDATOR.iter_errors(record))
        self.assertEqual([], [e.message for e in errors])

    def assert_invalid(self, record):
        self.assertTrue(list(VALIDATOR.iter_errors(record)))

    def test_hashed_rendered_capture_with_pending_original_hash_is_valid(self):
        self.assert_valid(source_record())

    def test_original_bytes_require_verified_original_hash(self):
        record = source_record()
        record["preservation"].update({
            "level": "original_bytes",
            "original_hash_status": "verified",
            "artifacts": [{
                **record["preservation"]["artifacts"][0],
                "artifact_type": "original_source_bytes",
                "sha256": HASH_A
            }]
        })
        record["document_hash"] = HASH_A
        self.assert_valid(record)


    def test_primary_pdf_may_use_pending_original_hash_when_capture_is_preserved(self):
        record = source_record()
        record["primary_secondary"] = "primary"
        record["source_format"] = "pdf"
        record["preservation"]["level"] = "rendered_capture"
        record["preservation"]["original_hash_status"] = "pending"
        record["document_hash"] = None
        self.assert_valid(record)

    def test_original_bytes_level_cannot_omit_original_document_hash(self):
        record = source_record()
        record["preservation"].update({
            "level": "original_bytes",
            "original_hash_status": "verified",
            "artifacts": [{
                **record["preservation"]["artifacts"][0],
                "artifact_type": "original_source_bytes",
                "sha256": HASH_A
            }]
        })
        record["document_hash"] = None
        self.assert_invalid(record)

    def test_pending_hash_without_a_preserved_capture_is_invalid(self):
        record = source_record()
        record["preservation"]["artifacts"] = []
        self.assert_invalid(record)

    def test_pending_hash_with_metadata_only_level_is_invalid(self):
        record = source_record()
        record["preservation"].update({
            "level": "metadata_only",
            "inspection_method": "metadata_only",
            "evidence_eligible": False,
            "artifacts": []
        })
        self.assert_invalid(record)

    def test_metadata_only_url_record_is_valid_but_not_evidence_eligible(self):
        record = source_record()
        record["preservation"].update({
            "level": "metadata_only",
            "original_hash_status": "not_applicable",
            "inspection_method": "metadata_only",
            "evidence_eligible": False,
            "artifacts": [],
            "limitations": ["URL and access timestamp only; not preserved evidence."]
        })
        self.assert_valid(record)

    def test_capture_hash_must_be_sha256(self):
        record = source_record()
        record["preservation"]["artifacts"][0]["sha256"] = "pending"
        self.assert_invalid(record)

    def test_capture_path_must_be_repository_relative(self):
        record = source_record()
        record["preservation"]["artifacts"][0]["path"] = "/tmp/report.pdf"
        self.assert_invalid(record)

    def test_capture_must_disclose_completeness_and_limitations(self):
        record = source_record()
        del record["preservation"]["artifacts"][0]["limitations"]
        self.assert_invalid(record)

    def test_legacy_capture_fields_remain_schema_compatible_during_migration(self):
        record = source_record()
        record.update({
            "capture_format": "pdf_print_capture",
            "capture_filename": "report.pdf",
            "capture_bytes": 1024,
            "capture_timestamp": "2026-12-16T09:59:00Z",
            "capture_note": "Legacy descriptive fields retained pending record migration."
        })
        self.assert_valid(record)


if __name__ == "__main__":
    unittest.main()
