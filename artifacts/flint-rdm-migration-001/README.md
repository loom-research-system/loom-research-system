# FLINT-RDM-MIG-001 — Migration working snapshot

**Status:** incomplete, non-normative migration snapshot; not a validated full graph or release candidate.

This package maps only recovered legacy Sources, Evidence, Claims, one Diagnostic, and two unresolved legacy Actor aliases into the RDM v1 draft envelope. It retains four actual PDF preservation files whose byte hashes were recomputed. Three Source records remain metadata-only because their bytes were not recovered.

## Contents
- `SNAPSHOT.json`: identity, provenance, counts, limitations, blockers.
- `MIGRATION-REGISTER.md`: per-family migration dispositions and validation boundary.
- The complete `RDM_RECORDS.json`, individual record files, four PDF preservation artifacts, and SHA-256 package inventory are in the downloadable `FLINT-RDM-MIG-001.zip` handoff package.
- `RDM_RECORDS.json`: consolidated RDM draft records.
- `records/`: individual draft RDM JSON objects.
- `preservation/`: four PDF files with byte-level SHA-256 verification.
- `FILE_INTEGRITY.json`: package file sizes and SHA-256 digests.
- `provenance/`: migration mapping register, original Git blob references, and legacy source-hash register.

## Critical migration treatment
- Legacy IDs are preserved.
- `case_id: FLINT` is provisional, inferred from the legacy directory.
- `created_at` is retained only when the legacy record had a creation timestamp; otherwise the migration timestamp is used. `recorded_at` and `created_by` describe this migration snapshot, not historical authorship.
- Legacy Event records remain in their original repository paths and are pinned by Git blob SHA. They are not converted into canonical RDM Events. No Event sequence/hash chain is claimed.
- No Review, Verification, Observation, Request, Protocol, Artifact or Correction records are invented.
- Three Sources have `metadata_only` preservation and `evidence_eligible: false`; their linked legacy Evidence remains present but cannot be treated as fully preservation-verified.

## Validation status
Records are shaped against the RDM v1 draft contracts, but the snapshot is intentionally not declared graph-valid: the three unresolved source dependencies and missing object families are explicit blockers. A full `validate_rdm_v1_graph.py --check-files` run must be performed after the package is placed in a checkout containing the schemas and validator.
