# PR #25 Reconciliation and Flint Vertical-Slice Status

**Audit date:** 2026-12-15  
**Audited PR:** [#25 — Restore locked PL-307 v1.0 and harden research request intake](https://github.com/loom-research-system/loom-research-system/pull/25)  
**Base:** `main` at `505b9110e17efae851a42082bedcff0eea91a2da`  
**Audited head:** `fix/research-intake-validation` at `9c28d643ffbf027e84e268ce25f8e4db0c19bc44`  
**Decision:** Keep draft and unmerged. Do not bypass the repository-wide validator.

## 1. Pull-request state

At audit time PR #25 is open, draft, and reported mergeable by GitHub. It is not merged. Its head contains the complete PL-307 v1.0 specification; the base branch does not yet contain that restored text.

The branch makes substantive improvements:
- Restores the complete 31-section PL-307 v1.0 specification (LOCKED; effective 2026-09-10).
- Correctly separates epistemic `supported` from promotion-stage `accepted`.
- Adds repository-wide JSON/YAML record loading and schema validation.
- Adds or repairs observation and verification schemas.
- Adds cross-object checks for provenance, verification floors, promotion events, atomicity review, protocol references, AI/OCR source re-examination, and placeholder evidence.
- Unifies GitHub issue intake and makes duplicate issue ingestion idempotent.
- Adds intake validation and regression/adversarial tests.

The prior version-reconciliation document's statements that the observation schema is corrupt and that the generic validator only scans a narrow set of directories describe the pre-PR baseline. They are superseded by the branch changes and must not be repeated as current branch defects.

## 2. CI result: exact failure boundary

Workflow: [Research Pipeline Tests run 47002786662](https://github.com/loom-research-system/loom-research-system/actions/runs/47002786662)  
Head SHA: `9c28d643ffbf027e84e268ce25f8e4db0c19bc44`  
Result: **failure**.

The 70 unit/regression tests pass. The persisted inquiry/plan validation step exits successfully but reports **zero** persisted inquiry/plan JSON records; this is a vacuous pass, not evidence that persisted intake records were exercised in this repository snapshot.

The final repository-wide validator reports **23 errors**:

| Rule | Records | Count | Required disposition |
|---|---|---:|---|
| `PROMOTION-005` | `CLM-EROS-001` | 1 | Add a real, append-only human promotion event only if a human governance decision actually occurred; otherwise revise the claim's promotion state. |
| `VERIFICATION-002` | `CLM-EROS-001` | 1 | Retrieve usable evidence from at least two independent sources and document independence, or lower the claim's verification state. |
| `CONTRADICTION-002` | `CLM-EROS-001` | 1 | Supply evidence supporting the claimed contradiction resolution, or restore an unresolved/contested state. |
| `PROVENANCE-003` and `PROVENANCE-004` | `EVD-EROS-001`–`EVD-EROS-008` | 16 | These eight evidence records point to sources not marked retrieved and contain placeholder excerpts/locators. Retrieve and inspect the sources and replace placeholders, or keep the records out of the evidence-bearing repository set. |
| `ATOMICITY-001` | `CLM-FLINT-002`, `CLM-FLINT-003` | 2 | A human reviewer must inspect each claim for atomicity and record the event. Do not fabricate reviewer events. |
| `PROVENANCE-004` | `EVD-NDAA-001` | 1 | Replace placeholder evidence only after source inspection, or remove it from the evidence-bearing record set. |
| `SOURCE-002` | `SRC-NDAA-001` | 1 | Record the actual retrieval method if retrieval occurred; otherwise correct the retrieval state. |

**Total: 23.** These are data and governance failures, not unit-test failures. The fail-closed result is correct. Do not weaken the validator, suppress these records, or manufacture evidence to obtain a green check.

### Required CI/repository decisions

1. Decide whether EROS/NDAA draft artifacts belong in the canonical repository-wide validation set before they meet PL-307 requirements. If they remain there as typed research records, they must validate. If they are drafts, create an explicit draft/package boundary with transparent validation semantics; do not silently exclude them.
2. Resolve the EROS claim and evidence records using the actual source material and human governance history. Do not promote by inference.
3. Resolve the NDAA placeholder and retrieval-method records from source material.
4. Obtain human atomicity review for Flint claims 002 and 003.
5. Add a non-vacuous intake integration fixture or test that verifies persisted inquiry/plan records are actually present and validated in CI.
6. Re-run all tests and the complete repository validator. Merge only after the intended canonical record set passes and the PR has received the required review.

## 3. Flint vertical-slice audit

### 3.1 Current machine-readable record inventory

The branch contains:
- Claims: `CLM-FLINT-001` through `CLM-FLINT-003`.
- Sources: `SRC-FLINT-001` through `SRC-FLINT-007`.
- Evidence: `EVD-FLINT-001` through `EVD-FLINT-007`.
- Events: `EVT-FLINT-001` through `EVT-FLINT-007`.
- Diagnostic: `DIAG-FLINT-001`.
- Case-specific validator: `scripts/validate_flint_artifacts.py`.
- Human-readable analysis: `content/flint-lcr-sample-invalidation-analysis.md`.

### 3.2 Claim state

| Claim | Current state | Audit finding |
|---|---|---|
| `CLM-FLINT-001` | `supported`, `cross_verified`, `accepted`, workflow `completed` | Has two evidence records linked to distinct sources, source-confirmation events, contradiction-resolution event, promotion event, independent-audit event, and atomicity event. Its public bundle must nevertheless be reconciled against current PL-307 v1.0 and the current source records before republication. |
| `CLM-FLINT-002` | `proposed`, `source_backed`, `candidate`, workflow `under_review` | Correctly remains provisional. The repository validator flags the missing human atomicity event. Its underlying source is contemporaneous secondary reporting; the claim establishes what the article reported, not the truth of every underlying assertion. |
| `CLM-FLINT-003` | `proposed`, `source_backed`, `candidate`, workflow `under_review` | Correctly remains provisional. The repository validator flags the missing human atomicity event. Its source is an EPA OIG report; keep the scope to the OIG's retrospective conclusion and do not infer what individual officials knew absent supporting evidence. |

`SRC-FLINT-003` is **not currently an unresolved source record** in the audited branch: it is marked retrieved, has a FOIA-production retrieval method, and has a recorded SHA-256. The original LCR and revised LCR are separately represented by `SRC-FLINT-003` and `SRC-FLINT-004`. The source records do not, by themselves, prove that the corresponding source bytes are committed to the repository; the recursive repository tree contains the YAML records and analysis, but not the original/revised LCR PDF files.

### 3.3 Original → revised LCR → FOIA appeal chain

The current records and analysis support this bounded documentary reconstruction:

1. **Original LCR:** `SRC-FLINT-003`, dated 2015-07-28. Its associated evidence (`EVD-FLINT-003`) records the original report's statement that 175 sample bottles/instructions were distributed and that the city had not reached the minimum number for the monitoring period.
2. **Revised LCR:** `SRC-FLINT-004`, dated 2015-08-20. Its associated evidence (`EVD-FLINT-004`) records that the form says it was revised after a conference call with DEQ staff, two samples were removed for not meeting criteria, the required sample count was reduced to 60 due to population, and 69 samples were listed as taken.
3. **FOIA appeal response:** `SRC-FLINT-005`, dated 2015-09-28. Its associated evidence (`EVD-FLINT-005`) records that the agency placed the conference call between July 28 and August 20, 2015, and identified the handwritten notes on the draft LCR and two laboratory sample-report pages as the information then available concerning the two invalidated samples.

The source chain supports the existence of an original report, a revised report, a conference-call reference, and an agency response describing the available invalidation documentation. It does not establish the identities or full rationale for the two invalidated samples unless the underlying handwritten notes and laboratory reports are inspected.

The analysis memo also cites the EPA 2016 Michigan Drinking Water Program Review for its retrospective findings about the population-based 60-sample requirement and the inadequately documented sample invalidations. That report currently needs its own explicit source record and evidence objects in the machine-readable Flint package before those statements can be treated as fully traceable Loom claims.

### 3.4 Evidence and source-integrity gaps

- The branch's recursive tree does not contain the original LCR, revised LCR, FOIA appeal PDF, or the underlying two laboratory sample-report pages as source files. The source records contain hashes, but the hashes cannot be independently recomputed from files absent from the repository.
- The analysis says images of the original and revised forms are preserved in the source set and parsed text is incomplete because the PDFs are image-based. The source bytes and the exact page images must be available to the reviewer for visual inspection.
- The EPA 2016 Michigan Drinking Water Program Review is cited in the analysis but is not represented as one of `SRC-FLINT-001`–`SRC-FLINT-007`; add a source/evidence record only after verifying the exact report and relevant pages.
- The two laboratory sample reports and handwritten notes are the outstanding primary materials needed to resolve which samples were excluded and the contemporaneous reasons. The FOIA appeal letter is evidence that those materials were supplied/identified, not a substitute for inspecting them.
- The source record for the FOIA appeal response should be checked against the complete PDF, including the initial September 10 denial and the September 28 appeal response, and its source title should accurately describe the combined file.

### 3.5 Human review required

The repository validator requires a human `atomicity_verification` assessment event for `CLM-FLINT-002` and `CLM-FLINT-003`. These are not administrative fields to fill automatically. A human reviewer must:
- inspect the exact claim wording;
- decide whether it expresses one discrete, falsifiable assertion;
- record the reviewer identity, date, method, result, and rationale in an append-only event;
- request a claim rewrite if it contains more than one assertion.

Until that review occurs, both claims remain proposed/candidate/source-backed. No promotion is authorized by this audit.

### 3.6 Public publication status

The existing `artifacts/flint/PUBLICATION_BUNDLE.md` claims a prior mechanical CI pass and uses the earlier PL-001 v1.1 framing. It also contains a broad diagnostic thesis and a contradiction resolution narrative that should be checked against current PL-307 v1.0 and the current machine-readable evidence. It must not be treated as proof that the current repository state passes the current validator.

Before republication:
- regenerate the Flint manifest using the current case validator;
- ensure its manifest reports exactly what it checked and does not imply source authenticity or independent human review;
- reconcile the public bundle with current claim states and current ontology/specification references;
- remove or clearly mark any stale validation badge or “fully audited” assertion;
- publish the sample-invalidation analysis only with the missing EPA source represented and the uncertainty about intent preserved.

## 4. Work sequence

### Gate A — PR #25
1. Preserve PR #25 as draft.
2. Resolve the 23 repository-wide validator errors using source material and actual human review.
3. Fix the vacuous zero-record intake validation check.
4. Run CI again and inspect the full logs.
5. Obtain review and merge only when all required checks pass.

### Gate B — Flint vertical slice
1. Ensure the original LCR, revised LCR, FOIA appeal response, handwritten notes, and two lab reports are available as inspectable source files; recompute hashes from actual bytes.
2. Inspect the original and revised LCR images side by side; record precise page/field locations for the 100→60 and 71→69 changes and the comments.
3. Inspect the two laboratory reports and handwritten notes; map each to the excluded sample and document what can and cannot be inferred.
4. Add the EPA 2016 Michigan Drinking Water Program Review as a source and add exact evidence passages supporting the population/sample-count and invalidation findings.
5. Reconcile `SRC-FLINT-003`–`SRC-FLINT-005` and their evidence records with the inspected source bytes.
6. Obtain and record the two outstanding human atomicity reviews; do not fabricate these events.
7. Re-run the general validator and the Flint-specific validator.
8. Regenerate the audit manifest and public case bundle from the validated records.
9. Have the complete case reviewed independently against the source files and the publication output.

## 5. Release decision

**PR #25: NOT READY TO MERGE.**  
**Flint vertical slice: PARTIALLY COMPLETE; NOT READY TO LABEL FULLY AUDITED OR PUBLISH AS A CURRENTLY VALIDATED BUNDLE.**

The useful progress is real: PL-307 v1.0 has been restored on the branch, 70 tests pass, the original/revised/FOIA source chain is represented in records, and the central sample-invalidation analysis is more carefully bounded than the earlier narrative. The remaining blockers are also real: repository-wide record-governance failures, missing primary source bytes in the repository tree, missing lab/handwritten-note inspection, a missing EPA program-review source record, and two human atomicity reviews.
