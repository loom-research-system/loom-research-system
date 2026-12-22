# RDM-MAP-001 — Legacy Record and Schema Migration Map

**Status:** Draft implementation companion; exhaustive file-path inventory and executable legacy-schema audit added; no legacy records migrated by this document.
**Baseline:** `9e48ff3214bfeba9ae287ff31f7c9f845cb087f2` (active intake branch snapshot)
**Design baseline:** RDM-ADR-001 v0.1, approved for implementation drafting on 2026-12-22.

## 1. Migration rule

The v1 schemas are prospective contracts for new canonical records. Existing YAML is not automatically rewritten, re-identified, or declared conformant. Existing records remain under their current schema and validator until an explicit migration is reviewed. A mapping is not a migration, and a structurally valid record is not proof of evidentiary truth.

## 2. Existing schema mapping

| Existing schema | Canonical v1 object | Treatment |
|---|---|---|
| inquiry.schema.yaml | Request (serialized as `inquiry`) | Preserve `INQ-` IDs and `type: inquiry`; map semantic name Request without duplicate record |
| research-protocol.schema.yaml | Protocol | Preserve `PROT-` IDs; add versioned protocol identity only in v1 records |
| research_plan.schema.yaml | Operational Research Plan | Remains separate execution-plan object; not one of the 13 core objects |
| source.schema.yaml | Source | Preserve original source fields; v1 distinguishes original-source hash from capture-artifact hashes |
| evidence.schema.yaml | Evidence | Preserve one primary source relationship; extraction points to exact source/capture version |
| observation.schema.yaml | Observation | New v1 provenance/author fields; no Claim state dimensions |
| claim.schema.yaml | Claim | PL-307 v1.0 remains governing; no alteration to its four dimensions |
| verification.schema.yaml | Verification | Legacy event-shaped records are not retyped automatically; map each to VER assessment plus EVT action only after semantic review |
| provenance-event.schema.yaml | Event | Preserve EVT identity; events record actions and do not replace assessment objects |
| actor.schema.yaml | Actor | Preserve ACT IDs and existing actor type vocabulary through explicit actor_kind mapping |
| diagnostic.schema.yaml | Diagnostic | Preserve diagnostic semantics and PL-307 epistemic constraint |
| no existing schema | Review | New first-class object; no historical reviews inferred from actor names or event text |
| no existing schema | Artifact | New first-class output object; MANIFEST remains distinct G1 dependency declaration |
| no dedicated schema | Correction | New first-class correction object; legacy correction events remain events |

Adjacent domain schemas retained separately: dependency, evidence_gap, mechanism, transition. They are not subsumed by the 13-object core.

## 3. Known legacy compatibility issues

1. **Identifier shapes:** existing IDs mix scoped forms (e.g. `CLM-FLINT-001`) and unscoped forms (e.g. `ACT-0001`, `PROT-0001`). New IDs use the approved case-scoped patterns where defined. Existing IDs are preserved; no bulk renumbering.
2. **Verification identity collision:** legacy `verification.schema.yaml` accepts both `VER-` and `EVT-` prefixes and stores action/event fields. This is ambiguous. Each record needs a reviewed disposition: assessment, event, or a linked pair. Never duplicate an EVT as a VER without evidence that an assessment object exists.
3. **Event target coverage:** legacy event schema target types omit some objects and event fields vary by event type. New Event schema uses typed target references and action-specific payloads.
4. **Actor vocabulary:** legacy `type` values include `human`, `system`, `agent`, `model`; v1 uses `actor_kind` values `human`, `organization`, `system`, `model`. Mapping `agent` is unresolved and requires explicit classification; do not silently map to system or model.
5. **Source hash semantics:** legacy `document_hash` is defined as original source bytes, while capture fields and preservation artifacts also exist. v1 stores original hash and each preservation artifact hash separately. No capture hash may be copied into original_hash.
6. **Evidence hash semantics:** legacy evidence `document_hash` must match source original hash when present. v1 binds evidence to source_version and preservation_artifact_id, and records extracted-text hash separately where available.
7. **Observation coverage:** schema exists but no OBS-prefixed artifact records were found in the baseline artifact directory. This is absence in the inventory, not evidence that observations never existed.
8. **Request versus plan:** Inquiry and Research Plan are separate objects. A Research Plan is not a second Request and does not replace Protocol.
9. **Review provenance:** existing verification or assessment events do not establish that a dedicated Review object existed. No historical Review objects will be synthesized.
10. **Publication artifacts:** Markdown case-study files and MANIFEST records are not automatically interchangeable. ART represents the output; MANIFEST records the dependency set and release validation inputs.

## 4. Required migration workflow

For each legacy record considered for migration:

1. retain original path, bytes, Git blob SHA, and current ID;
2. record source schema version and validation result;
3. map every legacy field to a v1 field, explicitly mark unmapped fields;
4. record any semantic interpretation required (especially actor, verification, event, source hash);
5. create a new v1 object only after human review and authorization;
6. link the new object to the legacy record using `derived_from_legacy_id` and exact source blob hash;
7. append a migration Event; do not overwrite or delete the legacy record;
8. validate the complete reference graph and preserve failures as migration blockers.


## 5. Exhaustive artifact audit findings

The artifact directory contains 73 YAML files at the current work-branch snapshot. The family counts are:

| Filename family | Count | Legacy schema mapping |
|---|---:|---|
| ACT | 2 | actor |
| CLM | 9 | claim |
| DEP | 3 | dependency |
| DIAG | 2 | diagnostic |
| EVD | 16 | evidence |
| EVT | 18 | provenance-event |
| LEV | 5 | mechanism schema candidate; ID-family mismatch |
| MANIFEST | 1 | no dedicated legacy schema |
| MECH | 4 | mechanism |
| SRC | 11 | source |
| TRANS | 2 | transition |

The executable audit is scripts/audit_legacy_artifact_records.py; regression assertions are in tests/test_rdm_legacy_audit.py. CI now runs the audit and uploads its machine-readable report as rdm-legacy-artifact-audit. The script is intentionally non-mutating. Its per-record report includes path, internal ID, type, candidate legacy schema, schema-validation outcome, provisional directory-based case inference, filename/internal-ID mismatch, missing RDM v1 common fields and errors.

The first executed report is recorded in RDM-LEGACY-AUDIT-001_LEGACY_SCHEMA_VALIDATION_REPORT.md. The full 73-record path/ID/family/disposition register is recorded in RDM-MIG-REG-001_LEGACY_RECORD_DISPOSITION_REGISTER.md. The latest successful validation execution is recorded in RDM-TEST-001_RDM_V1_VALIDATION_EXECUTION_REPORT.md. Its result was 55 legacy-schema-valid records, 17 legacy-schema-invalid records, and one unmapped Manifest. The 17 failures are not limited to LEV records: they also include dependency nullability and scoped-ID mismatches, missing diagnostic ontology identity, mechanism enum/nullability mismatches, a Source copyright enum mismatch, two Flint Events with an additional claim_id field, and one transition ID-pattern mismatch. See the report for each exact path and error.

Confirmed structural findings from inspection of all 73 record files:

1. **No legacy record has the complete RDM v1 common identity envelope.** The schema_version, case_id, record_version, created_at, recorded_at and created_by fields are absent. Existing created, updated, retrieved_at, timestamp and actor fields are not interchangeable with these fields.
2. **Case identity is not serialized consistently.** Directory names suggest eros-ndaa219, flint and ndaa; Actor records live in a global actor directory. Directory-derived case labels are provisional migration metadata, not original record fields.
3. **Two filename/internal-ID mismatches are confirmed:** artifacts/ndaa/CLM-EROS-001.yaml contains CLM-NDAA-001, and artifacts/ndaa/EVT-EROS-001.yaml contains EVT-NDAA-001. Keep both path and internal ID in the migration register.
4. **Five LEV-EROS-* mechanism records conflict with the existing mechanism schema's ^MECH- ID pattern.** Preserve their IDs and record a legacy schema exception/disposition; do not rename them to MECH.
5. **The MANIFEST record has no dedicated schema among the 15 legacy schemas.** Keep it distinct from the proposed RDM Artifact object and validate it under the applicable publication-pipeline contract.
6. **Legacy Events use event_id, actor, and timestamp; prospective v1 Events use id, actor_id, occurred_at and recorded_at.** Preserve legacy serialization and map fields only in a reviewed migration object. EVT types include assessment, verification, promotion, demotion, provenance and correction events; do not infer a separate VER or REV record merely from the event type.
7. **Dependency and Transition records lack a type discriminator** in the inspected files. They are adjacent domain objects, not members of the 13-object core registry.
8. **Legacy Actor records use type: human and role/classification fields.** The prospective Actor schema uses type: actor and actor_kind; migration needs an explicit mapping, not a global string replacement.
9. **Legacy Source and Evidence records use older provenance shapes.** Source has retrieved, document_hash, optional legacy capture fields and source assessment. Evidence has source_id, document_hash, extraction locator/content and extracted_by. New v1 source-version, preservation-artifact and eligibility links cannot be backfilled without checking the actual preserved bytes and extraction history.

The audit report distinguishes legacy-schema validation from RDM v1 conformance. A record can pass its existing schema and still lack every RDM v1 common field. Conversely, an existing schema defect does not authorize silently changing a historical record.

## 6. Known open migration decisions
## 7. File-level inventory follow-up

The complete 73-path artifact YAML file index is recorded in [RDM-INV-002](RDM-INV-002_ARTIFACT_YAML_FILE_LEVEL_INVENTORY.md). It records family counts and known filename/internal-ID mismatches. It is a path inventory, not a per-record semantic or schema-conformance result.

## 8. Non-claims

This map does not certify all 73 baseline artifact YAML records, does not establish that every source file is present, does not prove all references resolve, and does not declare Flint or any other case a complete v1 graph. Those require executable migration inventory and graph validation.
