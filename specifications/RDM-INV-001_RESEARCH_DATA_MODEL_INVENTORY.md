# Research Data Model — Repository Inventory and Gap Assessment

**Document ID:** RDM-INV-001  
**Status:** Draft — inventory baseline, not a normative schema specification  
**Inventory branch:** `work/research-data-model-v1`  
**Repository:** `loom-research-system/loom-research-system`  
**Baseline ref:** `main`  
**Baseline commit:** `505b9110e17efae851a42082bedcff0eea91a2da`  
**Inventory date:** 2026-12-22

## 1. Purpose and boundary

This document records the initial repository inventory for the Research Data Model workstream. It distinguishes implemented files from validated contracts and from proposed or missing objects. It does not adopt, freeze, or silently amend any governing specification.

The target lifecycle is:

`Request → Protocol → Source → Evidence → Observation → Claim → Verification / Review → Promotion → Artifact`

Diagnostic, Correction, Event, and Actor are cross-cutting research-governance objects. The lifecycle is not a claim that each object must be created in a rigid one-to-one sequence.

## 2. Repository inventory snapshot

At baseline commit `505b9110e17efae851a42082bedcff0eea91a2da`:

- 109 YAML files are present across the repository.
- 14 files are present under `schemas/`.
- 68 YAML records are present under `artifacts/`.
- 16 YAML files are present under `_hidden_tests/`.
- The artifact directory contains records with these filename prefixes: ACT (2), CLM (9), DEP (3), DIAG (2), EVD (16), EVT (13), LEV (5), MANIFEST (1), MECH (4), SRC (11), and TRANS (2).

Counts describe the baseline tree, not the total number of semantically valid or complete research records. Prefix counts are not proof of schema conformance.

## 3. Existing schema inventory

| Existing file | Intended object | Preliminary disposition | Initial finding |
|---|---|---|---|
| `actor.schema.yaml` | Actor | Present; review required | Defines actor type, role, classification, independence and capacity fields. Required-field and authorization semantics need reconciliation with governance specifications and actual actor records. |
| `claim.schema.yaml` | Claim | Present; review required | Contains PL-307-related status dimensions, evidence references and contradiction fields. Must be reconciled against the locked PL-307 v1.0 text, not inferred from older repository copies. |
| `dependency.schema.yaml` | Dependency | Present; adjacent model | Governance dependency object; may remain a separate domain object rather than be folded into the requested core research-object set. |
| `diagnostic.schema.yaml` | Diagnostic | Present; review required | References claims and ontology concepts; reference resolution and scope constraints need explicit tests. |
| `evidence.schema.yaml` | Evidence | Present; review required | Requires source ID, excerpt/location, retrieval timestamp, hash and extraction metadata. Some existing evidence records omit the required `type` field. |
| `evidence_gap.schema.yaml` | Evidence gap | Present; adjacent model | Has search/absence semantics and claim/protocol/evidence references; should be retained and mapped into the model. |
| `inquiry.schema.yaml` | Inquiry / possible Request | Present; mapping unresolved | Current intake object is called `inquiry`, not `request`. Decide whether Request is a distinct object or whether Inquiry is the canonical request object with a documented alias. |
| `mechanism.schema.yaml` | Mechanism | Present; adjacent model | Governance-analysis object; retain as a domain extension unless architecture requires a change. |
| `observation.schema.yaml` | Observation | Defective / not implemented as a schema | File content is a short list of verification-level values, not a JSON Schema. It cannot validate observation records. |
| `provenance-event.schema.yaml` | Event | Present; naming/coverage review | Defines provenance events, but does not yet establish the full temporal, actor, input/output, correction and event-integrity contract required for the lifecycle. |
| `research-protocol.schema.yaml` | Protocol | Present; review required | Captures search scope and criteria; needs stable links to request, versions, execution and provenance. |
| `research_plan.schema.yaml` | Research plan | Present; mapping unresolved | Operational planning object distinct from a research protocol. Do not conflate the two. |
| `source.schema.yaml` | Source | Present; review required | Has retrieval, source-type, hash and assessment fields; temporal/version/capture details and integrity semantics need tightening. |
| `transition.schema.yaml` | Policy transition | Present; adjacent model | Governance-transition object, not a substitute for research-object state transitions. |

**Summary:** 13 schema files are structurally intended as schemas; `observation.schema.yaml` is not a usable schema. Presence is not equivalent to validation: the current schema contract test explicitly checks only a subset of the schema files.

## 4. Requested objects: coverage matrix

| Requested object | Current representation | Initial status |
|---|---|---|
| Request | `inquiry.schema.yaml`, intake issue template and request-processing workflow | Partial; canonical name and lifecycle boundary unresolved |
| Protocol | `research-protocol.schema.yaml` | Partial; versioning and execution linkage unresolved |
| Source | `source.schema.yaml` and SRC records | Partial; provenance and source-file integrity need refinement |
| Evidence | `evidence.schema.yaml` and EVD records | Partial; schema/record mismatch exists |
| Observation | `observation.schema.yaml` | Missing as a valid schema and no observation artifact records found in the baseline artifact directory |
| Claim | `claim.schema.yaml` and CLM records | Implemented in part; PL-307 reconciliation and cross-object validation required |
| Verification | Claim verification fields plus provenance-event records | Partial; verification as an auditable object/event contract is not yet explicit |
| Review | No dedicated review schema or review records identified in baseline artifact directory | Missing |
| Diagnostic | `diagnostic.schema.yaml` and DIAG records | Partial |
| Artifact | Publication scripts and Markdown artifacts exist; no dedicated artifact schema or typed artifact records identified | Missing as a formal research object |
| Correction | Correction event type exists; no dedicated correction schema or correction record identified | Partial / missing |
| Event | `provenance-event.schema.yaml` and EVT records | Partial |
| Actor | `actor.schema.yaml` and ACT records | Partial |

## 5. Existing implementation and test coverage

The repository contains a cross-object validator at `loom_validator/validator.py`. Its current validation methods cover claims, diagnostics, evidence, sources, evidence gaps, mechanisms, dependencies, transitions and cascade integrity. The inventory did not identify dedicated validators for Request, Protocol, Observation, Verification, Review, Artifact, Correction or the complete Event/Actor lifecycle.

The current `tests/test_schema_contracts.py` checks Draft-07 schema validity for six named schemas: source, evidence, claim, evidence gap, inquiry and research plan. It tests selected valid/invalid records for those objects. It does not establish that every schema is valid or that all requested objects have valid and invalid examples.

The current stress tests exercise selected cross-object rules, including source/evidence hash matching, missing source references, claim verification, contradiction evidence and evidence-gap references. This is useful existing coverage, but it is not a complete referential-integrity contract for all object types.

## 6. Initial defects and design questions

1. **Observation schema defect:** replace the current non-schema contents with a real schema only after the Observation object is normatively defined.
2. **Evidence record mismatch:** existing EVD records may omit `type`, although the current schema requires it. Determine whether records or schema are wrong; do not silently relax the requirement.
3. **Request/Inquiry identity:** define whether Inquiry is the Request object or whether Request is a distinct upstream object. Preserve compatibility through explicit migration/alias rules if needed.
4. **Protocol versus Plan:** keep the research protocol (method, scope, criteria and version) distinct from the operational research plan (tasks, status and execution).
5. **PL-307 authority reconciliation:** the repository contains a detailed older PL-307 document whose status text does not align with the remembered locked v1.0 governance state; the manifest points to a 59-byte v1.0 placeholder. Retrieve and reconcile the authoritative locked v1.0 text before changing claim fields or state rules.
6. **Verification and Review separation:** verification is an evidence assessment activity; review is a human governance/editorial action. They must not be collapsed into a single Boolean or conflated with promotion.
7. **Artifact and Correction absence:** define explicit schemas and references; publication scripts or correction event labels do not by themselves constitute complete object models.
8. **Temporal semantics:** distinguish occurrence time, record-creation time, system-observed/ingested time, retrieval time, and effective validity interval. Use consistent UTC timestamp semantics.
9. **Provenance semantics:** distinguish creator, collector, extractor, reviewer, and approving actor; distinguish human, system, and model action.
10. **Integrity semantics:** define exactly which byte sequence is hashed, algorithm and encoding, capture/derivative relationships, and how unavailable or dynamic sources are represented.
11. **Reference validation:** JSON Schema patterns can check identifier shape but cannot establish that referenced records exist, have compatible types, or are in valid states. A repository-level graph validator is required.
12. **State transitions:** define allowed transitions and required event/review evidence; a schema enum alone cannot enforce a valid history.

## 7. Governing material requiring reconciliation

The next design pass must read and reconcile, at minimum:

- `specifications/EVIDENCE_PROVENANCE_MODEL.md` (v0.1 working specification; implementation validation required);
- `specifications/RESEARCH_PROTOCOL.md`;
- the authoritative PL-307 v1.0 locked text and its actual hash/commit record;
- the current publication pipeline and manifest requirements;
- the current intake, inquiry and research-plan workflows;
- existing schemas, artifacts, validator rules and tests.

No field or state rule should be introduced if it silently changes a locked specification. Where a specification is incomplete, record a proposed amendment and its dependency rather than treating implementation as normative approval.

## 8. Work plan

1. Complete schema/artifact inventory and classify every file as implemented, incomplete, invalid, duplicate/alias, legacy, or proposed.
2. Establish a canonical object registry: object name, ID prefix, schema path, owner, normative authority, lifecycle role and reference rules.
3. Draft a versioned data-model specification defining required/optional fields, temporal semantics, provenance, integrity, correction/supersession and state transitions.
4. Draft or repair all 13 requested object schemas, preserving distinct Request/Inquiry and Protocol/Plan semantics where appropriate.
5. Create valid and invalid fixtures for every schema.
6. Extend the validator for type-compatible references, dangling references, cycles where prohibited, temporal consistency, event/actor attribution, and state-transition rules.
7. Validate representative complete case graphs, including Flint, without rewriting historical records merely to satisfy new conventions.
8. Run the full test suite and repository validator; record exact commit and workflow result.
9. Submit a separate adoption/reconciliation package for human approval. Do not label draft schemas locked or adopted.

## 9. Completion criteria

The workstream is complete only when a representative complete case can be represented with the defined objects and references; every requested object has a valid schema and valid/invalid examples; cross-object and state-transition validation is executable; provenance, temporal and file-integrity semantics are documented; existing records are either conformant or covered by explicit migration/legacy rules; and the complete lifecycle is documented without undocumented YAML conventions.

**This inventory is a draft baseline. It does not claim that the data model is complete, validated, adopted, or frozen.**
