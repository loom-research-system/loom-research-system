# FLINT-RDM-MIG-001 — migration register

**Snapshot:** incomplete RDM-1.0-draft working snapshot  
**Source branch:** `work/research-data-model-v1-current`  
**Source commit:** `9d947137fc002edbee5bbb25e64687861c956097`  
**Package:** `FLINT-RDM-MIG-001.zip` supplied with this handoff.

## Migrated record families

| Legacy family | Count | RDM draft treatment |
|---|---:|---|
| ACT | 2 | Two global Actor aliases. Real identities and authority remain unresolved; independence is not independently certified. |
| SRC | 7 | All seven mapped. Four have actual retained bytes/captures with recomputed hashes; three are metadata-only and ineligible. |
| EVD | 7 | All seven mapped. Three remain limited by missing source bytes. |
| CLM | 3 | All three mapped; legacy four PL-307 dimensions retained. |
| DIAG | 1 | Mapped; ontology identifier PL-104 remains to be checked against the ontology registry. |
| EVT | 9 | Preserved at original legacy paths only; none converted to canonical RDM Event. |

## Preservation result

| Source | Disposition |
|---|---|
| SRC-FLINT-001 | P1 original bytes; SHA-256 and byte length recomputed. |
| SRC-FLINT-002 | P1 original bytes; SHA-256 and byte length recomputed. |
| SRC-FLINT-003 | P0 metadata-only; original FOIA PDF not recovered. |
| SRC-FLINT-004 | P0 metadata-only; revised FOIA PDF not recovered. |
| SRC-FLINT-005 | P1 original bytes; SHA-256 and byte length recomputed. |
| SRC-FLINT-006 | P3 rendered PDF capture; capture hash recomputed; not publisher-original bytes. |
| SRC-FLINT-007 | P0 metadata-only; no official HTML bytes captured. |

## Legacy provenance

The downloadable package contains `provenance/LEGACY_PROVENANCE.json`, which pins all 27 legacy YAML records by original path and Git blob SHA, and `provenance/LEGACY_SOURCE_HASHES.json`, which retains the historical Source digests separately from RDM preservation hashes.

## Non-conversion decisions

- Legacy EVT-FLINT-001..009 remain in original YAML form. Their schema does not provide the canonical Event sequence, predecessor hash, event hash, and typed reference envelope. No Event chain is asserted.
- No Review or Verification objects are inferred from assessment/verification event names.
- No Request, Protocol, Observation, Artifact, or Correction is fabricated.
- `case_id: FLINT` is provisional because it is inferred from the directory rather than serialized in the legacy records.
- `created_by: ACT-0001` on migrated records is migration attribution, not a claim about original authorship.

## Validation boundary

Local package checks passed for:
- JSON parsing of all migrated records.
- Evidence-to-Source and Claim-to-Evidence identifier resolution.
- Byte-length and SHA-256 recomputation for all four included preservation files.
- ZIP archive integrity.

This is **not** a successful RDM schema/graph validation. The three P0 Sources and missing object families are known blockers. The package is not a release candidate, not normative, and not approved for adoption.
