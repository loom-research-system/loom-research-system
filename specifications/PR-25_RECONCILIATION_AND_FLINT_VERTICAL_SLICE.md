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


## 6. Post-audit update — 2026-12-16

This addendum supersedes stale point-in-time statements above where later repository changes have occurred.

### Current PR and branch state

- PR #25 remains **open, draft, and unmerged**.
- Current audited PR head before this addendum: `8095a32e87002b277ead7d777a81514c1c38fb3a`; this addendum and the baseline documents add further commits to the same branch.
- Base branch: `main`.
- The complete PL-307 v1.0 file remains branch-only. On `main`, the same path contains only a placeholder heading stating that the full text is to be populated.

### Human atomicity reviews now present

The two human atomicity verification events have since been added and fetched back from the branch:

- `EVT-FLINT-008.yaml` for `CLM-FLINT-002`.
- `EVT-FLINT-009.yaml` for `CLM-FLINT-003`.

These events record the founder's approval and are not independent external reviews. They address the specific missing atomicity events identified in the earlier audit. They do not promote either claim or change its epistemic status, verification level, or promotion stage.

### Source 006 preservation update

The user supplied an eight-page PDF print capture of the Michigan Public article by Lindsey Smith, published 2015-07-13. The capture was visually inspected; the Brad Wurfel quotation is on page 2. The capture SHA-256 is:

`58525c1acd39cf08c0981902f24f20cf3175e41f42a6e799e97a681dd8f8f9da`

The hash is recorded in `SRC-FLINT-006.yaml` and `EVD-FLINT-006.yaml` as the hash of the preserved PDF capture. It does not authenticate the original 2015 server-side article file or prove that the current webpage is byte-identical to its 2015 state.

### Latest CI result at the prior PR head

Workflow: Research Pipeline Tests  
Run: [49683930630](https://github.com/loom-research-system/loom-research-system/actions/runs/49683930630)  
Head: `8095a32e87002b277ead7d777a81514c1c38fb3a)  
Result: **failure**.

- Unit/regression test step: passed.
- Persisted inquiry/plan validation step: exited successfully, but the step's earlier run behavior reported zero persisted inquiry/plan JSON records. Treat this as a vacuous pass unless a non-zero persisted-record assertion is demonstrated.
- Complete repository validation step: failed.

The earlier count of 23 errors and the earlier Flint atomicity blockers are a prior run's diagnostics, not a verified count for this latest run. The latest run's exact repository-validator diagnostics still need to be retrieved and inspected. Do not carry forward the old count as current.

### Baseline documents added on this branch

- `specifications/MANIFEST.yaml` now records PL-307, PL-001, Ontology, evidence/provenance model, schema-set status, validator status, case-specification status, and known historical/superseded versions.
- `specifications/GOVERNANCE_AUTHORITY_HIERARCHY.md` now states the precedence of normative research rules, project governance, ontology, protocols, schemas, validators, case/publication artifacts, and downstream applications.

Both files remain proposals on the PR branch until review and merge. The manifest explicitly records that the schema set and validator are unversioned implementation components and that the current validator is not release-approved.

### Current release decision

**PR #25 remains NOT READY TO MERGE.** The baseline restoration is substantively present on the branch, but the complete repository validator still fails, intake validation remains potentially vacuous, and the exact current validator diagnostics have not yet been reconciled. Do not merge or represent `main` as having the restored baseline until those gates are closed.


## 7. CI diagnostics and remediation update — 2026-12-16

### Latest run

Workflow run: [49699668789](https://github.com/loom-research-system/loom-research-system/actions/runs/49699668789)  
Head: `fb7cd1ce91b3d5a990809908bbd6ec669fcea7d7`  
Result: **failure**. The unit suite passed (73 tests); both repository-level validation steps exposed real outstanding conditions.

### Persisted inquiry/plan validation

The prior script printed `Validated 0 inquiry/plan JSON records` and returned success. This was vacuous.

The script now fails closed unless it finds at least one persisted JSON inquiry and at least one persisted JSON plan. Three tests cover:
- empty repository record sets fail;
- an inquiry without a persisted plan fails;
- a schema-valid persisted inquiry/plan pair passes.

The new CI result is intentionally **failure**, because this branch contains zero persisted inquiry JSON records and zero persisted plan JSON records. The test suite confirms the validator itself using temporary test records, but those fixtures are not misrepresented as repository data. The repository-level step must remain blocked until real persisted records exist or the workflow's stated validation target is deliberately redesigned.

### Repository-wide validator: 21 errors

The workflow now runs repository-wide validation even when persisted inquiry/plan validation fails, so both diagnostics remain visible in one run.

The latest validator output contains **21 errors**, grouped as follows:

1. **CLM-EROS-001 — 3 errors**
   - Missing distinct `promotion_event` for `accepted`.
   - `cross_verified` has zero usable independent sources.
   - `contradiction_status: resolved` lacks `contradiction_resolution_evidence`.

2. **EROS evidence — 16 errors**
   - EVD-EROS-001 through EVD-EROS-008 point to SRC-EROS-001 or SRC-EROS-002, both explicitly marked `retrieved: false`.
   - All eight evidence excerpts and locators are explicit placeholders.
   - These are not usable evidence and must not be made to pass by changing source retrieval flags or replacing placeholder text with invented excerpts.

3. **NDAA — 2 errors**
   - EVD-NDAA-001 contains placeholder text rather than an inspectable excerpt.
   - SRC-NDAA-001 is marked retrieved but lacks `retrieval_method`.

### Flint atomicity events corrected

The previous two errors for CLM-FLINT-002 and CLM-FLINT-003 arose because the records used `type: verification_event`, while the claim validator specifically requires `type: assessment_event` for `atomicity_verification`.

The records were corrected to `assessment_event` without changing their human actor, approved rationale, target claim, or event identity. The latest run no longer reports either Flint atomicity error. This is a correction to the event type so the existing founder-approved review is recognized; it is not a new review or an independent external review.

### NDAA Section 219 source inspection — important scope warning

The official GovInfo rendition of H.R. 8800 (Engrossed in House) identifies Section 219 as the **United States–Israel Defense Technology Cooperation Initiative**. Its text directs the Secretary of Defense's executive agent to synchronize bilateral defense-technology cooperation and includes facilitating transition from research and development into procurement and acquisition pathways. See the official bill text: https://www.govinfo.gov/content/pkg/BILLS-119hr8800eh/xhtml/BILLS-119hr8800eh.html (Section 219, page text around the section heading and subsections (a)(3)–(4)).

That text is not, by itself, evidence for the full EROS claim that the section migrates assistance from an annually reversible foreign-aid appropriations channel into procurement dependency chains or that reversal costs necessarily escalate. The current EROS evidence records remain placeholders. Do not promote or retain the claim as supported/cross-verified/accepted on the basis of the section heading or the limited procurement-transition clause alone.

### Current merge decision

**NOT READY TO MERGE.** The Flint atomicity errors are closed. The test suite is stronger (73 passing tests) and CI now exposes both validation gates. Remaining blockers are substantive:
- EROS claim state and evidence/provenance need a documented human decision and actual retrieved sources.
- NDAA placeholder evidence and missing retrieval method need source-level remediation.
- No real persisted inquiry/plan JSON records exist in the repository; the new gate correctly fails rather than reporting zero as success.
- The latest full validator run remains at 21 errors.

No PL-307 requirements have been weakened, no placeholder evidence has been promoted, and no claim status has been changed by this remediation.
