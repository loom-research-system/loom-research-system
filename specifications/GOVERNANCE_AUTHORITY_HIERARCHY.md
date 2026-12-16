# Loom Research System — Governance Authority Hierarchy

**Status:** Working governance document for PR #25  
**Applies to:** Research claims, data structures, validation, publication, and downstream applications  
**Baseline:** PL-307 v1.0 (LOCKED; effective 2026-09-10)

## 1. Governing principle

A lower-level implementation, case artifact, publication, or downstream application cannot silently amend or override a higher-level governing specification. Conflicts must be resolved by revising the lower-level artifact or by an explicit, versioned amendment to the governing specification.

## 2. Authority order

### Level 1 — Normative research and claim governance

**PL-307 v1.0** governs:
- claim-state dimensions and permitted values;
- epistemic status and verification levels;
- evidence sufficiency and source independence;
- contradiction handling;
- claim atomicity and scope integrity;
- provenance and verification events;
- promotion, demotion, correction, retraction, and lifecycle requirements;
- validator requirements and release constraints.

The four claim dimensions remain distinct:
1. workflow `status`;
2. `epistemic_status`;
3. `verification_level`;
4. `promotion_stage`.

In particular, `supported` is an epistemic status. `accepted` is a promotion stage. Neither is a synonym for the other.

### Level 2 — Project governance and implementation direction

**PL-001 v1.1** governs the project roadmap, implementation phases, and operational governance controls, subject to PL-307 on epistemic and claim-state matters.

### Level 3 — Conceptual vocabulary

**Ontology v1.0** defines Loom's concepts and analytical vocabulary. It guides case analysis but does not prove that a concept applies in a particular case and does not override PL-307's evidence requirements.

### Level 4 — Research protocols and evidence/provenance procedures

Research protocols and the Evidence and Provenance Model define case-specific or operational procedures for acquiring, inspecting, extracting, comparing, and documenting sources. They must conform to PL-307 and cannot lower its verification or provenance requirements.

A case-specific protocol may add stricter requirements for a case. It may not weaken system-wide requirements.

### Level 5 — Schemas and data contracts

Files under `schemas/` define machine-readable structural constraints for research objects. They implement the data model but are not independent normative authorities. A schema that conflicts with PL-307 is defective and must be corrected; it does not amend PL-307.

### Level 6 — Validators, tests, and automation

The validator, CI workflows, tests, and ingestion scripts enforce or test requirements expressed by higher-level specifications and schemas.

They may:
- detect invalid states and missing records;
- reject malformed or unsupported transitions;
- report whether mechanical conditions are satisfied.

They may not:
- establish the truth of a claim merely by passing it;
- substitute for source inspection or human review;
- create a promotion decision;
- reinterpret PL-307 without an approved specification change.

A green validator is evidence of mechanical conformance to the checks actually run, not proof of research credibility. A vacuous run that validates zero relevant records is not a successful validation of those records.

### Level 7 — Case records, analyses, and publication artifacts

Case claims, evidence, source records, event records, analysis memos, audit bundles, and public case pages are governed research outputs. Their authority depends on traceable sources, valid provenance, applicable review, and conformance to the levels above.

Publication bundles and historical audit reports do not supersede current machine-readable records or current validation results. Superseded outputs must be visibly marked and must not be represented as current validation.

### Level 8 — Downstream applications

EROS and other downstream applications consume governed research objects and may operationalize them for a specific purpose. They do not define the epistemic rules of the research system and cannot promote, rewrite, or silently reinterpret source claims.

EROS remains downstream of the research system; it is not a top-level authority over PL-307, the ontology, or source records.

## 3. Version precedence and conflict resolution

1. PL-307 v1.0 is the governing claim-state specification until superseded by an explicitly approved, versioned successor.
2. PL-307 v0.1 is historical and superseded.
3. PL-307 v0.5 is recorded as the stable pre-implementation baseline; the current specifications directory does not contain a standalone canonical v0.5 file. Its status must not be conflated with v1.0.
4. A document's filename, publication date, or presence on `main` does not by itself make it authoritative.
5. If an implementation disagrees with PL-307, the implementation must be corrected or the specification must be changed through a documented versioned governance process. The validator must not silently redefine the specification.
6. Any conflict or supersession must be recorded in `specifications/PL-307_VERSION_RECONCILIATION.md` and reflected in `specifications/MANIFEST.yaml`.

## 4. Canonical baseline location

The version registry is `specifications/MANIFEST.yaml`. It records the governing versions, implementation paths, status, and known limitations.

Until PR #25 is merged, the complete PL-307 v1.0 file and this hierarchy document exist on `fix/research-intake-validation`, not on `main`. The placeholder on `main` is not a valid canonical copy.

## 5. Change control

Changes to normative definitions, claim states, verification floors, source-independence rules, promotion eligibility, contradiction handling, provenance, or diagnostic constraints require a versioned PL-307 change. Implementation-only changes must preserve the governing semantics and be tested against adversarial cases.

No document in this hierarchy may be silently treated as superseding PL-307 v1.0.
