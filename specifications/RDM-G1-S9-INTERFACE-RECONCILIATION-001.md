# RDM v1 — G1/S9 Interface Reconciliation

**Document ID:** RDM-G1-S9-INT-001  
**Version:** 0.1  
**Status:** Implementation reconciliation draft; non-normative; dry-run basis only  
**Work branch:** `work/research-data-model-v1-current`  
**Authority boundary:** PL-307 v1.0 remains locked and unchanged. Publication Pipeline v0.3.1, Manifest Contract v1.0.1, and SRCVAL v1.0.2 remain freeze candidates pending human adoption. RDM ADR-001 is the approved v1 design baseline, not a normative schema freeze.

## 1. Purpose

This document reconciles the approved RDM v1 object model with the existing Project Loom publication contracts. It does not replace those contracts, declare them adopted, or claim that G1/S9 is implemented. Its purpose is to prevent incompatible object representations from being silently accepted.

The publication pipeline stages remain:

| Stage | Responsibility |
|---|---|
| S7 | Run the 11 build-time G1 procedural-integrity rules against the records snapshot and candidate Manifest, before rendering. |
| S8 | Run G2 presentation checks and human editorial examination of the rendered candidate; disposition material editorial flags. |
| S9 | Run post-render release validation: M7 external-review and editorial-approval checks, plus release-integrity validation for both release classes. |
| S10 | Release the candidate only after the applicable S9 requirements pass. |

The build-time G1 rule set is: `G1-PRO-01`, `G1-PROV-01`, `G1-VER-01`, `G1-CON-01`, `G1-HIST-01`, `G1-HIST-02`, `G1-MAN-01`, `G1-PRES-01`, `G1-SRC-01`, `G1-INV-01`, and `G1-SEL-01`. The release-time rules are `G1-REV-01` and `G1-EDIT-01` for `m7_public`, plus `G1-REL-01` for both `interim_dev` and `m7_public`. The release-time rules validate existence, linkage, ordering, and integrity; they do not certify the quality of the human judgments recorded.

G1 is fail-closed for procedural integrity. G2 is fail-honest about epistemic presentation. Neither gate decides whether evidence is authentic, a reviewer is genuinely independent, a scope definition is intellectually sound, or an editorial judgment is reasonable.

## 2. Source contracts and implementation status

The implementation target is the corrected pre-adoption contract set:

- Publication Pipeline Specification v0.3 plus controlled errata v0.3.1.
- Publication Candidate Manifest Contract v1.0.1.
- Source Record Schema and Validator Interface Contract v1.0.2.
- Cross-Contract Consistency Review v1.0.1.
- PL-307 v1.0, locked 2026-09-10.
- RDM-ADR-001, approved design baseline.

The older `G1_INTERFACE_CONTRACT_v0.1.md` is not the controlling Manifest schema. Its preservation and event-history principles remain relevant only where not superseded by the corrected contracts.

All implementation against the publication contract set is a dry run until the required human adoption occurs. Passing tests must not be described as normative conformance or operational release readiness.

## 3. Object boundary and identity

### 3.1 Publication Manifest

A publication Manifest is a G1 control document, not an RDM canonical research object and not an Artifact. It declares the exact candidate content and dependency boundary. The rendered Artifact is a separate RDM object.

The Manifest Contract v1.0.1 body does not contain `manifest_id` or `manifest_hash`. To preserve that frozen-candidate field list while honoring RDM-ADR-001 Decision 5, the proposed RDM bridge uses the repository filename stem as the external Manifest identity:

`manifests/MANIFEST-{CASE}-{NNN}.yaml`

The filename stem is the `manifest_id`; it is not inserted into the Manifest body. The SHA-256 `manifest_hash` is computed over the canonical Manifest body under Manifest Contract §2.1–2.2. It is not a hash of arbitrary YAML formatting and is never embedded in the Manifest itself.

**Open adoption item:** confirm this filename-to-identity rule in the pre-adoption Manifest contract reconciliation before freezing any Manifest schema.

### 3.2 Artifact binding

An RDM Artifact references the Manifest used to build it through `manifest_id`. The integration adds `manifest_hash` as the exact canonical Manifest hash consumed by that Artifact. The Artifact's own `content_sha256` remains the hash of the rendered output bytes; it is not the Manifest hash.

The following identities must remain distinct:

- `manifest_id`: external Manifest identity, derived from its canonical filename.
- `manifest_hash`: canonical Manifest body hash.
- `artifact.id`: RDM output Artifact identity.
- `artifact.content_sha256`: hash of final rendered Artifact bytes.
- `inventory_hash`: canonical case-scope inventory hash.
- `integrity_record_hash`: canonical release-integrity record hash.

No one of these hashes substitutes for another.

## 4. Manifest and inventory compatibility

The Manifest Contract v1.0.1 defines a closed field set and exact release-class behavior.

Required Manifest fields are:

`manifest_schema_version`, `artifact_id`, `artifact_version`, `release_class`, `records_head`, `claims[]`, `evidence[]`, `sources[]`, `observations[]`, `events[]`, `declared_unresolved[]`, `declared_contested[]`, `declared_contradicted[]`, `case_scope_inventory`, `claim_exclusions[]`, `case_scope_summary`, `rendered_scope_summary`, `preservation_summary`, `limitations_input`, `disclosures[]`, and `release_metadata`.

`release_class` is exactly `interim_dev` or `m7_public`. For `interim_dev`, `external_review_reference` and `editorial_approval_reference` must be absent—not null, empty, or placeholder values. For `m7_public`, both must be present and resolvable.

Canonical list ordering is field-specific. Identifier lists are byte-wise lexicographically ascending. `events[]` preserves append-only event-chain order and must never be sorted by identifier. The three self-hashing documents are Manifest, case-scope inventory, and release-integrity record; each hash is calculated over its canonical body with its own hash field absent. Manifest hash is external to the Manifest body.

### 4.1 RDM inventory-state conflict

Manifest Contract v1.0.1 describes inventory `records[].states` as a four-dimension vector. RDM-ARCH/DMS explicitly reserve the four PL-307 dimensions for Claim records and prohibit copying those dimensions onto non-Claim objects.

The proposed minimal bridge is:

- For a Claim inventory member, `states` contains all four values: `workflow_status`, `epistemic_status`, `verification_level`, and `promotion_stage`. RDM's Claim `status` maps to `workflow_status`.
- For a non-Claim member, `states` is an empty object. Object-specific lifecycle fields remain on that object's RDM record and are not relabeled as PL-307 dimensions.
- Scope-summary counts are computed only from Claim members' `epistemic_status`: unresolved, contested, and contradicted. No other dimension contributes.

This is a proposed pre-adoption clarification, not a silent reinterpretation of an adopted contract. It requires reconciliation in the Manifest/SRCVAL contract set before the inventory schema can be treated as frozen.

### 4.2 Selection boundary

Inventory claim categories are exactly:

- `rendered`
- `excluded_from_rendered`
- `outside_declared_scope`

Manifest `claims[]` must equal the inventory's rendered Claim set. `claim_exclusions[]` must equal the excluded set, including reasons, and use the token `excluded_from_rendered`. `excluded_from_rendered_scope` is invalid. Every `outside_declared_scope` claim requires a `scope_rationale`.

Inventory generation must be reproducible from the exact `records_head` using the recorded `scope_definition` and `claim_association_rule`. Both rules carry `rule_id`, `rule_version`, `rule_text`, and `selection_expression`; `generation_method` carries `tool_id`, `tool_version`, and `invocation`. The existing bounded selection-expression implementation is a candidate engine, but conformance must be demonstrated against the SRCVAL v1.0.2 execution contract and its AT-25 vectors. The existence of the parser alone is not proof of that conformance.

## 5. Preservation bridge

The publication contract uses:

- `preservation_level`: P1 original bytes, P2 complete archival capture, P3 rendered capture, P0 reference-only.
- `hash_state`: `original_hash_verified`, `capture_hash_verified`, `original_hash_pending`, or `preservation_unavailable`.

RDM Source v1 currently uses `preservation.level` values `original_bytes`, `archival_capture`, `rendered_capture`, and `metadata_only`, plus `original_hash_status` and per-artifact hashes.

The proposed adapter mapping is:

| RDM Source preservation.level | Publication preservation_level |
|---|---|
| `original_bytes` | `P1` |
| `archival_capture` | `P2` |
| `rendered_capture` | `P3` |
| `metadata_only` | `P0` |

Hash-state mapping must inspect both original-hash status and the actual preserved artifact hashes. A pending original hash with a valid hashed P2/P3 capture maps to `capture_hash_verified`, not `original_hash_verified`. A missing or unverified capture cannot be promoted to a verified state. P0 maps to `preservation_unavailable` and remains reference-only.

One Source may have multiple preservation artifacts; every artifact relied on by the rendered closure must appear exactly once in the release-integrity record. One artifact belongs to exactly one Source. Capture hashes must never be represented as original-source hashes.

**Implemented dry-run adapter:** `loom_validator/source_preservation_v1.py` maps the four RDM levels to P1/P2/P3/P0, validates each Source against the RDM schema, recomputes SHA-256 and byte length for every declared artifact, rejects unsafe paths and duplicate artifact assignments, and derives the publication `preservation_summary`. `validate_manifest_preservation` additionally requires the supplied Source IDs to equal Manifest.sources and compares the derived summary with the Manifest value. The adapter returns the verified bytes for downstream S9 binding.

The adapter deliberately maps P2/P3 Sources to `capture_hash_verified` when it has verified the capture bytes; it does not call those bytes original-source bytes, even where a Source separately records an original hash as verified. P1 requires exactly one complete original-source-bytes artifact whose declared digest equals `original_sha256`. P2 artifacts must be marked complete; P3 partial/unknown captures require an explicit limitation. A Source marked with `original_hash_status: verified` must carry `original_sha256`; pending/not-applicable states must not carry a digest. P0 remains `preservation_unavailable`.

**Dependency-closure implementation added (draft):** `loom_validator/dependency_closure_v1.py` derives the candidate closure from rendered Claims and typed RDM links. It includes direct, contradictory, and resolution Evidence; all Verifications linked to rendered Claims and their Evidence; Observations linked to derived Evidence and their complete Evidence sets; and each required Evidence's Source. It compares the derived Claim/Evidence/Source/Observation sets against the Manifest, checks the inventory against the complete case snapshot, and checks Evidence source-version freshness. The closure derivation is now called by `validate_manifest_inventory`, making it part of the S7 Manifest/inventory validation path. The same validator accepts the S9 release-integrity record and then requires every preservation artifact declared by each required Source to appear exactly once with matching Source identity and digest; actual bytes remain checked by `validate_release_integrity`. Synthetic adversarial tests cover omissions, extras, wrong types, dangling/cross-case references, stale Source versions, digest substitution, incomplete S9 bindings, and an S7 integration regression. This remains a dry-run implementation: it has not yet been run against a complete real-case release snapshot, and no real case preservation files have been certified.

## 6. Event-history bridge — implementation mapping added; anchor integration remains open

SRCVAL v1.0.2 requires an append-only event envelope with `event_id`, `event_type`, `actor`, `timestamp`, typed `references`, `rationale`, `prev_event_hash`, and `event_hash`. The hash payload excludes only `event_hash`; exactly one genesis event per chain has a null `prev_event_hash`; each subsequent event links to the immediately preceding event hash.

The RDM Event draft schema now carries the envelope fields directly. The lossless field mapping is:

| SRCVAL envelope field | RDM Event field |
|---|---|
| `event_id` | `id` |
| `event_type` | `event_type` |
| `actor` | `actor_id` |
| `timestamp` | `occurred_at` |
| `references` | `references` |
| `rationale` | `rationale` |
| `prev_event_hash` | `prev_event_hash` |
| `event_hash` | `event_hash` |

RDM-specific `sequence`, `action`, `target_object_id`, `target_object_type`, `input_object_ids`, and `previous_event_id` remain supplementary fields. They do not enter the SRCVAL event hash payload. The graph validator checks that the primary target and all input IDs are represented in typed `references`, that typed references resolve to the declared object types and case, and that `previous_event_id` agrees with the preceding Event in the chain. The canonical hash is computed over exactly the eight SRCVAL envelope fields with `event_hash` omitted.

`loom_validator.rdm_v1.validate_rdm_event_chain` now checks contiguous sequence numbering, one genesis Event, predecessor ID/hash linkage, canonical envelope hashes, typed-reference ordering, and target/input reference coverage. The RDM Event schema rejects missing envelope fields. The old ambiguous `event_sha256` field has been replaced by `event_hash`.

**S9 three-anchor implementation (dry-run):** two explicit closed schemas now define the previously missing external records: `gate-result.schema.json` and `reviewer-package-custody.schema.json`. The release-integrity schema now accepts `reviewer_package_custody_receipt_hash`. The custody receipt binds the package digest, custodian, receipt time, and verified Event-chain head. For M7, the release-integrity record binds the canonical custody-receipt hash and must be generated no earlier than the receipt. The gate-result record binds the canonical release-integrity hash, the same Event-chain head, its evaluator/time, and per-rule statuses. `validate_s9_anchor_binding` enforces the chain `custody receipt → release-integrity record → gate result`, exact hash links, shared Event-chain head, passed gate status, and timestamp order. `validate_s9_anchors_against_event_chain` first validates the supplied RDM Event chain and derives the head hash itself before invoking the anchor check, avoiding caller-supplied head substitution. A changed custody receipt invalidates the integrity hash; a changed integrity record invalidates the gate-result hash; a changed Event-chain head invalidates all three bindings. This is a proposed dry-run interface, not a normative amendment to the publication specifications. The caller must supply an Event-chain head already verified by `validate_rdm_event_chain`; the anchor validator does not authenticate the chain by itself.

## 7. Review and approval bridge — blocking schema reconciliation

### 7.1 External adversarial review

For M7, `G1-REV-01` requires a complete independent external adversarial review and disposition of every material finding. The review record must identify examined records/artifacts, challenged claims, provenance defects, contradictions and alternatives, missing evidence, recommended corrections/downgrades/withdrawals, per-claim dispositions, reviewer independence/conflicts, and the researcher's response.

RDM Review currently has an overall `findings[]` string list and one overall `disposition`. That does not encode per-finding disposition and researcher response. A passing check cannot be built from the overall disposition alone. The review-report storage form is open in the source contract, but the required content is not optional.

### 7.2 Editorial approval

For M7, `G1-EDIT-01` requires a human editorial approval event that binds the exact candidate, `manifest_hash`, and `final_artifact_hash`. Approval must occur after the external-review findings have been dispositioned. The approval event references candidate-stage values only; it must not reference the later release-integrity or reconciliation record.

RDM Artifact currently links an approval Review and approval Event, but the Event schema does not yet carry the complete candidate binding. The RDM Review/Event representation must be extended or explicitly mapped before this check can be claimed.

## 8. S9 release-integrity record

The release-integrity record is a separate release-stage document, not an RDM canonical object. It is generated after editorial approval and applies to both release classes. It contains:

- `records_head`
- `manifest_hash`
- `case_scope_inventory_hash`
- `preservation_artifact_hashes[]` with `artifact_id`, `source_id`, `preservation_level`, `hash_state`, `artifact_sha256`, and optional `capture_hash`
- `event_head_hash`
- `approval_event_ref`
- `build_identifier`
- `build_inputs`: `renderer_version`, `template_hash`, `toolchain_ids[]`
- `final_artifact_hash`
- `generated_at`, `generated_by`
- `integrity_record_hash`

The integrity record references the approval event. The approval event never references the integrity record. At S9, G1-REL-01 recomputes the Manifest, inventory, every bound preservation artifact, final Artifact, and integrity-record hashes; verifies the event head; verifies exact approval-hash equality; and verifies build identity/inputs. For M7 it also requires the reviewer-package custody receipt and checks its digest and event-head binding.

### 8.1 Invalidation

Any change after validation or approval to `records_head`, Manifest content, relevant dependencies, the case-scope inventory, the event log relative to its anchors, or any bound preservation artifact invalidates prior G1/G2 results and approvals. A full re-run is required. Repository commit identity alone does not protect external preservation bytes; those bytes must be re-hashed at S9 and later verification.

### 8.2 Interim approval-event ambiguity

The Manifest release-class table says a human editorial approval record is not required for `interim_dev`, while the release-integrity record requires `approval_event_ref` for both classes and G1-REL-01 requires that reference to resolve to an event carrying the approved Manifest and final-Artifact hashes. The source contract does not clearly name the interim event type or its authority.

The dry-run validator therefore applies this provisional interpretation: both release classes must resolve `approval_event_ref` to an event carrying matching `approved_manifest_hash` and `approved_final_artifact_hash`; only `m7_public` is required to use the `editorial_approval` event type and satisfy G1-EDIT-01. This is an implementation assumption, not a settled normative rule. The pre-adoption contract set must state what event authorizes an `interim_dev` release and who may create it before the behavior is frozen.

## 9. Implementation order and acceptance criteria

1. Freeze the RDM-to-Manifest identity and Claim-only inventory-state bridge as pre-adoption clarifications.
2. Run the draft transitive dependency-closure validator against a complete real-case snapshot; wire it into the S7/S9 release invocation; then run the Source preservation adapter against real case files and bind every closure artifact into the S9 integrity record.
3. Exercise the S9 three-anchor validator against a complete release fixture and an actual verified Event chain; then reconcile the dry-run gate-result and custody-receipt schemas with the controlling pre-adoption publication contracts before any normative freeze.
4. Extend Review/Artifact/Event representation for M7 finding disposition, researcher response, review ordering, and exact editorial candidate binding.
5. Implement Manifest and inventory schema validation, canonical hash verification, claim-selection equality, state-summary recomputation, and dependency closure.
6. Implement S7 G1 rules and S9 G1-REV-01, G1-EDIT-01, and G1-REL-01 as separate stage-specific validators.
7. Add AT-1 through AT-28 fixture coverage and rule-to-test coverage reporting; include invalidation tests and custody checks.
8. Run the integrated validators in CI as dry-run checks. Do not claim operational verification until required checks, anchors, reviewer-package custody, and release archives are demonstrated in the live process.

## 10. Non-claims

A passing schema or validator establishes only that the supplied records, references, derivations, hashes, and required process records satisfy the implemented checks. It does not establish scope honesty, reviewer independence or quality, source authenticity, substantive truth, or editorial soundness. Human research review and editorial authority remain necessary.

No document in this integration set changes PL-307 v1.0, automatically promotes a Claim, converts a Manifest into an Artifact, migrates historical records, authorizes release, or makes the publication contracts normative.


## 11. Superseding implementation finding — real-case and anchor reconciliation

**Status correction (2026-12-22):** the S9 three-anchor implementation described in §6 above is a synthetic dry-run only and is **not conformant** to the controlling pre-adoption anchor model. Its shared-final-head check and custody → release-integrity → gate-result ordering conflict with SRCVAL v1.0.3 and CCREV v1.0.2. Those instruments require sequence-addressed historical prefix anchors for build-time gate results and reviewer-package custody, an independently retained editorial-approval checkpoint/receipt, and a release-integrity record generated after approval that matches the final Event-chain head at S9. The current schemas also omit required case/event-log identity, event sequence, and applicable records_head/Manifest/build bindings.

The repository does not currently contain a complete real Flint RDM v1 snapshot, actual preserved source bytes for the Flint Sources, or a current Flint release candidate with a verified SRCVAL Event chain. The legacy Flint EVT files cannot serve as that chain. Therefore no real-case preservation or S9 validation has been completed.

The controlling version references also require reconciliation: the located Manifest freeze candidate is PL-LOOM-MANIFEST-1.0, while this document cites v1.0.1; SRCVAL v1.0.3 and CCREV v1.0.2 are the relevant later freeze-candidate amendments for event-prefix anchors. Do not treat the earlier version references in this document as resolved.

The evidence-bound findings and required corrections are recorded in [RDM-G1-S9-REALCASE-RECONCILIATION-002.md](RDM-G1-S9-REALCASE-RECONCILIATION-002.md). That report supersedes any implication in §6 that the current three-record helper is an adequate implementation of the controlling anchor model. It does not amend the source contracts, authorize normative adoption, authorize release, or authorize PR merge.
