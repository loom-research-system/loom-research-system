# Research Data Model — Repository Inventory and Gap Assessment

**Document ID:** RDM-INV-001  
**Status:** Draft — inventory baseline, not a normative schema specification  
**Work branch:** `work/research-data-model-v1-current`  
**Repository:** `loom-research-system/loom-research-system`  
**Inventory baseline:** `fix/research-intake-validation`  
**Baseline commit:** `9e48ff3214bfeba9ae287ff31f7c9f845cb087f2`  
**Inventory date:** 2026-12-22

## 1. Purpose and boundary

This document records the initial repository inventory for the Research Data Model workstream. It distinguishes implemented files from validated contracts and from proposed or missing objects. It does not adopt, freeze, or silently amend any governing specification.

The target lifecycle is:

`Request → Protocol → Source → Evidence → Observation → Claim → Verification / Review → Promotion → Artifact`

Diagnostic, Correction, Event, and Actor are cross-cutting research-governance objects. The lifecycle is not a claim that each object must be created in a rigid one-to-one sequence.

## 2. Repository baseline and branch reconciliation

The inventory uses the active research-intake branch, not the default branch, because the default branch is behind it in material schema/specification changes.

| Item | `main` at `505b9110e17e` | Active branch at `9e48ff3214bf` |
|---|---|---|
| YAML files in tree | 109 | 116 |
| Schema files | 14 | 15 |
| Artifact YAML records | 68 | 73 |
| PL-307 v1.0 file | 59-byte placeholder | Recovered 20,812-byte locked specification |
| Observation schema | 56-byte non-schema text | 736-byte JSON Schema |
| Verification schema | Absent | Present |
| Source schema | Earlier form | Expanded preservation/hash/capture fields |
| Evidence schema | Earlier form | Expanded extraction/provenance fields |

The active branch contains important work that must not be lost or misclassified as missing. This workstream is based on that branch's commit. It does not merge or alter PR #25.

At the active-branch baseline:

- 116 YAML files are present across the repository.
- 15 files are present under `schemas/`.
- 73 YAML records are present under `artifacts/`.
- 16 YAML files are present under `_hidden_tests/`.
- Artifact filename prefixes: ACT (2), CLM (9), DEP (3), DIAG (2), EVD (16), EVT (18), LEV (5), MANIFEST (1), MECH (4), SRC (11), TRANS (2).

Counts describe the baseline tree, not the number of semantically valid or complete research records. Prefix counts are not proof of schema conformance.

## 3. Existing schema inventory

| Existing file | Intended object | Preliminary disposition | Initial finding |
|---|---|---|---|
| `actor.schema.yaml` | Actor | Present; review required | Defines actor type, role, classification, independence and capacity fields. Required-field and authorization semantics need reconciliation with governance specifications and actual actor records. |
| `claim.schema.yaml` | Claim | Present; review required | Contains PL-307-related workflow, epistemic, verification and promotion dimensions, evidence references and contradiction fields. Must be checked against locked PL-307 v1.0. |
| `dependency.schema.yaml` | Governance Dependency | Present; adjacent model | Governance dependency object; retain as a separate domain object rather than fold into the core research-object set without an architecture decision. |
| `diagnostic.schema.yaml` | Diagnostic | Present; review required | References claims and ontology concepts; reference resolution and scope constraints need explicit tests. |
| `evidence.schema.yaml` | Evidence | Present; review required | Requires source ID, excerpt/location, retrieval timestamp, hash and extraction metadata. Existing evidence records and the expanded schema need a compatibility audit. |
| `evidence_gap.schema.yaml` | Evidence Gap | Present; adjacent model | Has search/absence semantics and claim/protocol/evidence references; map into the data model. |
| `inquiry.schema.yaml` | Inquiry / possible Request | Present; mapping unresolved | Current intake object is called `inquiry`, not `request`. Decide whether Request is a distinct object or Inquiry is the canonical request object with a documented alias. |
| `mechanism.schema.yaml` | Policy Mechanism | Present; adjacent model | Governance-analysis object; retain as a domain extension unless architecture requires a change. |
| `observation.schema.yaml` | Observation | Present; review required | A usable JSON Schema now exists on the active branch. It is not yet covered by the current schema-contract test's all-schema validity loop. |
| `provenance-event.schema.yaml` | Event | Present; review required | Defines provenance events, but needs complete temporal, actor, input/output, correction and event-integrity semantics. |
| `research-protocol.schema.yaml` | Protocol | Present; review required | Captures search scope and criteria; needs versioning and explicit linkage to request and execution. |
| `research_plan.schema.yaml` | Research Plan | Present; adjacent but distinct | Operational plan is distinct from a research protocol. Do not conflate method/criteria with task execution/status. |
| `source.schema.yaml` | Source | Present; review required | Active branch includes preservation policy, hash status, capture metadata and independence basis. Reconcile field semantics with the preservation specification and tests. |
| `transition.schema.yaml` | Policy Transition | Present; adjacent model | Governance-transition object, not a substitute for research-object state transitions. |
| `verification.schema.yaml` | Verification | Present; review required | Verification Event schema exists. Reconcile its identity and event fields with `provenance-event.schema.yaml`; avoid duplicate event models. |

## 4. Requested objects: coverage matrix

| Requested object | Current representation | Initial status |
|---|---|---|
| Request | `inquiry.schema.yaml`, intake issue template and request-processing workflow | Partial; canonical name and lifecycle boundary unresolved |
| Protocol | `research-protocol.schema.yaml` | Partial; versioning and execution linkage unresolved |
| Source | `source.schema.yaml` and SRC records | Partial; preservation, provenance and temporal semantics need refinement |
| Evidence | `evidence.schema.yaml` and EVD records | Partial; schema/artifact compatibility and extraction lineage need testing |
| Observation | `observation.schema.yaml` | Schema present; no OBS-prefixed artifact records identified in the baseline artifact directory |
| Claim | `claim.schema.yaml` and CLM records | Implemented in part; reconcile every state/transition rule with locked PL-307 v1.0 |
| Verification | `verification.schema.yaml`, verification fields and provenance events | Partial; separate event schema overlaps and requires one coherent model |
| Review | No dedicated review schema identified | Missing as a first-class object |
| Diagnostic | `diagnostic.schema.yaml` and DIAG records | Partial |
| Artifact | Publication scripts and Markdown artifacts exist; no dedicated artifact schema identified | Missing as a formal research object |
| Correction | Correction event type exists; no dedicated correction schema identified | Partial / missing as a first-class object |
| Event | `provenance-event.schema.yaml` and EVT records | Partial; event family and temporal semantics need consolidation |
| Actor | `actor.schema.yaml` and ACT records | Partial |

## 5. Existing implementation and test coverage

The active branch contains a cross-object validator at `loom_validator/validator.py`. Its methods include schema selection and repository loading, claim, diagnostic, observation, verification-event, evidence, source, evidence-gap, mechanism, dependency and transition validation, plus cascade-integrity checks.

The current `tests/test_schema_contracts.py` checks Draft-07 schema validity for six named schemas: source, evidence, claim, evidence gap, inquiry and research plan. It tests selected valid/invalid records for those objects. It does not yet establish that every schema file is valid or that all requested objects have valid and invalid examples.

The current stress tests cover selected cross-object rules, including source/evidence hash matching, missing source references, claim verification, contradiction evidence, evidence-gap references, observation constraints and verification-event targets. This is meaningful existing coverage, but it is not a complete referential-integrity contract for all requested object types.

## 6. Initial defects and design questions

1. **Request/Inquiry identity:** define whether Inquiry is the Request object or whether Request is a distinct upstream object. Preserve compatibility through explicit alias/migration rules if needed.
2. **Protocol versus Plan:** keep the research protocol (method, scope, criteria and version) distinct from the operational research plan (tasks, status and execution).
3. **Verification/Event overlap:** `verification.schema.yaml` and `provenance-event.schema.yaml` both represent event-like records. Decide whether Verification is a typed Event subtype, a separate assessment object, or a distinct object linked to an Event. Do not maintain two incompatible event identities.
4. **Review object absence:** define reviewer identity, independence/conflict disclosure, review scope, materials reviewed, findings, disposition, timestamp, and approval authority. A review must not itself silently promote a claim.
5. **Artifact object absence:** define immutable publication artifact identity, version, content hash, manifest/build provenance, included claim/evidence references, approval event, publication location and supersession.
6. **Correction object absence:** define correction/retraction/supersession records, target and replacement references, reason, authority, effective time, and event links. A correction must preserve the prior record and its history.
7. **Observation schema coverage:** validate the existing schema and define observation provenance, author, evidence links, interpretation boundaries and lifecycle.
8. **Source preservation and evidence compatibility:** reconcile source preservation levels, pending-hash rules, capture artifacts and hash semantics with evidence extraction and lineage.
9. **Temporal semantics:** distinguish event occurrence/effective time, record creation time, system-recorded time, retrieval time, and validity intervals. Specify UTC/date-only rules.
10. **Provenance semantics:** distinguish creator, collector, extractor, reviewer and approving actor; distinguish human, system and model actions.
11. **Integrity semantics:** define the exact byte sequence hashed, algorithm and encoding, capture/derivative relationships, and how unavailable or dynamic sources are represented.
12. **Reference validation:** JSON Schema patterns can check identifier shape but cannot establish that referenced records exist, have compatible types, or are in valid states. A repository-level graph validator is required.
13. **State transitions:** define allowed transitions and required event/review evidence; a schema enum alone cannot enforce a valid history.
14. **Legacy records:** identify schema/artifact mismatches and decide explicit migration or grandfathering rules. Do not rewrite historical records merely to make them pass a new schema.

## 7. Governing material requiring reconciliation

The next design pass must read and reconcile, at minimum:

- `specifications/EVIDENCE_PROVENANCE_MODEL.md` (v0.1 working specification; implementation validation required);
- `specifications/RESEARCH_PROTOCOL.md` (v0.1 draft);
- `specifications/PL-307_v1.0_Claims_Epistemic_Status_Verification_Promotion.md` (locked v1.0 on the active branch);
- current publication pipeline and manifest requirements;
- source preservation specification and its pending-hash rules;
- current intake, inquiry and research-plan workflows;
- existing schemas, artifacts, validator rules and tests.

No field or state rule should silently change a locked specification. Where a specification is incomplete, record a proposed amendment and its dependency rather than treating implementation as normative approval.

## 8. Work plan

1. Complete the schema/artifact inventory and classify every file as implemented, incomplete, invalid, duplicate/alias, legacy or proposed.
2. Establish a canonical object registry: object name, ID prefix, schema path, owner, normative authority, lifecycle role and reference rules.
3. Draft a versioned data-model specification defining required/optional fields, temporal semantics, provenance, integrity, correction/supersession and state transitions.
4. Draft or repair the requested object schemas, preserving distinct Request/Inquiry and Protocol/Plan semantics where appropriate.
5. Create valid and invalid fixtures for every requested schema.
6. Extend the validator for type-compatible references, dangling references, cycles where prohibited, temporal consistency, event/actor attribution and state-transition rules.
7. Validate representative complete case graphs, including Flint, without rewriting historical records merely to satisfy new conventions.
8. Run the full test suite and repository validator; record exact commit and workflow result.
9. Submit a separate adoption/reconciliation package for human approval. Do not label draft schemas locked or adopted.

## 9. Completion criteria

The workstream is complete only when a representative complete case can be represented with the defined objects and references; every requested object has a valid schema and valid/invalid examples; cross-object and state-transition validation is executable; provenance, temporal and file-integrity semantics are documented; existing records are either conformant or covered by explicit migration/legacy rules; and the complete lifecycle is documented without undocumented YAML conventions.

**This inventory is a draft baseline. It does not claim that the data model is complete, validated, adopted or frozen.**
