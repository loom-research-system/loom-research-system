# RDM v1 — Real-Case and Publication-Control Reconciliation

**Document ID:** RDM-G1-S9-REALCASE-RECON-002  
**Version:** 0.1  
**Status:** Evidence-bound implementation finding; non-normative; no adoption or freeze  
**Inspected branch:** `work/research-data-model-v1-current`  
**Inspected head:** `4d4a5a4b6c950905795d7850c35d1dddf9940c4a`  
**Related PR:** #27 (draft; unmerged)  
**Authority boundary:** PL-307 v1.0 remains locked. Publication Pipeline v0.3.1, Manifest Contract v1.0, SRCVAL v1.0.3, and CCREV v1.0.2 are pre-adoption/freeze-candidate materials. This report does not adopt or amend them.

## 1. Executive disposition

The three requested operational validations cannot be certified from the current repository state:

1. **Complete real-case RDM snapshot and real preservation files:** not available. The repository contains a legacy Flint record set, not a complete RDM v1 graph. A Library search recovered four candidate source files for the seven legacy Flint Sources; their byte lengths and SHA-256 digests were recomputed and matched the corresponding legacy `document_hash` values exactly. Three Source files remain unrecovered. None of the seven Sources has yet been converted into a complete RDM v1 preservation declaration with artifact IDs, repository paths, completeness, and limitations.
2. **Actual release candidate and verified Event chain:** not available. Flint's legacy EVT records are not RDM v1/SRCVAL event envelopes: they do not provide the required contiguous `event_sequence`, `prev_event_hash`, and canonical `event_hash` chain. No current Manifest/inventory/release candidate with the complete approval, external-review, custody, and release-integrity records was located.
3. **Three-anchor reconciliation:** the current dry-run implementation is **not conformant to the controlling pre-adoption anchor model**. It binds three records to one final Event head and orders them custody → release-integrity → gate-result. The controlling amendments instead define historical prefix anchors and a final release anchor, with event sequence and endpoint hash coordinates. The gate-result anchor is earlier than release integrity; release integrity is generated after editorial approval and must match the final Event-chain head.

Accordingly, no real-case pass, release-candidate pass, operational S9 pass, or normative conformance claim is made. Existing synthetic CI success is retained as synthetic implementation evidence only.

## 2. Repository evidence inspected

### 2.1 Flint is a legacy vertical slice, not a complete RDM snapshot

The inspected `artifacts/flint/` directory contains:
- 3 legacy Claim YAML records;
- 7 legacy Source YAML records;
- 7 legacy Evidence YAML records;
- 9 legacy Event YAML records;
- 1 legacy Diagnostic YAML record;
- historical publication-bundle Markdown files.

It does not contain the 13-object RDM v1 representation for a complete case. In particular, no complete set of RDM Request/Inquiry, Protocol, Source, Evidence, Observation, Claim, Verification, Review, Diagnostic, Artifact, Correction, Event, and Actor records was identified for Flint. Some object types may be absent because the legacy model did not represent them; they must not be invented during validation.

The existing `FLINT_CASE_SCOPE_INVENTORY_RECONCILIATION.md` already records that the required historical Manifest §5 inventory and exact historical selection-expression bytes were not located in the inspected branch state. It explicitly prohibits representing a newly generated inventory as a recovered historical inventory.

### 2.2 No real Flint preservation files are available in the inspected tree

The seven Flint Source YAML records describe source documents and contain `document_hash` values. They do not declare the RDM v1 `preservation` structure required by `source_preservation_v1.py`: preservation level, original-hash state, artifact identifiers, repository-relative artifact paths, byte lengths, capture hashes, completeness, and limitations.

The repository's `artifacts/flint/` tree contains no preservation-byte files, but the user's Library contains four actual PDF files that were materialized and hashed during this validation. The following byte-for-byte SHA-256 comparisons match the legacy Source records exactly:

| Source | Library file | Bytes | Recomputed SHA-256 | Result |
|---|---|---:|---|---|
| SRC-FLINT-001 | `FWATF_FINAL_REPORT_21March2016.pdf` | 1,872,746 | `2f0bb0e3d9d6f86bd57c2be72fc22e434188a513e339867667ebb2f2d2f7fb98` | Exact match |
| SRC-FLINT-002 | `Miguels-Memo.pdf` | 1,314,490 | `02765bd4bc8c399e5a0e3ade4147dc5b74e2fa76b999ad2a0cdf6e0af0b429bf` | Exact match |
| SRC-FLINT-005 | `FOIA-APPEAL-DENIED-MDEQ.pdf` | 15,171 | `7b9bade6bb783742d4bf7576ff9212cf6b3dd680be96f4d51d6aa0e98110feac` | Exact match |
| SRC-FLINT-006 | `Leaked internal memo shows federal regulator’s concerns about lead in Flint’s water.pdf` | 1,807,687 | `58525c1acd39cf08c0981902f24f20cf3175e41f42a6e799e97a681dd8f8f9da` | Exact match |

For SRC-FLINT-006, the matching digest identifies the user-supplied PDF print capture of a publisher webpage, not the publisher's original 2015 server-side bytes; the legacy Source record already states that limitation. A separate MDEQ/City FOIA timeline PDF was found but does not match the declared digest for SRC-FLINT-003 or SRC-FLINT-004 and is not substituted for either. No matching file was located for SRC-FLINT-003, SRC-FLINT-004, or SRC-FLINT-007. Thus actual bytes have been verified for 4/7 legacy Sources, not all Sources in the case.

These files remain Library-held artifacts, not repository-relative paths consumed by the current adapter. The adapter cannot yet certify the full Flint preservation set. A controlled RDM Source mapping and complete 7/7 file set (or explicit P0/pending decisions where appropriate) are still required.

### 2.3 No current release candidate or verifiable Flint Event chain

The legacy Flint EVT files use older event types and fields such as `event_id`, `type`, `action`, `actor`, `timestamp`, `target_object_id`, and `result`. They do not carry the SRCVAL envelope fields and sequence/anchor semantics required by the current RDM validator and SRCVAL-1.0.3 candidate. They cannot be treated as a verified current Event chain.

No complete real Flint candidate package was found containing, at minimum, the frozen case-scope inventory, Manifest, complete records snapshot, rendered artifact bytes, gate-result prefix anchor, reviewer-package snapshot and independently retained custody receipt, external-review findings and researcher dispositions for M7, editorial approval checkpoint/receipt, and final release-integrity record.

The historical Flint publication bundle is explicitly marked superseded and warns against treating its old validation statement as a current result. It is not a release candidate for this test.

## 3. Controlling pre-adoption documents and version reconciliation

The inspected control set is:

| Instrument | Located version/status | Reconciliation consequence |
|---|---|---|
| PL-307 | v1.0 locked, effective 2026-09-10 | Governing authority; unchanged. |
| Publication Pipeline | v0.3 plus controlled errata v0.3.1; pending human adoption | E-1 through E-5 and the amended G1 catalogue control the target release semantics. |
| Publication Candidate Manifest Contract | PL-LOOM-MANIFEST-1.0.1; corrected freeze candidate, not adopted | The full v1.0.1 text was located in the Library export `Pasted text(20261220-005442).txt`. It expressly supersedes the v1.0 PDF, which labels itself a freeze candidate and is deprecated by v1.0.1. The repository's v1.0.1 reference is therefore correct, but the controlling v1.0.1 text is not currently stored in the inspected repository tree. |
| Source Record Schema and Validator Interface Contract | SRCVAL v1.0.3 freeze candidate, superseding v1.0.2 upon adoption | v1.0.3 adds mandatory sequence and prefix-anchor semantics; v1.0.2 provisions remain only where not replaced. |
| Cross-Contract Consistency Review | CCREV v1.0.2 freeze candidate | Explicitly defines historical prefix anchors, final release anchor, independent custody and approval receipts, and the required implementation checklist. |
| G1 Interface Contract | v0.1 draft | Older interface reference only; not the controlling Manifest schema. |

**Version-control defect:** the earlier search initially surfaced the deprecated PL-LOOM-MANIFEST-1.0 PDF; a subsequent Library search located the complete corrected PL-LOOM-MANIFEST-1.0.1 text. The controlling target is therefore v1.0.1, consistent with the RDM reconciliation and CCREV v1.0.2. The remaining repository defect is that the corrected v1.0.1 text is present in the Library but not checked into the inspected branch, while the branch's `specifications/MANIFEST.yaml` does not register the publication contract. Before schema freeze, place the owner-approved v1.0.1 source text in the governed specification location and update the version ledger. Do not treat the deprecated v1.0 PDF as controlling.

## 4. Material conflicts in the current three-anchor implementation

The current schemas and `validate_s9_anchor_binding` are a dry-run interface, but the following are substantive incompatibilities with SRCVAL v1.0.3 and CCREV v1.0.2.

| Area | Current implementation | Controlling contract requirement | Required disposition |
|---|---|---|---|
| Anchor identity | `event_head_hash` only | Every anchor carries case/event-log identifier, `event_sequence`, `event_hash`, and applicable `records_head` plus Manifest/build binding. | Replace hash-only anchors with explicit prefix coordinates and binding context. |
| Gate-result direction | Gate result requires `release_integrity_hash`; validation order is custody → release integrity → gate result. | Build-time gate-result anchors are historical prefix anchors. Release integrity is generated after editorial approval and is the final S9 anchor. | Remove the gate-result → release-integrity dependency. The gate result cannot be downstream of a record that is generated at S9 if it is the build-time prefix anchor. |
| Custody checkpoint | Receipt records `event_head_hash` only. | Independently retained, dated receipt includes custodian, package SHA-256, `event_sequence`, and `event_hash`; its checkpoint is a historical prefix, not the final head. | Add explicit prefix sequence/hash and case/event-log plus candidate binding. |
| Release anchor | Release integrity records `event_head_hash` only. | Release integrity records final `event_sequence` and `event_hash`, and must equal the complete chain head at S9. | Add final sequence/hash coordinates and validate equality to the final chain head. |
| Prefix verification | Current wrapper derives the final chain head and requires all three anchors to equal it. | Reconstruct from genesis through each anchor sequence; verify each anchored prefix and every later contiguous extension. Historical anchors need not equal the final head. | Implement independent prefix verification for gate and reviewer checkpoints, plus full-chain validation. |
| Editorial approval checkpoint | Release integrity has only `approval_event_ref`. | CCREV v1.0.2 defines an independently retained approval receipt binding candidate hashes, approval event ID/sequence/hash, reviewer-package checkpoint, and all review/response events considered. The approval event references the same review/response identifiers and candidate-stage hashes. | Add the approval receipt/checkpoint and verify ordering and cross-bindings. |
| M7 review ordering | Custody receipt is checked, but no complete review/response event interval is anchored. | PUBSPEC v0.3.1 E-5 requires freeze → reviewer package → external review → researcher responses/dispositions → final editorial approval → S9. Approval cannot precede the review disposition it depends on. | Verify reviewer checkpoint, intervening review/response events, approval event and receipt, and final release anchor. |
| Gate semantics | Gate-result check list is treated as a single S9 pass record, including G1-REL-01. | Build-time G1 results and release-time G1-REL-01 are temporally distinct. Release integrity is not available until after editorial approval. | Separate build-time gate-result anchors from S9 release-validation results. |

### 4.1 Required anchor model

The controlling model is not “three records all share one final Event head.” It is a set of prefix checkpoints and a final anchor:

1. **Build-time gate-result anchor(s):** each records the event sequence/hash observed at that validation and binds the applicable records head and Manifest/build.
2. **Reviewer-package checkpoint:** records the exact event sequence/hash represented in the frozen reviewer package; its dated, independently retained custody receipt binds the package digest and custodian.
3. **Editorial-approval checkpoint:** the approval event and independently retained receipt bind the exact candidate hashes, reviewer-package checkpoint, and all external-review/researcher-response events considered.
4. **Final release anchor:** the release-integrity record records the final event sequence/hash and must equal the complete stored Event-chain head at S9.

The first three are historical prefix checkpoints. Later Events may extend them only contiguously and with correct predecessor hashes. Mutation at or before any anchored sequence fails even if a replacement chain is internally self-consistent. The final release anchor is the only anchor required to equal the S9 final chain head.

This is the minimum shape required by SRCVAL v1.0.3 §§3.1.2–3.1.3 and CCREV v1.0.2 §§2–3. The current three-anchor helper does not implement it.

## 5. Additional contract reconciliation points

1. **Manifest identity/version:** resolve the v1.0 versus v1.0.1 reference mismatch before freezing the schema. Preserve the external Manifest identity and canonical-body hash distinction; do not add a self-hash to the Manifest body.
2. **Inventory semantics:** preserve the complete record universe at `records_head`, per-member states, deterministic scope definition, claim-association rule, and the three claim-selection categories. Claim-state dimensions apply only to Claim members under the proposed RDM bridge; that bridge remains an explicit adoption item.
3. **Selection expressions:** align the implementation to SRCVAL v1.0.3, including strict missing/null distinctions, deterministic quantifier evaluation, error locations/categories, and canonical iteration. Report one-engine AT-25 regression-vector conformance separately from two-engine cross-implementation conformance. Current one-engine tests must not be called cross-implementation conformance.
4. **Preservation:** hash actual bytes for every declared preservation artifact and recompute at release validation. Preserve original-source hashes separately from capture hashes. P2 must be complete; P3 partial/unknown captures require explicit limitations; P0 remains reference-only.
5. **Invalidation:** any change to records_head, Manifest, inventory, relevant dependencies, or bound preservation bytes invalidates prior gate results and approvals. External preservation files must be rehashed at S9.
6. **M7:** independent external review is mandatory; an AI agent or time-separated self-review is not a substitute. Human editorial approval is distinct and must follow the external-review disposition. These are records/presence/order checks, not automated judgments of reviewer independence or editorial quality.
7. **Release integrity:** generated after editorial approval; bind records_head, Manifest, inventory, every relied-upon preservation artifact, build inputs, final artifact bytes, and the final Event-chain anchor. The release-integrity record itself is separately hashed and archived.

## 6. Validation status and acceptance gates

| Requested validation | Status | Evidence needed to close |
|---|---|---|
| Complete real-case RDM snapshot | **Blocked — not present** | Owner-approved complete RDM snapshot at a named records_head, with all typed references and lifecycle/review records. |
| Real preservation files | **Partially verified — 4/7 legacy Source digests match actual Library PDF bytes; 3/7 unresolved** | Recover or explicitly disposition the remaining Sources; create RDM preservation declarations; place or securely bind the verified bytes to stable adapter-readable paths; rerun the adapter across the complete dependency closure. |
| Actual release candidate | **Blocked — not present** | Frozen Manifest + inventory + candidate artifact bytes + complete dependency closure and build inputs. |
| Verified Event chain | **Blocked — legacy events are not conformant** | RDM/SRCVAL event log with contiguous `event_sequence`, canonical hashes, typed references, and verified genesis-to-head chain. |
| Anchor conformance | **Not conformant in current implementation** | Implement and test prefix anchors, independent custody/approval receipts, M7 event ordering, and final release-head equality. |
| Contract reconciliation | **Finding documented; implementation changes required** | Resolve version references; revise schemas, validators, fixtures, and docs against the frozen candidate text; obtain human adoption separately. |

### Acceptance evidence required before claiming completion

- A named real case and immutable records_head, explicitly approved as the test snapshot.
- Full RDM graph validation, including all 13 object types where applicable, typed references, case boundaries, lifecycle rules, and dependency closure.
- Actual preservation bytes for all required Sources; successful byte-length and SHA-256 recomputation; no synthetic temp files in the real-case result.
- A real candidate Manifest and inventory whose selection expressions re-execute against the same records_head.
- A real rendered candidate and its final byte hash.
- A valid SRCVAL event chain with sequence and hash history, plus retained gate-result, reviewer-package custody, and editorial-approval checkpoints/receipts.
- An M7 external review and researcher-response/disposition records for an M7 release; no substitution by internal or AI review.
- A release-integrity record generated after approval, binding all release inputs and the final Event-chain head.
- CI evidence tied to the exact commit containing the implementation and real-case fixture. Synthetic and real-case results must be reported separately.

## 7. Disposition

The current implementation remains a useful synthetic dry-run tranche, but it is not ready for normative adoption or real release use. Do not repair the gap by fabricating preservation bytes, reconstructing historical Flint state from the superseded publication bundle, converting legacy EVT records into supposedly historical RDM events, or creating placeholder review/approval receipts.

The next valid implementation sequence is:

1. Resolve the controlling document-version ledger and obtain an owner-approved real-case snapshot/source package.
2. Replace the hash-only same-head design with the prefix-anchor model and approval checkpoint defined by SRCVAL v1.0.3 / CCREV v1.0.2.
3. Implement the real-case adapter only against supplied, preserved source bytes and owner-approved RDM records.
4. Run the actual candidate through S7/S8/S9 and retain the complete reports and receipts.
5. Conduct a separate human adoption decision after all conformance and operational evidence is available.

**No adoption, schema freeze, release approval, or PR merge is authorized by this report.**


## 8. Evidence correction — corrected Manifest candidate located

A Library search after the initial repository inspection located the complete corrected **PL-LOOM-MANIFEST-1.0.1** text in `Pasted text(20261220-005442).txt`. That text states that v1.0.1 supersedes the v1.0 draft in every respect, corrects the status from “Frozen” to “freeze candidate,” and incorporates the R-1–R-12 corrections. The separate PDF titled `PL-LOOM-MANIFEST-1.0_Frozen (1).pdf` is the deprecated v1.0 draft and is not the controlling text where v1.0.1 differs.

This resolves the version identity question: the branch's reference to Manifest v1.0.1 is correct. It does **not** resolve repository source-of-truth placement; the corrected v1.0.1 text is in the Library export and has not yet been reconciled into the branch's governed specification/version ledger. The current schemas must be checked against the corrected v1.0.1 text, not the deprecated v1.0 PDF.
