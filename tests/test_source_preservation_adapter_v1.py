import hashlib
import tempfile
import unittest
from pathlib import Path

from loom_validator.source_preservation_v1 import derive_preservation_summary


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def make_source(source_id, level, artifact_specs, original_status="pending", original_hash=None):
    return {
        "id": source_id,
        "type": "source",
        "schema_version": "RDM-1.0-draft",
        "case_id": "TEST",
        "record_version": 1,
        "created_at": "2026-12-22T10:00:00Z",
        "recorded_at": "2026-12-22T10:00:00Z",
        "created_by": "ACT-0001",
        "title": "Synthetic preservation test source",
        "publisher": "Synthetic test publisher",
        "primary_secondary": "secondary",
        "independence": True,
        "retrieval_status": "retrieved",
        "retrieved_at": "2026-12-22T10:00:00Z",
        "retrieval_method": "test_fixture",
        "copyright_status": "unknown",
        "source_assessment": {"rationale": "Synthetic test only."},
        "preservation": {
            "policy_version": "LOOM-PRES-1.0",
            "level": level,
            "original_hash_status": original_status,
            "original_sha256": original_hash,
            "artifacts": artifact_specs,
            "limitations": ["Synthetic fixture; no publisher authenticity claim."],
            "inspection_method": (
                "direct_file_review" if level == "original_bytes"
                else "archive_capture_review" if level == "archival_capture"
                else "rendered_capture_review" if level == "rendered_capture"
                else "metadata_only"
            ),
            "evidence_eligible": level != "metadata_only"
        }
    }


class SourcePreservationAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.capture = b"archival capture bytes"
        (self.root / "capture.warc").write_bytes(self.capture)
        self.artifact = {
            "artifact_id": "CAP-TEST-001",
            "artifact_type": "warc_capture",
            "path": "capture.warc",
            "media_type": "application/warc",
            "byte_length": len(self.capture),
            "sha256": digest(self.capture),
            "captured_at": "2026-12-22T10:00:00Z",
            "capture_method": "Synthetic fixture write.",
            "completeness": "complete",
            "limitations": ["Synthetic bytes."]
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_pending_original_hash_maps_to_capture_hash_verified(self):
        source = make_source("SRC-TEST-001", "archival_capture", [self.artifact])
        summary, blobs, errors = derive_preservation_summary([source], self.root, {"SRC-TEST-001"})
        self.assertEqual(errors, [])
        self.assertEqual(summary["sources"][0]["preservation_level"], "P2")
        self.assertEqual(summary["sources"][0]["hash_state"], "capture_hash_verified")
        self.assertEqual(blobs, {"CAP-TEST-001": self.capture})

    def test_p1_original_bytes_requires_and_preserves_original_hash_identity(self):
        original = b"publisher original bytes"
        (self.root / "original.pdf").write_bytes(original)
        artifact = {
            **self.artifact,
            "artifact_id": "CAP-TEST-002",
            "artifact_type": "original_source_bytes",
            "path": "original.pdf",
            "byte_length": len(original),
            "sha256": digest(original)
        }
        source = make_source("SRC-TEST-002", "original_bytes", [artifact], "verified", digest(original))
        summary, blobs, errors = derive_preservation_summary([source], self.root)
        self.assertEqual(errors, [])
        self.assertEqual(summary["sources"][0]["preservation_level"], "P1")
        self.assertEqual(summary["sources"][0]["hash_state"], "original_hash_verified")
        self.assertEqual(blobs["CAP-TEST-002"], original)

    def test_capture_hash_is_not_mislabeled_as_original_hash(self):
        source = make_source("SRC-TEST-003", "rendered_capture", [self.artifact], "pending")
        summary, _, errors = derive_preservation_summary([source], self.root)
        self.assertEqual(errors, [])
        self.assertEqual(summary["sources"][0]["hash_state"], "capture_hash_verified")

    def test_metadata_only_maps_to_reference_only_without_artifacts(self):
        source = make_source("SRC-TEST-004", "metadata_only", [], "not_applicable")
        summary, blobs, errors = derive_preservation_summary([source], self.root)
        self.assertEqual(errors, [])
        self.assertEqual(summary["sources"][0]["preservation_level"], "P0")
        self.assertEqual(summary["sources"][0]["hash_state"], "preservation_unavailable")
        self.assertEqual(blobs, {})

    def test_p2_requires_complete_archival_capture(self):
        artifact = {**self.artifact, "completeness": "partial", "limitations": ["Missing pages."]}
        source = make_source("SRC-TEST-011", "archival_capture", [artifact])
        _, _, errors = derive_preservation_summary([source], self.root)
        self.assertTrue(any("P2 archival captures must be marked complete" in item for item in errors))

    def test_verified_original_hash_status_requires_original_digest(self):
        source = make_source("SRC-TEST-012", "archival_capture", [self.artifact], "verified", None)
        _, _, errors = derive_preservation_summary([source], self.root)
        self.assertTrue(any("verified original_hash_status requires original_sha256" in item for item in errors))

    def test_pending_original_hash_cannot_carry_a_digest(self):
        source = make_source("SRC-TEST-013", "archival_capture", [self.artifact], "pending", digest(b"unverified"))
        _, _, errors = derive_preservation_summary([source], self.root)
        self.assertTrue(any("must not carry original_sha256" in item for item in errors))

    def test_byte_substitution_fails_closed(self):
        source = make_source("SRC-TEST-005", "archival_capture", [self.artifact])
        (self.root / "capture.warc").write_bytes(b"substituted")
        _, _, errors = derive_preservation_summary([source], self.root)
        self.assertTrue(any("SHA-256 mismatch" in item for item in errors))

    def test_byte_length_mismatch_fails_closed(self):
        source = make_source("SRC-TEST-006", "archival_capture", [{**self.artifact, "byte_length": 999}])
        _, _, errors = derive_preservation_summary([source], self.root)
        self.assertTrue(any("byte_length mismatch" in item for item in errors))

    def test_parent_traversal_path_fails_closed(self):
        source = make_source("SRC-TEST-007", "archival_capture", [{**self.artifact, "path": "../capture.warc"}])
        _, _, errors = derive_preservation_summary([source], self.root)
        self.assertTrue(any("parent traversal" in item for item in errors))

    def test_missing_required_source_fails_closed(self):
        source = make_source("SRC-TEST-008", "archival_capture", [self.artifact])
        _, _, errors = derive_preservation_summary([source], self.root, {"SRC-TEST-008", "SRC-TEST-999"})
        self.assertTrue(any("lacks Sources" in item for item in errors))

    def test_duplicate_capture_artifact_assignment_fails_closed(self):
        first = make_source("SRC-TEST-009", "archival_capture", [self.artifact])
        second = make_source("SRC-TEST-010", "archival_capture", [self.artifact])
        _, _, errors = derive_preservation_summary([first, second], self.root)
        self.assertTrue(any("assigned more than once" in item for item in errors))


if __name__ == "__main__":
    unittest.main()
