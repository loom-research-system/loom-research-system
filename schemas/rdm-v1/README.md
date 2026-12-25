# RDM v1 draft schema set

This directory contains 13 prospective JSON Schema Draft-07 contracts for the canonical research object model approved as an implementation design baseline.

**Status:** draft, non-normative, not adopted or frozen. These schemas do not replace the existing legacy schemas in `schemas/`. They do not automatically apply to existing YAML records.

Object schemas: Request/Inquiry, Protocol, Source, Evidence, Observation, Claim, Verification, Review, Diagnostic, Artifact, Correction, Event and Actor.

Run the schema and graph tests:

```bash
python -m unittest tests.test_rdm_v1_schemas -v
python -m loom_validator.rdm_v1
python scripts/validate_rdm_v1_graph.py --records tests/fixtures/rdm-v1/valid_minimal_graph.json
# For a real graph with retained bytes:
python scripts/validate_rdm_v1_graph.py --records path/to/rdm-graph.yaml --repo-root . --check-files
```

The synthetic graph fixture is a contract test only. It is not a historical or evidentiary record. The graph validator checks schema shape, typed references, case boundaries, Event target types and per-case Event sequence uniqueness; source/evidence preservation links; selected temporal ordering; human review and correction authority; external-adversarial reviewer independence; Artifact approval bindings; and acyclic, version-increasing supersession. It exposes a separate validate_filesystem() helper and a CLI with --check-files that recompute declared Source preservation and Artifact output hashes/byte lengths when invoked; these checks are tested but not yet wired into the repository-wide release validator. Manifest/G1/S9 closure remains in a separate dry-run interface set under `schemas/publication-v1/`; see `specifications/RDM-G1-S9-INTERFACE-RECONCILIATION-001.md`. The publication schemas do not yet implement semantic closure, event-chain validation, M7 review/approval ordering, or release-integrity recomputation. Complete PL-307 state transitions, Actor authority/capacity rules and all temporal relationships also remain open.

See:
- `specifications/RDM-ADR-001_RESEARCH_DATA_MODEL_ARCHITECTURE_DECISIONS.md`
- `specifications/RDM-DMS-001_RESEARCH_DATA_MODEL_FIELD_CONTRACTS.md`
- `specifications/RDM-MAP-001_LEGACY_RECORD_MIGRATION_MAP.md`
- `specifications/RDM-LIFE-001_RESEARCH_OBJECT_LIFECYCLE.md`
