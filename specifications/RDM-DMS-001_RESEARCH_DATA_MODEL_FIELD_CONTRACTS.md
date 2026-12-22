# Research Data Model — Field-Level Object Contracts

**Document ID:** RDM-DMS-001  
**Version:** 0.1  
**Status:** Draft implementation contract; v1 prospective schemas have been added under `schemas/rdm-v1/`. Not normatively adopted or frozen.
**Parent:** RDM-ARCH-001 v0.1  
**Work branch:** `work/research-data-model-v1-current`  
**Normative boundary:** Subordinate to PL-307 v1.0 and applicable project/preservation/publication governance.

## 1. Purpose

This document translates the canonical object architecture into a first-pass field contract. It identifies the minimum fields, optional fields, identifiers, and references needed to represent the research lifecycle. It is a design draft for review and schema implementation; it is not yet a JSON Schema or an adoption decision.

Terms:
- **Required:** must be present for a record at the stated lifecycle stage.
- **Conditionally required:** required when the stated condition applies.
- **Optional:** may be omitted without making the record structurally incomplete.
- **Derived:** calculated by the validator; do not hand-author unless a signed/recorded value is required by a governing interface.

Every record must satisfy its object's required fields. A draft-stage object may omit fields that only become available later; completion/release gates enforce stage-specific requiredness. The schema must not force fabricated values merely to satisfy a required field.

## 2. Common field contract

| Field | Requiredness | Meaning |
|---|---|---|
| `id` | Required | Immutable globally unique identifier; prefix/type compatibility enforced. |
| `type` | Required | Canonical type discriminator. |
| `schema_version` | Required for newly authored v1 records; optional only for legacy migration | Version of this object's serialization contract, not the research specification version. |
| `created_at` | Required | RFC 3339 UTC instant when the object was created in Loom. |
| `created_by` | Required | Actor ID; actor must resolve. |
| `recorded_at` | Required for Event; optional elsewhere when distinct from created_at | When Loom persisted the event/record. |
| `updated_at` | Optional for mutable draft objects; prohibited as an in-place revision mechanism for immutable events/released artifacts | Last material edit time. |
| `revision` | Optional pending versioning decision | Human-readable revision label; never substitutes for immutable ID/hash. |
| `supersedes_id` | Optional | Prior object replaced by this object; target type must match. |
| `correction_ids` | Optional | Corrections affecting this object. |
| `status` | Object-specific only | Operational lifecycle status. Do not reuse PL-307 claim dimensions on non-Claim records. |

Common validation:
1. IDs are unique across the repository's global object registry, unless an explicit namespace policy is adopted.
2. `type` agrees with the ID prefix and selected schema.
3. All Actor references resolve.
4. All timestamps are valid RFC 3339 UTC instants; date-only values are used only where the underlying source supplies a date without a known time.
5. Unknown values are represented as null or an explicit controlled unknown state where permitted, never guessed.
6. Unknown properties are rejected for closed contracts after migration; legacy records may be processed under an explicit legacy schema version.
7. A new revision does not overwrite a previously released/event record. It creates a new object or correction lineage as specified.

## 3. Object contracts

### 3.1 Request (serialized as Inquiry for compatibility)

**ID:** `INQ-{CASE}-{NNNN}`; retain existing INQ IDs.

**Required fields**
- `id`, `type: inquiry`, `schema_version`
- `question`: exact submitted question/request text.
- `question_type`: controlled intake category.
- `scope`: structured scope including geography, subject/population, timeframe, exclusions and known boundaries; unknown components explicit.
- `requested_depth`: existing controlled depth values.
- `status`: existing intake lifecycle values, retained as Request operational status.
- `created_at`, `created_by`, `updated_at`.

**Conditionally required**
- `requester_actor_id`: required when requester is a registered Actor; anonymous/public requests may use an explicit requester classification and preserve privacy.
- `source_request`: required when the request originated from an issue tracker or external intake system; include platform, external ID, title and canonical URL.
- `routing_rationale`: required when intake is routed, rejected, blocked or escalated.
- `protocol_ids`: required once research begins under one or more protocols.

**Optional**
- `requested_at` (when supplied by external system), `due_at`, `priority`, `related_request_ids`, `related_source_ids`, `related_evidence_ids`, `related_claim_ids`, `related_diagnostic_ids`, `notes`, `privacy_classification`.

**References**
- `protocol_ids[]` → Protocol.
- `plan_ids[]` → Research Plan.
- Related IDs must resolve and be type-compatible.

### 3.2 Protocol

**ID:** `PROT-{CASE}-{NNNN}`; accept legacy `PROT-NNNN` during migration.

**Required fields**
- `id`, `type: research_protocol`, `schema_version`
- `title`, `version`, `scope`
- `research_question_id` (Request ID)
- `search_strategy`: databases/repositories, query strings, date range, inclusion and exclusion criteria.
- `stopping_conditions`
- `created_at`, `created_by`.

**Conditionally required**
- `approved_by` / `approval_event_id` when protocol approval is required by the case/release class.
- `effective_from` and `supersedes_protocol_id` when a revised protocol replaces an earlier version.
- `deviation_records[]` when execution departs from protocol; each deviation identifies reason, actor, time and affected steps.

**Optional**
- `limitations`, `known_biases`, `planned_source_types`, `planned_methods`, `review_ids[]`, `notes`.

**References**
- `research_question_id` → Request.
- `supersedes_protocol_id` → Protocol.
- `approval_event_id` → Event.
- Protocol version changes are new protocol records, not silent edits to a protocol already used.

### 3.3 Source

**ID:** `SRC-{CASE}-{NNN}`; retain existing SRC IDs.

**Required fields**
- `id`, `type: source`, `schema_version`
- `title`, `publisher`; `author` when known.
- `primary_secondary`, `independence`, `independence_basis`.
- `retrieved`, `retrieval_method`, `source_format`, `copyright_status`.
- `source_assessment`: quality rating, factors and rationale.
- `created_at`, `created_by`.

**Conditionally required**
- `date` or explicit unknown status when publication date is not ascertainable.
- `url` or repository/source location when one exists.
- `retrieved_at` when retrieved is true.
- `document_hash` when original source bytes were acquired and can be hashed.
- `preservation` for all newly authored/materially revised sources under LOOM-PRES-1.0. Legacy omission is migration-only.
- `version` / `report_number` where source versioning is relevant.

**Optional**
- `archive_url`, `language`, `jurisdiction`, `publisher_identifier`, `source_notes`, `supersedes_id`, `related_source_ids[]`.

**Preservation subobject**
- `policy_version`, `level`, `original_hash_status`, `inspected_at`, `inspection_method`, `evidence_eligible`, `artifacts[]`, `limitations`.
- Each artifact: stable artifact ID, repository-relative `path`, `sha256`, `byte_length`, `captured_at`, `capture_method`, `capture_format`, completeness and limitations.
- Preserve the G1 distinction between original source bytes and local capture bytes. A pending original hash is valid only under the G1 conditions.

**References**
- `protocol_ids[]` → Protocol; `retrieval_event_ids[]` → Event; `correction_ids[]` → Correction.

### 3.4 Evidence

**ID:** `EVD-{CASE}-{NNN}`; retain existing EVD IDs.

**Required fields**
- `id`, `type: evidence`, `schema_version`
- `source_id` → exactly one primary Source in v1.
- `preservation_artifact_id` where evidence is derived from a saved capture/artifact.
- `extracted_content` or typed `value` for structured/dataset evidence.
- `location`: exact page/section/paragraph/table/row/column/timecode/region locator.
- `extracted_by` Actor ID; `extraction_method`.
- `extracted_at`, `created_at`, `created_by`.
- `source_content_hash` or reference to the source's exact document hash and artifact hash used.

**Conditionally required**
- `tool_or_model` and `tool_version` when automated or AI-assisted extraction was used.
- `human_reexamination_event_id` when a human confirmation is claimed.
- `transcription_confidence` / `ocr_confidence` when applicable.
- `transformation_description` when normalized, translated, OCR'd, cleaned or transformed.
- `limitations` when capture/extraction is partial or context is missing.

**Optional**
- `verbatim`, `language`, `extraction_note`, `related_evidence_ids[]`, `duplicate_of_id`.

**References**
- `source_id` → Source; preservation artifact ID → Source.preservation.artifacts[]; extraction event → Event; human re-examination event → Event.
- A metadata-only Source cannot yield evidence-eligible Evidence.

### 3.5 Observation

**ID:** `OBS-{CASE}-{NNN}`.

**Required fields**
- `id`, `type: observation`, `schema_version`
- `statement`: descriptive or interpretive text, explicitly not asserted as an established fact solely by this record.
- `related_evidence_ids[]`: one or more Evidence IDs.
- `created_at`, `created_by`.

**Conditionally required**
- `observed_at` when the observation refers to a time distinct from record creation.
- `interpretation` and `uncertainty` when the statement goes beyond direct transcription/measurement.
- `protocol_id` when produced under a research protocol.
- `method` when derived through a defined analytical method.

**Optional**
- `related_source_ids[]` (context only; Evidence remains the evidentiary link), `limitations`, `notes`, `supersedes_id`.

**Prohibited**
- PL-307 claim dimensions: `epistemic_status`, `verification_level`, `promotion_stage`.
- Claim-like promotion or canonical status.

### 3.6 Claim

**ID:** `CLM-{CASE}-{NNN}`; retain existing CLM IDs.

**Required fields**
- Existing PL-307 v1.0 required fields and exact controlled values.
- `id`, `type: claim`, `schema_version`, `claim_type`, `statement`.
- `status`, `epistemic_status`, `verification_level`, `promotion_stage`.
- Scope fields sufficient to enforce atomicity and applicability.
- `related_evidence`, contradiction fields, `current_as_of`, `created`, `updated` as specified by PL-307.
- `created_by` Actor ID in the new serialization contract.

**Conditionally required**
- `search_protocol_id` where PL-307 or the claim's epistemic state requires protocol-backed research.
- `review_ids[]`, `verification_ids[]`, `promotion_event_id`, `correction_ids[]` as lifecycle actions occur.
- Dispositive-document justification/scope check when `claim_type` requires it.
- Contradiction resolution fields when contradiction status is resolved.

**Optional**
- `related_observation_ids[]` for context; `diagnostic_ids[]); `limitations`; `supersedes_id`.

**Constraint**
- PL-307 v1.0 governs. This data model adds linkage/provenance fields only; it does not redefine claim states, promotion thresholds, contradiction rules, or evidence sufficiency.

### 3.7 Verification

**ID:** `VER-{CASE}-{NNN}`; separate from Event ID.

**Required fields**
- `id`, `type: verification`, `schema_version`
- `target_object_id`, `target_object_type`
- `verification_question` or `criteria`
- `method`, `inputs[]` (typed references)
- `result` (controlled outcome plus explanation)
- `limitations`
- `verified_at`, `verified_by` Actor ID
- `created_at`, `created_by`.

**Conditionally required**
- `claim_id` when the target is a Claim.
- `verification_level_effect` only as a recorded assessment of the PL-307 level supported; it must not directly mutate the Claim.
- `independence_assessment` when source independence is part of the verification.
- `human_reexamination_event_id` when human original-source re-examination is required/claimed.

**Optional**
- `supersedes_verification_id`, `review_id`, `confidence_or_uncertainty`, `notes`.

**References**
- Target resolves to declared target type; every input resolves; verifier resolves to Actor; corresponding Event records the action.
- Existing VER-/EVT- event-shaped records require an explicit migration map before schema replacement.

### 3.8 Review

**ID:** `REV-{CASE}-{NNN}`.

**Required fields**
- `id`, `type: review`, `schema_version`
- `review_type` (editorial, methodological, internal_adversarial, external_adversarial, correction_approval or other controlled type).
- `target_object_ids[]` or exact package/manifest ID and hash.
- `reviewer_actor_id`, `reviewed_at`.
- `scope`, `materials_reviewed[]` including version/hash.
- `findings[]`, `disposition`, `rationale`.
- `created_at`, `created_by`.

**Conditionally required**
- `conflict_disclosure` and independence statement for audit/adversarial review.
- `response_or_disposition_id` when the author responds to findings.
- `approval_event_id` and approved hash when review grants editorial/approval decision.
- `checkpoint_id` / reviewer-package hash when required by M7/G1.

**Optional**
- `limitations`, `recommendations`, `follow_up_required`, `supersedes_review_id`.

**Constraint**
- A Review records findings/disposition. It does not itself change Claim state unless a separately authorized PL-307 action is recorded.

### 3.9 Diagnostic

**ID:** `DIAG-{CASE}-{NNN}`; retain existing DIAG IDs.

**Required fields**
- Existing diagnostic schema fields and PL-307 diagnostic constraints.
- `id`, `type: diagnostic`, `schema_version`, `ontology_concept_id`, `thesis`, `supporting_claims[]`, `epistemic_status`, `status`, `created_at`, `created_by`.

**Conditionally required**
- `contradictory_claims[]`, `limitations`, `review_ids[]`, `supersedes_id` where applicable.

**Constraint**
- Diagnostic epistemic status and scope cannot exceed the supporting claim set under PL-307. Ontology classification is not evidence.

### 3.10 Artifact

**ID:** `ART-{CASE}-{NNN}` (proposed; pending manifest decision).

**Required fields**
- `id`, `type: artifact`, `schema_version`
- `artifact_type` (case_report, research_memo, dataset, rendered_publication, audit_bundle, other controlled value).
- `title`, `version`, `content_location` or repository-relative path.
- `content_hash` (SHA-256 over exact artifact bytes), `byte_length`, `media_type`.
- `created_at`, `created_by`.
- `dependency_ids[]` with typed IDs and exact versions/hashes used.

**Conditionally required**
- `manifest_id` and `manifest_hash` when assembled for governed publication.
- `build_commit`, `build_id`, `pipeline_version` when generated by automated build.
- `review_ids[]`, `editorial_approval_event_id`, `published_at`, `publication_location` for released artifacts.
- `supersedes_artifact_id` for a new edition replacing an earlier artifact.

**Optional**
- `limitations`, `audience`, `language`, `access_classification`, `correction_ids[]`.

**Constraint**
- Manifest-vs-Artifact modeling remains open. Do not assign ART IDs to current MANIFEST records until that decision is approved.

### 3.11 Correction

**ID:** `COR-{CASE}-{NNN}`.

**Required fields**
- `id`, `type: correction`, `schema_version`
- `target_object_id`, `target_object_type`
- `correction_kind` (clarification, correction, amendment, retraction, supersession).
- `reason`, `description_of_change`.
- `authorized_by` Actor ID and `created_by`.
- `created_at`, `effective_at`.
- `status` (proposed, approved, applied, rejected) as correction workflow, not claim workflow.

**Conditionally required**
- `replacement_object_id` when a replacement exists.
- `review_id` / `approval_event_id` when required by governance.
- `public_notice_location` when a published artifact is materially corrected/retracted.
- `supersedes_correction_id` when a later correction replaces an earlier correction.

**Optional**
- `affected_artifact_ids[]`, `affected_claim_ids[]`, `limitations`, `notes`.

**Constraint**
- Target and replacement must have compatible types. The target remains preserved. Correction event history is recorded separately as Event records.

### 3.12 Event

**ID:** `EVT-{CASE}-{NNN}`; retain existing EVT IDs.

**Required fields**
- `event_id` (legacy key retained) or canonical `id` after migration; do not require both indefinitely.
- `type`, `schema_version`, `sequence`, `action`.
- `actor_id` (Actor reference).
- `occurred_at` and `recorded_at` (UTC RFC 3339).
- `target_object_id`, `target_object_type`.
- `inputs[]`, `result`, `method`, `rationale`.
- `created_by` if distinct from actor.

**Conditionally required**
- `previous_event_hash`, `event_hash` for event streams governed by G1.
- `model_identifier`, `tool_version` for model/system events.
- `previous_stage`, `new_stage` for a state transition.
- `disclosure_text` for relevant publication/AI disclosure events.
- `supersedes_event_id` for explicit correction of event record metadata; events themselves remain immutable.

**Optional**
- `outputs[]`, `related_event_ids[]`, `publication_location`, `notes`.

**Constraint**
- Event stream ordering and JCS/SHA-256 chaining follow the G1 interface where applicable. A hash chain is not a digital signature.

### 3.13 Actor

**ID:** retain existing `ACT-` family; exact subtype namespace pending decision.

**Required fields**
- `id`, `type: actor`, `schema_version`
- `actor_kind` (human, organization, system, model).
- `display_name` or non-identifying system/model label.
- `roles[]` and `active`.
- `created_at`, `created_by` or a bootstrap/system actor reference.

**Conditionally required**
- Human: affiliation and conflict disclosure when acting as reviewer/auditor/approver.
- Organization: legal/display name and organizational role.
- System: service identifier and version.
- Model: provider/model identifier and version when known.
- Approval roles: explicit authority source and scope.

**Optional**
- `capacity_limit`, `current_assignments`, `independence_distance`, `auditor_agreement_signed`, `contact_reference` (avoid storing unnecessary personal data), `deactivated_at`.

**Constraint**
- Actor role labels do not by themselves confer authority. The validator checks the applicable governance authorization evidence.

## 4. Cross-object reference contract

The initial validator must enforce these typed reference families:

| Reference field | Target type |
|---|---|
| Request.protocol_ids | Protocol |
| Request.plan_ids | Research Plan |
| Plan.inquiry_id | Request/Inquiry |
| Plan.protocol_id | Protocol |
| Protocol.research_question_id | Request/Inquiry |
| Source.protocol_ids | Protocol |
| Evidence.source_id | Source |
| Evidence.preservation_artifact_id | artifact nested in Source preservation |
| Observation.related_evidence_ids | Evidence |
| Claim.related_evidence | Evidence |
| Claim.related_observation_ids | Observation |
| Verification.target_object_id + target_object_type | declared target type |
| Review.target_object_ids | declared target types |
| Diagnostic.supporting_claims | Claim |
| Artifact.dependency_ids | typed research objects |
| Correction.target_object_id | declared target type |
| Correction.replacement_object_id | same target type unless explicitly authorized |
| Event.actor_id | Actor |
| Event.target_object_id + target_object_type | declared target type |
| Event.inputs/outputs | typed references |
| Any `*_event_id` | Event |
| Any `*_review_id` | Review |
| Any `*_verification_id` | Verification |
| Any `*_correction_id` | Correction |

References must resolve exactly once. A prefix-valid string with no target record is dangling. A target that exists but has the wrong object type is invalid. A target that exists but is ineligible for the relationship is also invalid.

## 5. Migration and compatibility

1. Keep all existing IDs.
2. Do not rename `INQ-`, `PROT-`, `SRC-`, `EVD-`, `CLM-`, `DIAG-`, `EVT-` or `ACT-` identifiers.
3. Add `schema_version` through a staged migration; legacy records may be validated against their current schema version.
4. Do not mass-edit historical records to add guessed actors, times, source hashes or locators.
5. Where required data is unavailable, use an explicit unknown/unavailable state and classify the record as legacy/incomplete; do not invent values.
6. Create migration reports before enforcing new required fields repository-wide.
7. Maintain a compatibility map for current `verification.schema.yaml` event-shaped records. No record may be split into VER and EVT records without a traceable mapping.
8. Treat publication manifests under the existing MANIFEST ID family as unchanged until the Manifest/Artifact decision is approved.

## 6. Acceptance checks for this field contract

This draft is ready to move to schema authoring only after:
- each of the 13 object boundaries is approved or explicitly marked as a proposed decision;
- the manifest/artifact and verification/event overlaps are resolved;
- all ID patterns and legacy exceptions are specified;
- each field's requiredness is tied to lifecycle stage;
- PL-307 and G1 preservation/event constraints are reconciled;
- the migration approach preserves historical records.

**Status:** Draft field contract. It does not replace current schemas, validate current artifacts, or authorize publication/release.


## 12. Implementation addendum — 2026-12-22

Prospective Draft-07 JSON Schema files now exist under `schemas/rdm-v1/` for all 13 canonical objects. They are a draft implementation layer and do not replace legacy schemas or grandfathered records. Each prospective v1 record currently requires `id`, `type`, `schema_version`, `case_id`, `record_version`, `created_at`, `recorded_at`, and `created_by`; the per-object required fields are defined in the corresponding schema. This is stricter than the initial common-field table above and must be treated as the current prospective serialization rule, not applied retroactively to legacy records. See RDM-LIFE-001 for temporal semantics, RDM-MAP-001 for migration boundaries, and the schema README for implemented validator scope.


## 13. Implementation addendum — lifecycle constraints

The prospective v1 schemas and graph validator now add the following constraints to the field contracts above:

- Review requires conflict_disclosure and independence_basis; reviewer_id resolves to a human Actor.
- Review type external_adversarial requires package_sha256 and an Actor whose independence_classification is external.
- Artifact statuses approved and published require approval_review_id and approval_event_id. The Review must target the Artifact and have an approving disposition; the Event must target the Artifact and be performed by a human Actor. Published additionally requires published_at and public_url.
- Correction authorized_by resolves to a human Actor. correction_kind supersession requires replacement_object_id, which must resolve to the same object type as target_object_id. Optional approval links must bind to the Correction.
- Supersession references must be same-type, same-case, version-increasing and acyclic.
- Event actions labelled with promotion, demotion, approval, publication, correction, retraction or withdrawal require a human Actor.

These checks are implemented as draft validation rules; they do not amend PL-307 v1.0 or replace the publication pipeline's approval gates.

## 14. Global Actor scope

The canonical Actor registry is global. A new RDM v1 Actor record must use the literal case_id value GLOBAL; it must not be assigned to a case merely because it is referenced by that case. All other research-object records remain case-scoped. The graph validator exempts Actor references from ordinary same-case matching while still requiring the referenced Actor to exist and have type actor.
