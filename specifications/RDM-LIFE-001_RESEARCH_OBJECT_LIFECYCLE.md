# RDM-LIFE-001 — Research Object Lifecycle and Temporal Semantics

**Status:** Draft implementation specification; subordinate to the approved RDM-ADR-001 design baseline and not normatively adopted.
**Schema set:** `schemas/rdm-v1/*.schema.json`
**Validator:** `loom_validator/rdm_v1.py`

## 1. Lifecycle

The research lifecycle is a directed evidence and decision process, not a rigid one-to-one chain:

`Request → Protocol → Source → Evidence → Observation → Claim → Verification → Review → Promotion → Artifact`

- A **Request** (serialized with `type: inquiry`) states the question and scope. It is not a plan or a conclusion.
- A **Protocol** defines the method, search scope, inclusion/exclusion criteria and stopping criteria. It is not the operational Research Plan.
- A **Source** identifies material and its retrieval/preservation state. A discovery lead is not a retrieved Source.
- **Evidence** is a bounded extraction from one primary Source version and one identified preservation artifact. It must preserve the source locator and extraction method.
- An **Observation** is a preliminary interpretation. It is not a Claim and carries no PL-307 status or promotion fields.
- A **Claim** is a bounded proposition governed by locked PL-307 v1.0. This data model does not redefine its workflow status, epistemic status, verification level or promotion stage.
- A **Verification** is a structured assessment of a Claim. It is not the action log and does not itself promote the Claim.
- A **Review** is an identifiable human review of exact materials or a package. Review disposition does not silently mutate Claim state.
- **Promotion** is a governed decision recorded as an Event, supported by applicable Verification and Review objects and the human authority required by PL-307 and publication rules.
- An **Artifact** is a versioned output. A publication Manifest remains a distinct G1 dependency declaration; an Artifact references its Manifest.
- **Diagnostic**, **Correction**, **Event**, and **Actor** are cross-cutting objects.

The model permits iterative and branching research: one Request may have multiple Protocol versions; one Source may yield multiple Evidence records; Evidence may inform multiple Observations and Claims; Claims may have multiple assessments and reviews.

## 2. Identity and versions

Every object has an immutable `id`, a `case_id`, a positive `record_version`, `schema_version`, `created_at`, `recorded_at`, and `created_by`. IDs identify conceptual records and are not reused. A change to a released or relied-upon record creates a new version/object and an explicit supersession or Correction relationship; it does not silently overwrite the historical object.

The new schema set is prospective. Legacy IDs and legacy schemas remain valid within their existing version boundary. No global renumbering is authorized. Case-token grammar and sequence allocation are open decisions and must be settled before production ID generation.

Actor IDs are global and exempt from same-case reference restrictions. New RDM v1 Actor records use case_id = GLOBAL; they are not assigned to a research case. Other object references must resolve to the expected object type and remain within the same case unless a future adopted rule explicitly permits cross-case references.

## 3. Time model

All timestamps are RFC 3339 date-time values with an explicit UTC offset. New system-generated instants should be normalized to UTC (`Z`). A date-only field is used only when the source or domain supplies a calendar date without a known time; do not manufacture midnight timestamps.

| Field | Meaning |
|---|---|
| `created_at` | When the object was first authored/created |
| `recorded_at` | When the repository/system recorded this version |
| `retrieved_at` | When the source material was obtained |
| `captured_at` | When a preservation artifact was captured |
| `extracted_at` | When Evidence was extracted |
| `occurred_at` | When the action represented by an Event occurred |
| `effective_at` / `effective_from` / `effective_to` | When a correction or state is legally/operationally effective |
| `assessed_at` | When a Verification assessment was made |
| `reviewed_at` | When a Review was completed |
| `published_at` | When an Artifact became publicly available |

Do not substitute Event occurrence time for record time. If an event is recorded later, retain both values. A valid-time interval must not end before it begins. Corrections can have an effective time earlier than their record time; preserve both.

## 4. Provenance and source integrity

The `created_by` reference identifies the actor who authored the record, not necessarily the person who retrieved, extracted, verified, reviewed or approved it. Those roles are separately identified on the relevant object or Event.

Source preservation is governed by LOOM-PRES-1.0. The original-source hash is distinct from each preservation artifact hash. Hashes are SHA-256 over the exact retained byte sequence, represented as `sha256:` plus 64 lowercase hexadecimal characters. A screenshot, PDF print, WARC export or other capture hash must not be substituted for the original-source hash. A pending original hash is not a verified hash. Metadata-only preservation is not evidence-eligible.

Evidence identifies the exact Source version and preservation artifact from which it was extracted. A missing original hash does not authorize inventing one. Extraction method and limitations must remain explicit. Human re-examination is evidenced by an Event; a human name in an Evidence record is not by itself proof that re-examination occurred.

## 5. Verification, review and promotion

Verification records the assessment result, method, rationale, evidence considered, assessor and time. Event records the action that created or changed that assessment. A VER object and its linked EVT are not interchangeable.

Review records the reviewer, independence/conflict disclosure, exact target materials or package, findings, disposition and time. A Review is not a Claim and is not a promotion event.

Claim promotion remains controlled by PL-307 v1.0 and applicable publication specifications. A schema-valid Claim, positive Verification, approved Review or successful CI run does not independently authorize promotion. A human decision and its Event must be present where required. AI/system actors may assist, but may not self-promote their outputs.

## 6. Correction and supersession

A Correction identifies the target, kind, reason, authority and effective time, and may identify a replacement and affected downstream objects. An Event records the act of issuing or applying the Correction. A Correction never erases the prior object or published Artifact. The correction chain must remain navigable.

Supersession means a newer record takes over a defined role; it does not mean the earlier record was never valid. Retraction, correction, clarification, withdrawal and supersession are distinct correction kinds.

## 7. Publication artifact and Manifest

An Artifact identifies the output bytes, media type, version, content hash, size, dependency object IDs, build metadata and publication state. The Manifest identifies the dependency set and validation inputs used by the G1/publication pipeline. They must not be renamed into one object or treated as substitutes. Artifact publication requires the approvals and release checks defined by the applicable publication pipeline; the draft schema alone does not implement those gates.

## 8. Validation layers

1. **Schema validation:** field shape, requiredness, types, enums, patterns and formats.
2. **Identity validation:** unique IDs and valid ID families.
3. **Reference validation:** references resolve to an existing object of the expected type.
4. **Case validation:** ordinary research references remain within the same case; global Actor references are exempt.
5. **Temporal validation:** timestamps are well-formed and applicable ordering/interval constraints hold.
6. **Integrity validation:** byte lengths and hashes are recomputed from actual files; the draft graph validator does not prove file bytes.
7. **Lifecycle validation:** transitions, approval authority, required Event/Review presence, immutability and supersession are valid.
8. **Publication closure:** Artifact dependencies match the Manifest and the release package; G1/S9 rules remain governing.

The current `rdm_v1.py` implements schema and typed-reference validation, case boundaries, Event target/sequence checks, source/evidence preservation-link checks, selected timestamp ordering, human reviewer and correction-authority checks, external-adversarial reviewer classification, approval binding for approved/published Artifacts, human actor requirements for authority-bearing Event action labels, and acyclic/increasing-version supersession. A separate validate_filesystem() function now recomputes declared SHA-256 hashes and byte lengths for Source preservation artifacts and Artifact output files when explicitly invoked. It is not yet wired into the repository-wide release validator. The system does not yet establish complete filesystem closure, enforce the full PL-307 transition and Actor authority/capacity rules, verify every temporal relationship, or verify Manifest/G1/S9 closure. Those remain explicit implementation work, not assumed behavior.

## 9. Fixture boundary

`tests/fixtures/rdm-v1/valid_minimal_graph.json` is a synthetic schema/graph fixture. Its excerpt, claims, review, source and artifact are deliberately labelled synthetic. It is not a Flint research record and must not be cited as evidence or used to claim that the Flint case is complete or validated.

## 10. Completion gate

RDM v1 is not complete until every requested object has a valid schema and positive/negative examples; cross-object validation covers all defined references and temporal constraints; file hashes are checked against actual bytes; lifecycle transitions and human authority are enforced; Manifest and Artifact closure is tested; all existing records have explicit conformant/legacy/migration dispositions; and at least one real case graph is validated without fabricated records or undocumented manual interpretation.


## 11. Additional lifecycle conformance rules — 2026-12-22

The prospective v1 schema/validator layer now enforces these additional rules:

- Every Review carries an explicit conflict disclosure and independence basis. The reviewer reference must resolve to a human Actor.
- An external-adversarial Review requires a SHA-256 hash of the exact reviewer package and the reviewer Actor must be classified as externally independent.
- An Artifact cannot be marked approved or published without a resolvable approving Review and an approval Event. The Review must identify that Artifact among its targets and have disposition approved or approved_with_conditions. The Event must target the Artifact and be performed by a human Actor.
- A published Artifact additionally requires published_at and public_url.
- A Correction's authorized_by must resolve to a human Actor. A supersession Correction must identify a resolvable replacement object of the same type as its target. Optional approval Review/Event links must bind to the Correction.
- A record's supersedes reference must resolve to the same object type and case, and its record_version must exceed the predecessor's. Supersession chains must be acyclic.
- Event actions whose labels contain promotion, demotion, approval, publication, correction, retraction or withdrawal require a human Actor.

These are structural and authority safeguards, not a complete implementation of PL-307, the Publication Pipeline, G1 or S9. The validator does not yet verify an Actor's authority scope, auditor agreement, capacity limit, or full independence-distance requirements.

## 12. Filesystem integrity helper

The validator now provides validate_filesystem(records, repo_root), which:
- rejects absolute and parent-traversal paths and paths resolving outside the supplied repository root;
- requires each declared Source preservation artifact to exist and verifies exact byte length and SHA-256;
- verifies an Artifact output file's exact byte length and content_sha256 when a path is supplied;
- requires an output path for approved/published Artifacts.

This helper is exercised by temporary-directory positive and negative tests. It is not yet automatically run by the legacy repository validator or release pipeline. The synthetic fixture does not contain the referenced real-world bytes, so it is not a filesystem-preservation proof.
