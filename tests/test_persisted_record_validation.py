"""Tests for non-vacuous persisted inquiry and plan validation."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml
from scripts import validate_research_records as persisted


INQUIRY_SCHEMA = {
    "type": "object",
    "required": ["id", "type", "question"],
    "properties": {
        "id": {"type": "string"},
        "type": {"const": "inquiry"},
        "question": {"type": "string", "minLength": 5},
    },
    "additionalProperties": False,
}
PLAN_SCHEMA = {
    "type": "object",
    "required": ["id", "type", "inquiry_id", "status"],
    "properties": {
        "id": {"type": "string"},
        "type": {"const": "research_plan"},
        "inquiry_id": {"type": "string"},
        "status": {"type": "string"},
    },
    "additionalProperties": False,
}


class PersistedRecordValidationTests(unittest.TestCase):
    def _repo(self, root):
        (root / "schemas").mkdir()
        (root / "research" / "inquiries").mkdir(parents=True)
        (root / "research" / "plans").mkdir(parents=True)
        (root / "schemas" / "inquiry.schema.yaml").write_text(
            yaml.safe_dump(INQUIRY_SCHEMA), encoding="utf-8")
        (root / "schemas" / "research_plan.schema.yaml").write_text(
            yaml.safe_dump(PLAN_SCHEMA), encoding="utf-8")

    def test_empty_persisted_record_set_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            with patch.object(persisted, "ROOT", root):
                self.assertEqual(persisted.main(), 1)

    def test_missing_plan_set_fails_even_when_inquiry_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            (root / "research" / "inquiries" / "one.json").write_text(
                json.dumps({"id": "INQ-1", "type": "inquiry",
                            "question": "What happened?"}), encoding="utf-8")
            with patch.object(persisted, "ROOT", root):
                self.assertEqual(persisted.main(), 1)

    def test_real_persisted_inquiry_and_plan_records_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            (root / "research" / "inquiries" / "one.json").write_text(
                json.dumps({"id": "INQ-1", "type": "inquiry",
                            "question": "What happened?"}), encoding="utf-8")
            (root / "research" / "plans" / "one.json").write_text(
                json.dumps({"id": "PLAN-1", "type": "research_plan",
                            "inquiry_id": "INQ-1", "status": "ready"}),
                encoding="utf-8")
            with patch.object(persisted, "ROOT", root):
                self.assertEqual(persisted.main(), 0)


if __name__ == "__main__":
    unittest.main()
