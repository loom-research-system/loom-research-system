#!/usr/bin/env python3
"""Validate a supplied RDM v1 JSON/YAML object graph and optional retained bytes."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from loom_validator.rdm_v1 import ROOT, validate_filesystem, validate_graph


def load_records(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8-sig")
    data = json.loads(raw) if path.suffix.lower() == ".json" else yaml.safe_load(raw)
    if isinstance(data, dict):
        records = list(data.values())
    elif isinstance(data, list):
        records = data
    else:
        raise ValueError("RDM graph input must be a list or a mapping of records")
    if not all(isinstance(record, dict) for record in records):
        raise ValueError("every RDM graph entry must be an object")
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, required=True, help="JSON or YAML graph file (list or mapping)")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--check-files", action="store_true", help="recompute declared Source and Artifact file hashes/lengths")
    args = parser.parse_args()
    records = load_records(args.records)
    errors = validate_graph(records)
    if args.check_files:
        errors.extend(validate_filesystem(records, args.repo_root))
    if errors:
        print("\n".join(errors))
        return 1
    print(f"RDM v1 graph passed validation: {len(records)} records" +
          ("; filesystem integrity checked" if args.check_files else "; filesystem integrity not requested"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
