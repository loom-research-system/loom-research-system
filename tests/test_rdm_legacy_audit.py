import unittest
from pathlib import Path

from scripts.audit_legacy_artifact_records import audit


class LegacyArtifactAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit(Path(__file__).resolve().parents[1])

    def test_audit_covers_all_seventy_three_artifact_yaml_files(self):
        self.assertEqual(self.report["artifact_yaml_count"], 73)
        self.assertEqual(sum(self.report["prefix_counts"].values()), 73)

    def test_expected_legacy_families_are_present(self):
        self.assertEqual(self.report["prefix_counts"]["ACT"], 2)
        self.assertEqual(self.report["prefix_counts"]["CLM"], 9)
        self.assertEqual(self.report["prefix_counts"]["EVD"], 16)
        self.assertEqual(self.report["prefix_counts"]["EVT"], 18)
        self.assertEqual(self.report["prefix_counts"]["SRC"], 11)

    def test_known_filename_internal_id_mismatches_are_reported(self):
        self.assertEqual(
            set(self.report["filename_internal_id_mismatches"]),
            {
                "artifacts/ndaa/CLM-EROS-001.yaml",
                "artifacts/ndaa/EVT-EROS-001.yaml",
            },
        )

    def test_manifest_is_explicitly_unmapped(self):
        matches = [r for r in self.report["records"] if r["filename_prefix"] == "MANIFEST"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["classification"], "unmapped_manifest")

    def test_executed_legacy_schema_classification_counts(self):
        self.assertEqual(
            self.report["classification_counts"],
            {"legacy_schema_valid": 55, "legacy_schema_invalid": 17, "unmapped_manifest": 1},
        )
        self.assertEqual(self.report["duplicate_ids"], {})

    def test_all_seventeen_invalid_records_are_explicitly_identified(self):
        invalid_paths = {
            record["path"] for record in self.report["records"]
            if record["classification"] == "legacy_schema_invalid"
        }
        self.assertEqual(len(invalid_paths), 17)
        self.assertIn("artifacts/flint/EVT-FLINT-008.yaml", invalid_paths)
        self.assertIn("artifacts/ndaa/MECH-PROC-001.yaml", invalid_paths)
        self.assertIn("artifacts/eros-ndaa219/DIAG-EROS-001.yaml", invalid_paths)

    def test_legacy_case_and_version_fields_are_not_fabricated(self):
        self.assertEqual(self.report["records_missing_rdm_v1_common_fields"], 73)
        for record in self.report["records"]:
            self.assertIn("case_id", record["missing_rdm_v1_common_fields"])
            self.assertIn("schema_version", record["missing_rdm_v1_common_fields"])

    def test_lev_identifier_family_is_reported_without_renaming(self):
        lev = [r for r in self.report["records"] if r["filename_prefix"] == "LEV"]
        self.assertEqual(len(lev), 5)
        self.assertTrue(all(r["classification"] == "legacy_schema_invalid" for r in lev))
        self.assertTrue(all(r["id"].startswith("LEV-") for r in lev))


if __name__ == "__main__":
    unittest.main()
