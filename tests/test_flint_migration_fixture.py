"""Regression tests for the non-normative Flint RDM migration snapshot.

The fixture intentionally preserves three legacy Evidence records whose Sources
remain P0 metadata-only. Schema validity is tested separately from graph
acceptance: those three dependencies must keep the graph blocked.
"""
import gzip
import json
import unittest
from pathlib import Path

from loom_validator.rdm_v1 import validate_graph, validate_record

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "rdm-v1" / "flint_migration_001.json.gz"
EXPECTED_P0_EVIDENCE = {
    "EVD-FLINT-003": "SRC-FLINT-003",
    "EVD-FLINT-004": "SRC-FLINT-004",
    "EVD-FLINT-007": "SRC-FLINT-007",
}


def load_migration_records():
    with gzip.open(FIXTURE, "rt", encoding="utf-8") as stream:
        snapshot = json.load(stream)
    records = [
        record
        for collection in snapshot["records"].values()
        for record in collection
    ]
    return snapshot, records


class FlintMigrationFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot, cls.records = load_migration_records()
        cls.by_id = {record["id"]: record for record in cls.records}

    def test_fixture_identity_and_record_counts_are_stable(self):
        self.assertEqual(self.snapshot["snapshot_id"], "FLINT-RDM-MIG-001")
        self.assertEqual(self.snapshot["schema_version"], "RDM-1.0-draft")
        self.assertEqual(
            {kind: len(items) for kind, items in self.snapshot["records"].items()},
            {"actors": 2, "sources": 7, "evidence": 7, "claims": 3, "diagnostics": 1},
        )
        self.assertEqual(len(self.records), 20)

    def test_every_migrated_record_passes_its_actual_branch_schema(self):
        failures = {
            record["id"]: validate_record(record)
            for record in self.records
            if validate_record(record)
        }
        self.assertEqual(failures, {})

    def test_only_the_three_expected_p0_dependencies_block_graph_acceptance(self):
        errors = validate_graph(self.records)
        expected = {
            f"{evidence_id}: Source preservation level is not evidence-eligible"
            for evidence_id in EXPECTED_P0_EVIDENCE
        } | {
            f"{evidence_id}: preservation_artifact_id is not present on referenced Source"
            for evidence_id in EXPECTED_P0_EVIDENCE
        }
        self.assertEqual(set(errors), expected)

    def test_p0_dependencies_are_explicit_and_acceptance_remains_blocked(self):
        for evidence_id, source_id in EXPECTED_P0_EVIDENCE.items():
            with self.subTest(evidence=evidence_id):
                source = self.by_id[source_id]
                evidence = self.by_id[evidence_id]
                preservation = source["preservation"]
                self.assertEqual(preservation["level"], "metadata_only")
                self.assertEqual(preservation["original_hash_status"], "pending")
                self.assertFalse(preservation["evidence_eligible"])
                self.assertEqual(preservation["artifacts"], [])
                self.assertEqual(evidence["source_id"], source_id)
                self.assertNotIn("preservation_artifact_id", evidence)

        # A clean graph is the acceptance condition for this migration input.
        # The expected P0 errors are preserved, not waived or rewritten.
        self.assertNotEqual(validate_graph(self.records), [])


if __name__ == "__main__":
    unittest.main()
