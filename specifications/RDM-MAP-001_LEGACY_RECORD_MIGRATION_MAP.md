# RDM-MAP-001 — Legacy Record and Schema Migration Map

**Status:** Draft implementation companion; no legacy records migrated by this document.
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

## 5. Known open migration decisions

- exact canonical case-token grammar and sequence allocator;
- whether legacy `agent` actor records can be classified without further evidence;
- per-record mapping of verification-schema entries into VER, EVT, or linked pairs;
- whether old source capture fields can be deterministically reconstructed into preservation artifact records;
- exact historical review evidence, if any, and whether it is sufficient to instantiate REV records;
- complete enumeration of all legacy YAML records and their schema validation status. Inventory counts alone are not a per-record conformance report.

## 6. File-level inventory follow-up

The complete 73-path artifact YAML file index is recorded in [RDM-INV-002](RDM-INV-002_ARTIFACT_YAML_FILE_LEVEL_INVENTORY.md). It records family counts and known filename/internal-ID mismatches. It is a path inventory, not a per-record semantic or schema-conformance result.

## 7. Non-claims

This map does not certify all 73 baseline artifact YAML records, does not establish that every source file is present, does not prove all references resolve, and does not declare Flint or any other case a complete v1 graph. Those require executable migration inventory and graph validation.
