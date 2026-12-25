# Research Data Model — Canonical Object Architecture

**Document ID:** RDM-ARCH-001  
**Version:** 0.1  
**Status:** Approved architecture baseline for implementation drafting — 2026-12-22. Not normatively adopted or frozen.
**Work branch:** `work/research-data-model-v1-current`  
**Baseline:** `fix/research-intake-validation` at `9e48ff3214bfeba9ae287ff31f7c9f845cb087f2`  
**Authority:** Subordinate to PL-307 v1.0 (LOCKED), PL-001 v1.1, and the applicable preservation/G1 contracts.

## 1. Purpose

This document defines the proposed conceptual boundaries, stable identities, reference graph, and lifecycle responsibilities for Loom's research data objects. It is the architecture layer that must be agreed before rewriting individual YAML schemas.

It does not itself adopt new epistemic rules, alter PL-307, or claim that every proposed object is implemented. Schemas and validators must implement this architecture; they do not independently create its normative authority.

## 2. Governing constraints

1. PL-307 v1.0 remains authoritative for claim workflow status, epistemic status, verification level, promotion stage, evidence sufficiency, contradictions, claim scope, provenance, verification, correction, retraction and lifecycle.
2. The four PL-307 claim dimensions remain distinct. In particular, `supported` is an epistemic status and `accepted` is a promotion stage.
3. A source is not automatically evidence for a claim. Evidence is a bounded, locatable extraction or data item derived from a source/preserved source artifact. An observation is a preliminary interpretation of evidence, not an established fact or a promoted claim.
4. Structural validity, hash validity and automated conformance do not establish authenticity, truth, source independence or substantive support.
5. Human review and approval are explicit records/events. A validator cannot create an approval or promotion decision.
6. Existing identifiers are stable. New architecture must not require renaming historical records merely to fit a cleaner taxonomy.
7. The model is append-preserving: corrections and supersessions add records and relationships; they do not silently overwrite the historical object.
8. The G1 interface contract's source preservation, manifest dependency closure, event sequence/hash chain and trusted-checkpoint requirements remain distinct controls. This architecture must support them, not claim they are implemented.

## 3. Canonical object registry

The following registry is the proposed canonical model. Existing prefixes are retained where they already exist. New prefixes are proposals and require approval before schema enforcement.

| Object | Meaning / responsibility | Proposed stable ID | Existing representation |
|---|---|---|---|
| Request | A submitted research question or task, its requester, scope, requested depth, intake time and routing. It records what is being asked, not the method or answer. | `INQ-{CASE}-{NNNN}` (retain existing `INQ-` identity) | `inquiry.schema.yaml`, INQ records |
| Protocol | A versioned methodological commitment: scope, search strategy, sources/databases, queries, inclusion/exclusion rules, date window, stopping criteria and deviations. | `PROT-{CASE}-{NNNN}` (legacy `PROT-NNNN` remains valid during migration) | `research-protocol.schema.yaml` |
| Source | A uniquely identified originating information resource or dataset, with publisher/authorship, version, location, retrieval and preservation/capture metadata. | `SRC-{CASE}-{NNN}` | `source.schema.yaml`, SRC records |
| Evidence | A bounded, locatable extracted item or data segment from a Source/preservation artifact, with extraction method, actor/tool, locator and exact lineage. | `EVD-{CASE}-{NNN}` | `evidence.schema.yaml`, EVD records |
| Observation | A preliminary, explicitly attributed interpretation or recorded finding derived from one or more Evidence objects. It is not a claim and has no PL-307 promotion dimensions. | `OBS-{CASE}-{NNN}` | `observation.schema.yaml`; artifact examples absent |
| Claim | An atomic, scoped proposition whose epistemic and promotion state is governed by PL-307. | `CLM-{CASE}-{NNN}` | `claim.schema.yaml`, CLM records |
| Verification | A structured assessment of a defined target against stated criteria/method, with result, scope, evidence inputs, verifier and limitations. It records the assessment output, not the append-only event that records its creation. | `VER-{CASE}-{NNN}` | Current `verification.schema.yaml` is event-shaped and requires redesign or explicit mapping |
| Review | A human governance/editorial review of identified materials, version/hash, scope, findings, conflicts, disposition and authority. Review is not synonymous with verification and does not automatically promote a claim. | `REV-{CASE}-{NNN}` | No dedicated schema identified |
| Diagnostic | A bounded synthesis or analytical diagnosis grounded in identified claims and ontology concepts, subject to PL-307 diagnostic constraints. | `DIAG-{CASE}-{NNN}` | `diagnostic.schema.yaml`, DIAG records |
| Artifact | A versioned research or publication output, with exact content identity, build/release provenance, included-object dependency closure, approval and publication location. | `ART-{CASE}-{NNN}` | Publication bundles/scripts exist; no dedicated object schema |
| Correction | An explicit record correcting, retracting, superseding or qualifying a prior record/artifact, with target, reason, authority, replacement/related record and effective time. | `COR-{CASE}-{NNN}` | Correction event type exists; no dedicated correction schema |
| Event | An immutable, sequenced record that an action occurred: actor, action, timestamp, target, inputs, outputs/result, rationale and relevant state transition. | `EVT-{CASE}-{NNN}` | `provenance-event.schema.yaml`, EVT records |
| Actor | A registered human, organization, system or model identity that performed, requested, reviewed or authorized an action. | Existing `ACT-` family; case scope optional | `actor.schema.yaml`, ACT records |

**Case token rule:** for new case-scoped IDs, `CASE` is uppercase ASCII alphanumeric, with hyphens permitted only if explicitly included in the adopted identifier grammar. Sequence width is a minimum, not a maximum. IDs are immutable and never recycled. Existing unscoped IDs remain valid during a declared compatibility period. The exact grammar, collision scope and registry allocation mechanism are to be finalized in the schema specification.

**No ID reuse:** a deleted, rejected, superseded or retracted object retains its ID. A replacement receives a new ID and links to the prior object.

## 4. Important boundary decisions

### 4.1 Request is the conceptual object; Inquiry is the compatibility representation

The lifecycle concept is **Request** because it represents the research question entering the system. The repository's current `inquiry` record is the closest existing implementation and its `INQ-` IDs are already referenced by research plans and intake workflows.

Proposed decision: retain `type: inquiry`, the `INQ-` identifier family and the current schema path for compatibility; document Inquiry as the repository serialization name for the Request concept. Do not create a second Request record for the same intake. A future schema version may add an explicit `request` alias only through a migration decision.

### 4.2 Protocol and Research Plan are different objects

A Protocol is the methodological contract and should be versioned. A Research Plan is the operational execution plan: tasks, sequencing, assigned work, status, blockers and progress. A Request may have one or more protocol versions and one or more execution plans. A plan references the exact protocol version it executes. Changing the method requires a protocol revision or a documented deviation, not merely editing the plan.

### 4.3 Source, Evidence and Observation are not interchangeable

- **Source:** where information originated; includes the original resource identity and preserved/captured bytes or an explicitly metadata-only record.
- **Evidence:** a specific extract, data point, table, passage, image region, recording interval or other locatable item derived from a source or preservation artifact. It must carry its locator and extraction provenance.
- **Observation:** a researcher's preliminary description or interpretation of one or more evidence items. It must identify who made it, when, the evidence considered and relevant uncertainty. It is not automatically a fact, finding or claim.

A single Source may yield many Evidence records; an Evidence record may support multiple Observations; a Claim may cite multiple Evidence records and may cite Observations as analytical context, but an Observation cannot substitute for direct evidence required by PL-307.

### 4.4 Verification is an assessment; Event is the immutable action record

The existing `verification.schema.yaml` currently resembles an event record, while `provenance-event.schema.yaml` also models events. This creates two competing event identities.

Proposed separation:
- A **Verification** record stores the assessment: target, question/criteria, method, inputs, outcome, limitations, verifier, assessment time and applicable PL-307 verification implications.
- An **Event** records that verification was performed, by whom, when, against which exact target/version, and the resulting Verification ID.
- Event history is append-preserving and, where G1 applies, follows the event-log sequence/hash/checkpoint contract.

Verification results do not independently set claim status. Any claim-state change must satisfy PL-307 and be represented with the required human authority and event evidence.

### 4.5 Review is not Verification

A Review records a human judgment about a specified package or object set: editorial completeness, methodological adequacy, adversarial findings, conflicts, response/disposition and approval decision. A Review may consider Verification records but is not itself a verification method. An approval must bind to exact artifact/manifest hashes and the reviewer-package checkpoint where required by the publication pipeline/G1 contract.

### 4.6 Artifact is not the same thing as a source or manifest

An Artifact is an output created by Loom: case report, research memo, dataset, rendered publication, or other governed deliverable. It has its own immutable content hash and version lineage.

A publication-candidate Manifest is a typed dependency declaration/build input governed by the G1 interface contract. It may be represented as a specialized Artifact subtype or a separate manifest object. **This architecture does not decide that question yet.** Before schemas are written, reconcile manifest identity `MANIFEST-{CASE}-{NNN}`, manifest hash and dependency closure with Artifact IDs. Do not replace or rename manifest IDs without approval.

### 4.7 Correction is a first-class object; correction event is its history entry

A Correction captures the semantic relationship and rationale: what target is corrected, whether the correction is a clarification, amendment, retraction or supersession, what replaces it (if anything), who authorized it and when it takes effect. An Event records the creation/approval/application of the correction. A correction never overwrites the target record or erases its prior state.

### 4.8 Actor is a registry identity, not a free-text attribution

New records should reference an Actor ID. Actor records distinguish human, organization, system and model actors and record relevant role, authority, affiliation/conflict disclosure and active status. Actor classification must not be inferred from a display name. Human approval authority is separately validated against the applicable governance policy.

## 5. Relationship graph and cardinality

The following are minimum semantic relationships. The final schemas may permit optional references where a workflow stage has not yet occurred, but must not allow a completed/released object to omit required dependencies.

| From | Relationship | To | Cardinality / rule |
|---|---|---|---|
| Request (INQ) | defines / initiates | Protocol (PROT) | 0..many protocol versions; at least one before evidence collection under a governed protocol |
| Request (INQ) | executed by | Research Plan (PLAN) | 0..many plans; each plan belongs to one Request |
| Plan (PLAN) | executes | Protocol (PROT) | 1 exact protocol version when protocol-driven research is required |
| Protocol (PROT) | guides retrieval of | Source (SRC) | 0..many; source discovery may precede final protocol only if the deviation is recorded |
| Source (SRC) | yields | Evidence (EVD) | 0..many; every EVD must resolve to exactly one primary Source in the initial model |
| Evidence (EVD) | derived from | Source preservation artifact | 1 exact artifact/locator for evidence-eligible extraction; metadata-only sources are ineligible |
| Observation (OBS) | interprets | Evidence (EVD) | 1..many evidence references; every reference resolves |
| Claim (CLM) | supported/contradicted by | Evidence (EVD) | PL-307-required references; evidence must be usable and resolvable |
| Claim (CLM) | optionally contextualized by | Observation (OBS) | 0..many; never substitutes for evidence |
| Claim / Evidence / Source / Diagnostic | assessed by | Verification (VER) | 0..many; target type must match target ID |
| Any reviewable object/package | reviewed by | Review (REV) | 0..many; Review binds exact object versions or hashes |
| Review / Verification / Correction / Promotion / Retrieval / Extraction | recorded as | Event (EVT) | 1..many event entries as applicable; actor and target resolve |
| Diagnostic (DIAG) | grounded in | Claim (CLM) | 1..many supporting claims; references resolve and satisfy PL-307 |
| Artifact (ART) | contains/depends on | research objects | 0..many; release requires dependency closure |
| Correction (COR) | corrects/supersedes | prior object | exactly one target in initial model; replacement is 0..1 or explicit multi-target relation in a later extension |
| Correction (COR) | may be replaced by | later Correction | 0..many, append-only correction history |
| Actor (ACT) | performs / requests / reviews / authorizes | Event / Request / Review | all actor references resolve to registered Actor records |
| Manifest | declares | included object IDs | exact IDs; no duplicates; every declared and transitive required dependency resolves or is explicitly unavailable per G1 contract |

No relationship is satisfied by matching an identifier string alone. The validator must resolve the target record, verify its declared object type, and apply the relevant state/eligibility constraints.

## 6. Cross-cutting fields: conceptual contract

The final per-object schemas must implement these common semantics. Exact property names and requiredness will be fixed in the schema specification.

### 6.1 Identity and schema version

- `id`: immutable stable identifier.
- `type`: canonical object type discriminator.
- `schema_version`: version of the object's serialization contract.
- `created_at`: when the record was first created in Loom.
- `created_by`: Actor ID responsible for creating the record.
- `updated_at`: last material record revision time, where mutable draft records are allowed.
- `recorded_at`: when Loom persisted/recorded the event or record, distinct from when the underlying event occurred.
- Immutable released/event records are not edited in place; corrections create linked new records.

### 6.2 Temporal semantics

Do not overload one generic `timestamp` field. Distinguish as applicable:

- `occurred_at`: when the real-world event described by the research occurred.
- `effective_from` / `effective_to`: period during which a fact, rule, status or version is asserted to apply.
- `retrieved_at`: when a source was accessed/acquired.
- `captured_at`: when a preservation artifact was saved.
- `created_at`: when the object was created in Loom.
- `recorded_at`: when the system recorded an event or observation.
- `observed_at`: when a researcher/system first observed the information.
- `reviewed_at` / `verified_at`: when the corresponding assessment occurred.
- `published_at`: when an artifact became publicly available.

Use RFC 3339 UTC timestamps for instants. Date-only values are reserved for source publication dates or real-world dates whose time is unknown. Do not fabricate a time-of-day or treat a date-only value as UTC midnight.

### 6.3 Provenance

Every material research assertion or transformation must be traceable to:
- the input object IDs and exact versions/hashes;
- the actor (human, system or model) responsible;
- the method/tool/model and version, when applicable;
- the action/operation performed;
- the action time and record time;
- the output object ID and hash where a new artifact is produced;
- limitations, uncertainty and any human re-examination/review.

A model-generated extraction remains model-assisted even if a human later reads it. Human confirmation requires direct examination of the specified original bytes or preserved capture and an event that records the exact artifact and locator examined, consistent with the G1 interface contract.

### 6.4 Source-file integrity

Keep separate identities for:
- original publisher/source bytes (`document_hash`);
- each locally preserved capture/derivative artifact (`sha256` for that artifact);
- extracted evidence content or normalized derivatives (their own content hash only if required by the extraction contract).

Never copy a capture hash into `document_hash` unless the captured file is itself the original source file. Use SHA-256 literal form `sha256:` plus 64 lowercase hex characters. Record repository-relative artifact path, byte length, capture timestamp, capture method/format and limitations. A pending original hash is permitted only under the explicit G1 preservation rule with a locally saved and hashed capture; it is not a substitute for hashing bytes that are available.

### 6.5 Corrections and supersession

Every correction/supersession must identify:
- target object ID and type;
- correction kind and reason;
- replacement object ID, if one exists;
- authorizing Actor and relevant Review/approval;
- occurred/effective/recorded timestamps;
- event(s) recording creation, approval and application.

Do not delete or silently mutate the superseded object. Public artifacts must expose material corrections/retractions as required by PL-307 and the publication contract.

## 7. State and lifecycle model

Object workflow state is not a substitute for epistemic state. Only Claim uses the four PL-307 claim dimensions as defined by PL-307. Other object types may have their own operational lifecycle states, but those must be separately named and must not reuse claim-state terms in a misleading way.

Proposed high-level lifecycle:

1. **Intake:** Request is received, identified and scoped.
2. **Method:** Protocol is created/versioned; Plan schedules execution.
3. **Acquisition:** Sources are discovered, retrieved and preserved; source integrity status is recorded.
4. **Extraction:** Evidence is extracted with exact locator and provenance.
5. **Interpretation:** Observations are recorded as preliminary interpretations, retaining uncertainty.
6. **Claim formulation:** Atomic Claims are drafted and linked to evidence and scope.
7. **Assessment:** Verification records capture assessment methods/results; Events record assessment actions.
8. **Human review:** Reviews record editorial, methodological or adversarial assessment and explicit disposition.
9. **Promotion:** Claim promotion occurs only under PL-307 and applicable approval authority; validator does not promote.
10. **Artifact assembly:** Artifact/Manifest declares exact dependency closure, limitations and hashes.
11. **Publication:** Human editorial approval and release controls bind to exact versions/hashes.
12. **Correction and maintenance:** New Corrections, Events and Artifact versions preserve history and supersession.

Not every case will need every object. A case may legitimately stop at any stage, but it must not represent a later stage as complete when required upstream objects or approvals are missing.

## 8. Proposed validator responsibilities

The validator should have distinct layers:

1. **Schema validation:** object shape, types, required fields, enums, ID syntax, timestamp format, closed-field rules where required.
2. **Identity registry:** unique IDs, type/prefix compatibility, no duplicate IDs, no ID reuse.
3. **Reference resolution:** every declared reference resolves to exactly one object of the required type.
4. **Graph integrity:** dependency closure, prohibited cycles, correction/supersession lineage, source-evidence-observation-claim paths.
5. **Temporal integrity:** valid timestamp ordering and intervals; no fabricated timestamps; explicit unknowns where source dates are uncertain.
6. **Provenance integrity:** actor existence, extraction lineage, method/tool disclosure, input/output links, human re-examination requirements.
7. **Source integrity:** preservation level, artifact existence, byte length and recomputed hash, pending-hash conditions, evidence eligibility.
8. **State-transition integrity:** allowed transitions and required events/reviews; PL-307 rules remain authoritative for claims.
9. **Publication closure:** manifest IDs, exact object versions/hashes, all transitive dependencies, unresolved/contested/contradictory items and limitations retained.
10. **Human authority gates:** require the correct human approval evidence; never infer approval from schema validity or a passing test.

A schema can enforce local field structure. Cross-record existence, target-type matching, graph closure and historical transition validity require repository-level validation.

## 9. Decisions deliberately left open

These decisions must be resolved before schema implementation is finalized:

1. **Manifest vs Artifact:** whether publication Manifest is a specialized Artifact subtype or a distinct typed object linked to an Artifact.
2. **Verification shape:** confirm the proposed assessment object + Event separation and map legacy VER/EVT records without losing identity.
3. **Request naming:** confirm Inquiry as canonical serialization for the Request concept, retaining INQ IDs.
4. **Identifier grammar:** exact case token grammar, unscoped legacy compatibility, sequence allocation and collision scope.
5. **Object versioning:** whether each record uses explicit `version`/revision IDs or immutable IDs plus content hashes and supersession links.
6. **Multi-source Evidence:** whether one Evidence object may cite more than one Source. Initial recommendation is one primary Source per Evidence; comparative synthesis belongs in Observation or Claim.
7. **Actor identity model:** whether organizational actors and automated agents share ACT namespace or use typed sub-prefixes.
8. **Review categories and authority:** editorial, methodological, internal audit, external adversarial review, correction approval; exact permissions remain governed by higher-level policy.
9. **Lifecycle requiredness:** which stages are mandatory for each publication class and case type.
10. **Legacy migration:** classification and treatment of existing records that do not satisfy new schema fields.

## 10. Next implementation sequence

1. Obtain human decisions on the open architecture choices in §9.
2. Map every existing schema and artifact field to the canonical registry.
3. Produce a field-level Data Model Specification with required/optional fields and migration rules.
4. Draft versioned schemas and fixtures.
5. Implement graph/reference/state validators.
6. Validate a representative complete case graph, preserving historical records and documenting exceptions.
7. Submit normative amendments/adoption requests where required.

**Status statement:** RDM-ARCH-001 v0.1 is a proposed architecture. It is not an adopted schema contract, does not amend locked specifications, and does not certify current repository records.
