# RDM-MIG-REG-001 — Legacy Record Disposition Register

**Status:** Initial exhaustive disposition register; no record migration authorized or performed.
**Audit source:** RDM-LEGACY-AUDIT-001; workflow run 51106358605 (code and record audit passed).
**Scope:** 73 artifact YAML files at branch snapshot `1bfaa252c78c79955a1f8f5e18f1776ec60a8957`. Later commits changed audit documentation and regression assertions only.

## 1. Summary

- 55 records pass their candidate existing legacy schema.
- 17 records fail one or more constraints in the candidate existing legacy schema.
- 1 Manifest has no dedicated schema in the 15-file legacy schema set.
- 2 filename/internal-ID mismatches; 0 duplicate internal IDs.
- All 73 records lack the six prospective RDM v1 common fields.
- No legacy file was rewritten, reidentified or augmented.

“Legacy schema valid” means only that the current YAML document passes the candidate schema selected by filename family. It does not mean RDM v1 conformance or full semantic validity. Case labels below are directory-derived provisional classifications, not original record fields.

## 2. Per-record register

| # | Legacy path | Internal ID | Legacy type | Proposed object family | Legacy audit | Case inference | Exception |
|---:|---|---|---|---|---|---|---|
| 1 | `artifacts/actors/ACT-0001.yaml` | `ACT-0001` | human | Actor | legacy schema valid | global actor registry | — |
| 2 | `artifacts/actors/ACT-0002.yaml` | `ACT-0002` | human | Actor | legacy schema valid | global actor registry | — |
| 3 | `artifacts/eros-ndaa219/CLM-EROS-001.yaml` | `CLM-EROS-001` | claim | Claim | legacy schema valid | eros-ndaa219 | — |
| 4 | `artifacts/eros-ndaa219/CLM-EROS-002.yaml` | `CLM-EROS-002` | claim | Claim | legacy schema valid | eros-ndaa219 | — |
| 5 | `artifacts/eros-ndaa219/CLM-EROS-003.yaml` | `CLM-EROS-003` | claim | Claim | legacy schema valid | eros-ndaa219 | — |
| 6 | `artifacts/eros-ndaa219/CLM-EROS-004.yaml` | `CLM-EROS-004` | claim | Claim | legacy schema valid | eros-ndaa219 | — |
| 7 | `artifacts/eros-ndaa219/CLM-EROS-005.yaml` | `CLM-EROS-005` | claim | Claim | legacy schema valid | eros-ndaa219 | — |
| 8 | `artifacts/eros-ndaa219/DEP-EROS-001.yaml` | `DEP-EROS-001` | — | Governance Dependency | legacy schema invalid | eros-ndaa219 | — |
| 9 | `artifacts/eros-ndaa219/DIAG-EROS-001.yaml` | `DIAG-EROS-001` | diagnostic | Diagnostic | legacy schema invalid | eros-ndaa219 | — |
| 10 | `artifacts/eros-ndaa219/EVD-EROS-001.yaml` | `EVD-EROS-001` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 11 | `artifacts/eros-ndaa219/EVD-EROS-002.yaml` | `EVD-EROS-002` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 12 | `artifacts/eros-ndaa219/EVD-EROS-003.yaml` | `EVD-EROS-003` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 13 | `artifacts/eros-ndaa219/EVD-EROS-004.yaml` | `EVD-EROS-004` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 14 | `artifacts/eros-ndaa219/EVD-EROS-005.yaml` | `EVD-EROS-005` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 15 | `artifacts/eros-ndaa219/EVD-EROS-006.yaml` | `EVD-EROS-006` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 16 | `artifacts/eros-ndaa219/EVD-EROS-007.yaml` | `EVD-EROS-007` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 17 | `artifacts/eros-ndaa219/EVD-EROS-008.yaml` | `EVD-EROS-008` | evidence | Evidence | legacy schema valid | eros-ndaa219 | — |
| 18 | `artifacts/eros-ndaa219/EVT-EROS-001.yaml` | `EVT-EROS-001` | assessment_event | Event | legacy schema valid | eros-ndaa219 | — |
| 19 | `artifacts/eros-ndaa219/EVT-EROS-002.yaml` | `EVT-EROS-002` | assessment_event | Event | legacy schema valid | eros-ndaa219 | — |
| 20 | `artifacts/eros-ndaa219/EVT-EROS-003.yaml` | `EVT-EROS-003` | assessment_event | Event | legacy schema valid | eros-ndaa219 | — |
| 21 | `artifacts/eros-ndaa219/EVT-EROS-004.yaml` | `EVT-EROS-004` | assessment_event | Event | legacy schema valid | eros-ndaa219 | — |
| 22 | `artifacts/eros-ndaa219/EVT-EROS-005.yaml` | `EVT-EROS-005` | assessment_event | Event | legacy schema valid | eros-ndaa219 | — |
| 23 | `artifacts/eros-ndaa219/EVT-EROS-006.yaml` | `EVT-EROS-006` | demotion_event | Event | legacy schema valid | eros-ndaa219 | — |
| 24 | `artifacts/eros-ndaa219/EVT-EROS-007.yaml` | `EVT-EROS-007` | provenance_event | Event | legacy schema valid | eros-ndaa219 | — |
| 25 | `artifacts/eros-ndaa219/LEV-EROS-001.yaml` | `LEV-EROS-001` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 26 | `artifacts/eros-ndaa219/LEV-EROS-002.yaml` | `LEV-EROS-002` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 27 | `artifacts/eros-ndaa219/LEV-EROS-003.yaml` | `LEV-EROS-003` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 28 | `artifacts/eros-ndaa219/LEV-EROS-004.yaml` | `LEV-EROS-004` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 29 | `artifacts/eros-ndaa219/LEV-EROS-005.yaml` | `LEV-EROS-005` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 30 | `artifacts/eros-ndaa219/MANIFEST-EROS-001.yaml` | `MANIFEST-EROS-001` | manifest | Publication Manifest | unmapped — no legacy schema | eros-ndaa219 | — |
| 31 | `artifacts/eros-ndaa219/MECH-EROS-001.yaml` | `MECH-EROS-001` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 32 | `artifacts/eros-ndaa219/SRC-EROS-001.yaml` | `SRC-EROS-001` | source | Source | legacy schema valid | eros-ndaa219 | — |
| 33 | `artifacts/eros-ndaa219/SRC-EROS-002.yaml` | `SRC-EROS-002` | source | Source | legacy schema valid | eros-ndaa219 | — |
| 34 | `artifacts/eros-ndaa219/SRC-EROS-003.yaml` | `SRC-EROS-003` | source | Source | legacy schema invalid | eros-ndaa219 | — |
| 35 | `artifacts/eros-ndaa219/TRANS-EROS-001.yaml` | `TRANS-EROS-001` | — | Policy Transition (adjacent) | legacy schema invalid | eros-ndaa219 | — |
| 36 | `artifacts/flint/CLM-FLINT-001.yaml` | `CLM-FLINT-001` | claim | Claim | legacy schema valid | flint | — |
| 37 | `artifacts/flint/CLM-FLINT-002.yaml` | `CLM-FLINT-002` | claim | Claim | legacy schema valid | flint | — |
| 38 | `artifacts/flint/CLM-FLINT-003.yaml` | `CLM-FLINT-003` | claim | Claim | legacy schema valid | flint | — |
| 39 | `artifacts/flint/DIAG-FLINT-001.yaml` | `DIAG-FLINT-001` | diagnostic | Diagnostic | legacy schema valid | flint | — |
| 40 | `artifacts/flint/EVD-FLINT-001.yaml` | `EVD-FLINT-001` | evidence | Evidence | legacy schema valid | flint | — |
| 41 | `artifacts/flint/EVD-FLINT-002.yaml` | `EVD-FLINT-002` | evidence | Evidence | legacy schema valid | flint | — |
| 42 | `artifacts/flint/EVD-FLINT-003.yaml` | `EVD-FLINT-003` | evidence | Evidence | legacy schema valid | flint | — |
| 43 | `artifacts/flint/EVD-FLINT-004.yaml` | `EVD-FLINT-004` | evidence | Evidence | legacy schema valid | flint | — |
| 44 | `artifacts/flint/EVD-FLINT-005.yaml` | `EVD-FLINT-005` | evidence | Evidence | legacy schema valid | flint | — |
| 45 | `artifacts/flint/EVD-FLINT-006.yaml` | `EVD-FLINT-006` | evidence | Evidence | legacy schema valid | flint | — |
| 46 | `artifacts/flint/EVD-FLINT-007.yaml` | `EVD-FLINT-007` | evidence | Evidence | legacy schema valid | flint | — |
| 47 | `artifacts/flint/EVT-FLINT-001.yaml` | `EVT-FLINT-001` | verification_event | Event | legacy schema valid | flint | — |
| 48 | `artifacts/flint/EVT-FLINT-002.yaml` | `EVT-FLINT-002` | verification_event | Event | legacy schema valid | flint | — |
| 49 | `artifacts/flint/EVT-FLINT-003.yaml` | `EVT-FLINT-003` | assessment_event | Event | legacy schema valid | flint | — |
| 50 | `artifacts/flint/EVT-FLINT-004.yaml` | `EVT-FLINT-004` | promotion_event | Event | legacy schema valid | flint | — |
| 51 | `artifacts/flint/EVT-FLINT-005.yaml` | `EVT-FLINT-005` | verification_event | Event | legacy schema valid | flint | — |
| 52 | `artifacts/flint/EVT-FLINT-006.yaml` | `EVT-FLINT-006` | promotion_event | Event | legacy schema valid | flint | — |
| 53 | `artifacts/flint/EVT-FLINT-007.yaml` | `EVT-FLINT-007` | assessment_event | Event | legacy schema valid | flint | — |
| 54 | `artifacts/flint/EVT-FLINT-008.yaml` | `EVT-FLINT-008` | assessment_event | Event | legacy schema invalid | flint | — |
| 55 | `artifacts/flint/EVT-FLINT-009.yaml` | `EVT-FLINT-009` | assessment_event | Event | legacy schema invalid | flint | — |
| 56 | `artifacts/flint/SRC-FLINT-001.yaml` | `SRC-FLINT-001` | source | Source | legacy schema valid | flint | — |
| 57 | `artifacts/flint/SRC-FLINT-002.yaml` | `SRC-FLINT-002` | source | Source | legacy schema valid | flint | — |
| 58 | `artifacts/flint/SRC-FLINT-003.yaml` | `SRC-FLINT-003` | source | Source | legacy schema valid | flint | — |
| 59 | `artifacts/flint/SRC-FLINT-004.yaml` | `SRC-FLINT-004` | source | Source | legacy schema valid | flint | — |
| 60 | `artifacts/flint/SRC-FLINT-005.yaml` | `SRC-FLINT-005` | source | Source | legacy schema valid | flint | — |
| 61 | `artifacts/flint/SRC-FLINT-006.yaml` | `SRC-FLINT-006` | source | Source | legacy schema valid | flint | — |
| 62 | `artifacts/flint/SRC-FLINT-007.yaml` | `SRC-FLINT-007` | source | Source | legacy schema valid | flint | — |
| 63 | `artifacts/ndaa/CLM-EROS-001.yaml` | `CLM-NDAA-001` | claim | Claim | legacy schema valid | ndaa | filename mismatch |
| 64 | `artifacts/ndaa/DEP-0001.yaml` | `DEP-0001` | — | Governance Dependency | legacy schema invalid | ndaa | — |
| 65 | `artifacts/ndaa/DEP-0002.yaml` | `DEP-0002` | — | Governance Dependency | legacy schema invalid | ndaa | — |
| 66 | `artifacts/ndaa/EVD-NDAA-001.yaml` | `EVD-NDAA-001` | evidence | Evidence | legacy schema valid | ndaa | — |
| 67 | `artifacts/ndaa/EVT-EROS-001.yaml` | `EVT-NDAA-001` | assessment_event | Event | legacy schema valid | ndaa | filename mismatch |
| 68 | `artifacts/ndaa/EVT-NDAA-002.yaml` | `EVT-NDAA-002` | correction_event | Event | legacy schema valid | ndaa | — |
| 69 | `artifacts/ndaa/MECH-1100.yaml` | `MECH-1100` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | ndaa | — |
| 70 | `artifacts/ndaa/MECH-2190.yaml` | `MECH-2190` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | ndaa | — |
| 71 | `artifacts/ndaa/MECH-PROC-001.yaml` | `MECH-PROC-001` | mechanism | Policy Mechanism (adjacent) | legacy schema invalid | ndaa | — |
| 72 | `artifacts/ndaa/SRC-NDAA-001.yaml` | `SRC-NDAA-001` | source | Source | legacy schema valid | ndaa | — |
| 73 | `artifacts/ndaa/TRANS-0001.yaml` | `TRANS-0001` | — | Policy Transition (adjacent) | legacy schema valid | ndaa | — |

## 3. Disposition rules

1. **Legacy schema valid:** retain the exact original record under its legacy schema. Migration remains pending and requires an object-specific mapping and provenance.
2. **Legacy schema invalid:** preserve the original bytes, path and ID; record the exact validation defect; do not silently repair, rename or drop fields.
3. **Unmapped Manifest:** retain as a Manifest and evaluate under the publication-pipeline contract. Do not convert it into an Artifact.
4. **Filename/internal-ID mismatch:** the internal YAML ID remains the object identity; the filename is retained as a separate source locator. Any future rename requires an explicit, reviewed repository change and must not rewrite the internal ID.
5. **Directory-derived case inference:** may be copied into a new migration record only with a provenance statement that it was inferred from the repository path and approved by a human. It must not be represented as an original legacy field.
6. **Actor records:** remain in the global Actor registry. They are not assigned a case_id merely because they are referenced by a case.

## 4. Object-family interpretation

- Claim, Source, Evidence, Diagnostic, Event and Actor map to their corresponding RDM v1 concepts.
- Dependency, Policy Mechanism and Policy Transition remain adjacent domain object families and are not forced into the 13-object core.
- The 18 EVT files are Event records. Their legacy event type may say verification_event, assessment_event, promotion_event or correction_event, but that label does not prove a separate VER assessment object or REV human review exists.
- No first-class Request, Protocol, Observation, Verification, Review, Artifact or Correction object file was identified in the 73-file artifact inventory. This is a file-inventory finding only; it does not establish that no related research activity or records exist elsewhere.

## 5. Next migration gate

Before any legacy object is converted, the migration process must:
- retain and hash the exact original file bytes and Git blob identity;
- settle the canonical case registry and ID policy;
- map each field and preserve unmapped fields;
- resolve the 17 schema-invalid records through explicit reviewed exceptions;
- verify source and capture bytes before constructing preservation links;
- identify actual human review evidence before creating Review objects;
- distinguish assessment objects from action Events;
- produce new versioned records with migration provenance and a migration Event;
- validate the resulting graph and all publication dependencies.

This register is a controlled inventory and disposition baseline, not approval to migrate or publish any record.
