# Research Data Model — Architecture Decision Record

**Document ID:** RDM-ADR-001  
**Version:** 0.1  
**Status:** Approved v1 design baseline for implementation drafting — 2026-12-22. Not a normative adoption or schema freeze.

**Approval record:** The user approved all ten recommendations in this ADR on 2026-12-22. Approval authorizes drafting and implementation against these decisions on the work branch. It does not authorize merging to main, merging PR #25, changing locked PL-307 v1.0, or declaring the completed data model normatively adopted.
**Parent:** RDM-ARCH-001 v0.1; RDM-DMS-001 v0.1  
**Work branch:** `work/research-data-model-v1-current`

This record proposes concrete resolutions for the open architecture choices so schema work can proceed without silently making decisions inside code. None of these proposals is adopted until explicitly approved.

## Decision 1 — Request and Inquiry

**Recommendation: Accept.**

- Request is the conceptual lifecycle object.
- Existing `inquiry` serialization, `type: inquiry`, `INQ-` identifiers and `inquiry.schema.yaml` remain the canonical compatibility representation.
- Do not create a parallel Request record for the same intake.
- Research Plan remains a separate operational object.

**Reason:** preserves intake workflow and existing references while clarifying the conceptual lifecycle.

## Decision 2 — Protocol and Research Plan

**Recommendation: Accept.**

- Protocol records methodology and is versioned.
- Research Plan records execution tasks, sequencing, assignments and operational status.
- Each plan references the exact protocol version it executes where protocol-driven research is required.
- Methodological change requires a new Protocol version or explicit deviation record; it is not merely a Plan edit.

**Reason:** prevents method, execution and progress from being conflated.

## Decision 3 — Verification and Event

**Recommendation: Accept.**

- Verification becomes an assessment object with its own `VER-` ID, target, criteria, method, inputs, result, limitations and verifier.
- Event remains the immutable action/provenance record with `EVT-` ID and records that the verification occurred.
- A Verification record must be linked to its creating Event; an Event may point to a Verification output.
- Existing `verification.schema.yaml` is redesigned to represent the assessment, while `provenance-event.schema.yaml` remains the event contract.
- Existing event-shaped VER/EVT records are migrated only through an explicit mapping; do not silently split or rename them.

**Reason:** removes competing event identities and separates assessment content from the audit trail. Claim-state changes remain governed by PL-307 and are not performed by the Verification object itself.

## Decision 4 — Review

**Recommendation: Accept.**

- Review is a first-class object with `REV-` ID.
- It binds to exact object versions/hashes or an exact reviewer package.
- It records reviewer Actor, review type, independence/conflict disclosures, scope, materials, findings, response/disposition, decision and rationale.
- Review does not itself change Claim state. A promotion or editorial approval is a separately authorized action recorded in Event and governed by PL-307 and the publication pipeline.

**Reason:** preserves the distinction between technical verification, human review and state-changing authority.

## Decision 5 — Artifact and Publication Manifest

**Recommendation: Keep separate, at least in v1.**

- Artifact (`ART-`) represents a produced research/publication output with content hash, version, build lineage and publication location.
- Publication Manifest (`MANIFEST-`) remains a distinct typed G1 publication-candidate dependency declaration with its existing ID grammar and exact-file hash.
- Artifact references the Manifest used to build/release it; Manifest declares the exact research-record dependency closure.
- Do not convert existing `MANIFEST-` records into `ART-` records or treat the two as interchangeable.

**Reason:** the G1 interface contract assigns the Manifest a specific pre-publication role, identity and hash semantics. Combining it with the output Artifact would blur input dependency declaration and produced deliverable identity.

## Decision 6 — Correction

**Recommendation: Accept.**

- Correction is a first-class `COR-` record describing the semantic correction/retraction/supersession.
- Event records creation, approval, application and publication of the correction.
- The original target remains immutable and addressable.
- A replacement receives a new object ID and the Correction links old and new objects.

**Reason:** makes correction lineage queryable without confusing a correction action with the content and rationale of the correction.

## Decision 7 — Evidence source cardinality

**Recommendation: Accept for v1.**

- Each Evidence record has exactly one primary Source and one exact source preservation artifact/locator when evidence-eligible.
- Comparative synthesis across sources belongs in Observation, Claim, or a later explicitly modeled synthesis object.
- If an extraction genuinely combines sources, create separately traceable Evidence records for each source and link them through the synthesis record.

**Reason:** keeps evidence lineage unambiguous and makes source-level provenance and hash verification enforceable.

## Decision 8 — Identifier scope

**Recommendation: staged compatibility.**

- Preserve all existing IDs exactly.
- New records use case-scoped IDs for the existing and proposed prefixes.
- Existing unscoped IDs remain valid under their legacy schema version.
- IDs are globally unique in the repository registry and never recycled.
- The exact case token grammar and sequence allocation method must be specified before enforcement.

**Reason:** prevents collisions across cases without invalidating historical identifiers.

## Decision 9 — Actor identity

**Recommendation: one ACT registry with typed actor kinds.**

- Retain `ACT-` as the single Actor identifier family.
- Use `actor_kind` to distinguish human, organization, system and model.
- Do not create separate ID prefixes until there is a demonstrated collision or access-control need.
- Store only the identity and conflict/authority information required for research governance; avoid unnecessary personal data.

**Reason:** one registry makes event attribution and authorization resolution straightforward while typed kinds preserve semantic distinctions.

## Decision 10 — Object immutability and versioning

**Recommendation: immutable identity, explicit revisions.**

- Object IDs are stable identities and are not reused.
- Draft objects may be edited while clearly marked draft and not referenced by a released package.
- Once used as evidence lineage, reviewed/approved input, event record or released artifact, material changes create a new revision/object and explicit supersession link.
- Event records are immutable.
- Exact content hashes bind review and publication approvals.

**Reason:** enables reproducibility and makes it possible to reconstruct what a reviewer or publication actually relied on.

## 11. Approval and implementation boundary

These recommendations provide a coherent v1 model. After approval, the next implementation step is to update the field-level contract and create schemas/fixtures. Before approval:
- no new schema is normative;
- no existing ID is renamed;
- no manifest contract is changed;
- no PL-307 state or promotion rule is changed;
- no historical record is silently rewritten.

**Requested human decision:** approve or return each recommendation in Decisions 1–10. A single approval of this ADR accepts all ten recommendations as a v1 design baseline, still subject to later formal schema/specification adoption.
