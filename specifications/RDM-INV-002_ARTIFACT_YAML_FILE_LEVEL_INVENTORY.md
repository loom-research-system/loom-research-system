# RDM-INV-002 — Artifact YAML File-Level Inventory

**Status:** Inventory index; not a schema-conformance report or migration authorization.
**Branch snapshot:** `30475b828cc0cae0f367fd2d2ee88830f171af22`
**Artifact YAML count:** 73

## Family counts

| File prefix | Count | Preliminary family |
|---|---:|---|
| `ACT` | 2 | Actor |
| `CLM` | 9 | Claim |
| `DEP` | 3 | Governance Dependency |
| `DIAG` | 2 | Diagnostic |
| `EVD` | 16 | Evidence |
| `EVT` | 18 | Event |
| `LEV` | 5 | Legacy mechanism-family record |
| `MANIFEST` | 1 | Publication Manifest |
| `MECH` | 4 | Policy Mechanism |
| `SRC` | 11 | Source |
| `TRANS` | 2 | Policy Transition |

## File index

The path token is a filename-derived candidate identifier. It is not asserted to equal the internal YAML ID unless that file was separately inspected. Two known internal/path mismatches are recorded below.

| Path | Path token | Preliminary family |
|---|---|---|
| `artifacts/actors/ACT-0001.yaml` | `ACT-0001` | Actor |
| `artifacts/actors/ACT-0002.yaml` | `ACT-0002` | Actor |
| `artifacts/eros-ndaa219/CLM-EROS-001.yaml` | `CLM-EROS-001` | Claim |
| `artifacts/eros-ndaa219/CLM-EROS-002.yaml` | `CLM-EROS-002` | Claim |
| `artifacts/eros-ndaa219/CLM-EROS-003.yaml` | `CLM-EROS-003` | Claim |
| `artifacts/eros-ndaa219/CLM-EROS-004.yaml` | `CLM-EROS-004` | Claim |
| `artifacts/eros-ndaa219/CLM-EROS-005.yaml` | `CLM-EROS-005` | Claim |
| `artifacts/eros-ndaa219/DEP-EROS-001.yaml` | `DEP-EROS-001` | Governance Dependency |
| `artifacts/eros-ndaa219/DIAG-EROS-001.yaml` | `DIAG-EROS-001` | Diagnostic |
| `artifacts/eros-ndaa219/EVD-EROS-001.yaml` | `EVD-EROS-001` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-002.yaml` | `EVD-EROS-002` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-003.yaml` | `EVD-EROS-003` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-004.yaml` | `EVD-EROS-004` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-005.yaml` | `EVD-EROS-005` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-006.yaml` | `EVD-EROS-006` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-007.yaml` | `EVD-EROS-007` | Evidence |
| `artifacts/eros-ndaa219/EVD-EROS-008.yaml` | `EVD-EROS-008` | Evidence |
| `artifacts/eros-ndaa219/EVT-EROS-001.yaml` | `EVT-EROS-001` | Event |
| `artifacts/eros-ndaa219/EVT-EROS-002.yaml` | `EVT-EROS-002` | Event |
| `artifacts/eros-ndaa219/EVT-EROS-003.yaml` | `EVT-EROS-003` | Event |
| `artifacts/eros-ndaa219/EVT-EROS-004.yaml` | `EVT-EROS-004` | Event |
| `artifacts/eros-ndaa219/EVT-EROS-005.yaml` | `EVT-EROS-005` | Event |
| `artifacts/eros-ndaa219/EVT-EROS-006.yaml` | `EVT-EROS-006` | Event |
| `artifacts/eros-ndaa219/EVT-EROS-007.yaml` | `EVT-EROS-007` | Event |
| `artifacts/eros-ndaa219/LEV-EROS-001.yaml` | `LEV-EROS-001` | Legacy mechanism-family record |
| `artifacts/eros-ndaa219/LEV-EROS-002.yaml` | `LEV-EROS-002` | Legacy mechanism-family record |
| `artifacts/eros-ndaa219/LEV-EROS-003.yaml` | `LEV-EROS-003` | Legacy mechanism-family record |
| `artifacts/eros-ndaa219/LEV-EROS-004.yaml` | `LEV-EROS-004` | Legacy mechanism-family record |
| `artifacts/eros-ndaa219/LEV-EROS-005.yaml` | `LEV-EROS-005` | Legacy mechanism-family record |
| `artifacts/eros-ndaa219/MANIFEST-EROS-001.yaml` | `MANIFEST-EROS-001` | Publication Manifest |
| `artifacts/eros-ndaa219/MECH-EROS-001.yaml` | `MECH-EROS-001` | Policy Mechanism |
| `artifacts/eros-ndaa219/SRC-EROS-001.yaml` | `SRC-EROS-001` | Source |
| `artifacts/eros-ndaa219/SRC-EROS-002.yaml` | `SRC-EROS-002` | Source |
| `artifacts/eros-ndaa219/SRC-EROS-003.yaml` | `SRC-EROS-003` | Source |
| `artifacts/eros-ndaa219/TRANS-EROS-001.yaml` | `TRANS-EROS-001` | Policy Transition |
| `artifacts/flint/CLM-FLINT-001.yaml` | `CLM-FLINT-001` | Claim |
| `artifacts/flint/CLM-FLINT-002.yaml` | `CLM-FLINT-002` | Claim |
| `artifacts/flint/CLM-FLINT-003.yaml` | `CLM-FLINT-003` | Claim |
| `artifacts/flint/DIAG-FLINT-001.yaml` | `DIAG-FLINT-001` | Diagnostic |
| `artifacts/flint/EVD-FLINT-001.yaml` | `EVD-FLINT-001` | Evidence |
| `artifacts/flint/EVD-FLINT-002.yaml` | `EVD-FLINT-002` | Evidence |
| `artifacts/flint/EVD-FLINT-003.yaml` | `EVD-FLINT-003` | Evidence |
| `artifacts/flint/EVD-FLINT-004.yaml` | `EVD-FLINT-004` | Evidence |
| `artifacts/flint/EVD-FLINT-005.yaml` | `EVD-FLINT-005` | Evidence |
| `artifacts/flint/EVD-FLINT-006.yaml` | `EVD-FLINT-006` | Evidence |
| `artifacts/flint/EVD-FLINT-007.yaml` | `EVD-FLINT-007` | Evidence |
| `artifacts/flint/EVT-FLINT-001.yaml` | `EVT-FLINT-001` | Event |
| `artifacts/flint/EVT-FLINT-002.yaml` | `EVT-FLINT-002` | Event |
| `artifacts/flint/EVT-FLINT-003.yaml` | `EVT-FLINT-003` | Event |
| `artifacts/flint/EVT-FLINT-004.yaml` | `EVT-FLINT-004` | Event |
| `artifacts/flint/EVT-FLINT-005.yaml` | `EVT-FLINT-005` | Event |
| `artifacts/flint/EVT-FLINT-006.yaml` | `EVT-FLINT-006` | Event |
| `artifacts/flint/EVT-FLINT-007.yaml` | `EVT-FLINT-007` | Event |
| `artifacts/flint/EVT-FLINT-008.yaml` | `EVT-FLINT-008` | Event |
| `artifacts/flint/EVT-FLINT-009.yaml` | `EVT-FLINT-009` | Event |
| `artifacts/flint/SRC-FLINT-001.yaml` | `SRC-FLINT-001` | Source |
| `artifacts/flint/SRC-FLINT-002.yaml` | `SRC-FLINT-002` | Source |
| `artifacts/flint/SRC-FLINT-003.yaml` | `SRC-FLINT-003` | Source |
| `artifacts/flint/SRC-FLINT-004.yaml` | `SRC-FLINT-004` | Source |
| `artifacts/flint/SRC-FLINT-005.yaml` | `SRC-FLINT-005` | Source |
| `artifacts/flint/SRC-FLINT-006.yaml` | `SRC-FLINT-006` | Source |
| `artifacts/flint/SRC-FLINT-007.yaml` | `SRC-FLINT-007` | Source |
| `artifacts/ndaa/CLM-EROS-001.yaml` | `CLM-EROS-001` | Claim |
| `artifacts/ndaa/DEP-0001.yaml` | `DEP-0001` | Governance Dependency |
| `artifacts/ndaa/DEP-0002.yaml` | `DEP-0002` | Governance Dependency |
| `artifacts/ndaa/EVD-NDAA-001.yaml` | `EVD-NDAA-001` | Evidence |
| `artifacts/ndaa/EVT-EROS-001.yaml` | `EVT-EROS-001` | Event |
| `artifacts/ndaa/EVT-NDAA-002.yaml` | `EVT-NDAA-002` | Event |
| `artifacts/ndaa/MECH-1100.yaml` | `MECH-1100` | Policy Mechanism |
| `artifacts/ndaa/MECH-2190.yaml` | `MECH-2190` | Policy Mechanism |
| `artifacts/ndaa/MECH-PROC-001.yaml` | `MECH-PROC-001` | Policy Mechanism |
| `artifacts/ndaa/SRC-NDAA-001.yaml` | `SRC-NDAA-001` | Source |
| `artifacts/ndaa/TRANS-0001.yaml` | `TRANS-0001` | Policy Transition |

## Inspected identity anomalies

- `artifacts/ndaa/CLM-EROS-001.yaml` contains internal ID `CLM-NDAA-001`; the filename token is `CLM-EROS-001`.
- `artifacts/ndaa/EVT-EROS-001.yaml` contains internal event ID `EVT-NDAA-001`; the filename token is `EVT-EROS-001`.
- Five `LEV-EROS-00N` records carry `type: mechanism`, while the existing mechanism schema's ID pattern is MECH-based. This is a legacy identifier-family/schema alignment issue, not evidence that those records should be renamed.
- Two Actor records use the existing actor serialization (`type: human`) rather than the prospective RDM v1 discriminator (`type: actor`). The actor_kind mapping must be explicit.
- EVT records use `event_id`, not the common `id` property used by most other legacy records. The prospective v1 Event uses `id` and requires a migration mapping.

## Absence from the baseline artifact directory

No artifact file with an OBS, VER, REV, ART, or COR prefix was present in this 73-file inventory. The absence of a file in this directory does not prove the concept or action never existed; it means no first-class record was identified in this inventory. A MANIFEST record exists and remains distinct from ART.

## Limits

This index enumerates all 73 artifact YAML paths from the recursive Git tree at the branch snapshot. It does not parse and validate every YAML document, verify every internal ID, test all references, inspect capture bytes, or establish semantic completeness. Those tasks remain in the migration/conformance phase.

## Executed legacy-schema validation

The non-mutating audit in [RDM-LEGACY-AUDIT-001](RDM-LEGACY-AUDIT-001_LEGACY_SCHEMA_VALIDATION_REPORT.md) was run against all 73 YAML files. It classified 55 as valid under their candidate legacy schema, 17 as invalid, and one Manifest as unmapped. No duplicate internal IDs were found. All 73 records lack the six prospective RDM v1 common identity fields. These results do not imply RDM v1 conformance.
