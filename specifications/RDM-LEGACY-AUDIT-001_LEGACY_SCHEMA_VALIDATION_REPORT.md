# RDM-LEGACY-AUDIT-001 — Legacy Artifact Schema Validation Report

**Status:** Executed, non-mutating audit; findings are descriptive, not a migration authorization.
**Branch commit tested:** 1bfaa252c78c79955a1f8f5e18f1776ec60a8957
**Workflow run:** 51104420997
**Audit output:** GitHub Actions artifact rdm-legacy-artifact-audit
**Scope:** All 73 YAML files under artifacts/ at the tested commit.

## 1. Results

| Classification | Records | Meaning |
|---|---:|---|
| Legacy schema valid | 55 | Pass the candidate existing schema selected by filename family |
| Legacy schema invalid | 17 | Fail one or more constraints in the candidate existing schema |
| Unmapped Manifest | 1 | No dedicated legacy Manifest schema is present |
| **Total** | **73** | Every artifact YAML path was parsed and classified |

No duplicate internal IDs were found. Two filename/internal-ID mismatches were detected. All 73 records lack the six prospective RDM v1 common fields: schema_version, case_id, record_version, created_at, recorded_at and created_by.

Legacy-schema validity does not imply RDM v1 conformance, semantic correctness, source integrity or complete reference closure. The audit did not rewrite any record.

## 2. Legacy-schema-invalid records

| Path | Internal ID | Findings |
|---|---|---|
| artifacts/eros-ndaa219/DEP-EROS-001.yaml | DEP-EROS-001 | ID does not satisfy unscoped DEP-#### schema pattern; valid_to is null but schema expects string |
| artifacts/eros-ndaa219/DIAG-EROS-001.yaml | DIAG-EROS-001 | Missing required ontology_concept_id |
| artifacts/eros-ndaa219/LEV-EROS-001.yaml | LEV-EROS-001 | ID family mismatch; type value mechanism is outside mechanism enum; effective_to is null |
| artifacts/eros-ndaa219/LEV-EROS-002.yaml | LEV-EROS-002 | Same three mechanism-schema issues |
| artifacts/eros-ndaa219/LEV-EROS-003.yaml | LEV-EROS-003 | Same three mechanism-schema issues |
| artifacts/eros-ndaa219/LEV-EROS-004.yaml | LEV-EROS-004 | Same three mechanism-schema issues |
| artifacts/eros-ndaa219/LEV-EROS-005.yaml | LEV-EROS-005 | Same three mechanism-schema issues |
| artifacts/eros-ndaa219/MECH-EROS-001.yaml | MECH-EROS-001 | ID does not satisfy unscoped MECH-#### pattern; type value mechanism is outside mechanism enum; effective_to is null |
| artifacts/eros-ndaa219/SRC-EROS-003.yaml | SRC-EROS-003 | copyright_status value copyrighted is outside the legacy schema enum |
| artifacts/eros-ndaa219/TRANS-EROS-001.yaml | TRANS-EROS-001 | ID does not satisfy unscoped TRANS-#### pattern |
| artifacts/flint/EVT-FLINT-008.yaml | EVT-FLINT-008 | Contains claim_id, which provenance-event schema currently disallows |
| artifacts/flint/EVT-FLINT-009.yaml | EVT-FLINT-009 | Contains claim_id, which provenance-event schema currently disallows |
| artifacts/ndaa/DEP-0001.yaml | DEP-0001 | valid_to is null but dependency schema expects string |
| artifacts/ndaa/DEP-0002.yaml | DEP-0002 | valid_to is null but dependency schema expects string |
| artifacts/ndaa/MECH-1100.yaml | MECH-1100 | type value mechanism is outside mechanism enum; effective_to is null |
| artifacts/ndaa/MECH-2190.yaml | MECH-2190 | type value mechanism is outside mechanism enum; effective_to is null |
| artifacts/ndaa/MECH-PROC-001.yaml | MECH-PROC-001 | ID does not satisfy unscoped MECH-#### pattern; type value mechanism is outside mechanism enum; effective_to is null |

These findings are schema/record compatibility defects, not findings that the underlying research concepts or events are false. Do not repair them by silently changing IDs, dropping fields or replacing null with an invented date.

## 3. Unmapped record

- artifacts/eros-ndaa219/MANIFEST-EROS-001.yaml — internal ID MANIFEST-EROS-001, type manifest. No dedicated legacy Manifest schema exists in the 15-schema legacy set. It remains distinct from the proposed RDM Artifact and must be evaluated against the publication-pipeline Manifest contract.

## 4. Identity and case findings

- Filename/internal-ID mismatch: artifacts/ndaa/CLM-EROS-001.yaml contains CLM-NDAA-001.
- Filename/internal-ID mismatch: artifacts/ndaa/EVT-EROS-001.yaml contains EVT-NDAA-001.
- No duplicate internal IDs were found.
- Directory-based case inference is provisional. The case label is not a field in the original YAML and cannot be treated as original provenance.
- Actor records are global registry entries, not ordinary case-scoped records.

## 5. Family counts

| Prefix | Count |
|---|---:|
| ACT | 2 |
| CLM | 9 |
| DEP | 3 |
| DIAG | 2 |
| EVD | 16 |
| EVT | 18 |
| LEV | 5 |
| MANIFEST | 1 |
| MECH | 4 |
| SRC | 11 |
| TRANS | 2 |

## 6. Migration disposition

1. Preserve every original file path, byte sequence, Git blob SHA and internal ID.
2. Keep the 55 schema-valid records under their legacy schemas until individually authorized for migration.
3. Treat the 17 invalid records as explicit legacy exceptions requiring reviewed dispositions. Do not normalize them in place.
4. Keep the Manifest outside the Artifact object until a separately governed mapping links the Manifest dependency declaration to an Artifact output.
5. Do not infer Verification or Review records from Event type labels. A separate assessment or human review must be evidenced independently.
6. Populate case_id, schema_version, record_version, created_at, recorded_at and created_by only in a newly versioned migration representation with provenance for each value. Never backfill the legacy originals.

## 7. Audit limitations

The audit parses YAML and validates records against a filename-family candidate schema. It does not establish that the candidate mapping is historically correct, validate every cross-record reference, verify preserved source bytes, recompute hashes, establish historical actor identity, or certify a complete case graph. The CI JSON report is the record-level machine-readable source for this execution.
