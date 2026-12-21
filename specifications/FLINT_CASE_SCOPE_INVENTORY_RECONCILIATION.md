# Flint Case-Scope Inventory Reconciliation

**Record type:** Repository evidence and reconciliation note  
**Status:** Finding recorded; historical reconstruction unresolved  
**Repository:** `loom-research-system/loom-research-system`  
**Branch inspected:** `fix/research-intake-validation`  
**Inspected commit:** `e8102ca5c6103138bd1b566dee102a1f777d89cb`  
**Related review:** PR #25  
**Related requirements:** Manifest v1.0.1 §5; SRCVAL-1.0.2 §4.4 and §7; SRCVAL-1.0.4 §5.2; SRCVAL findings F-3 and F-12

## 1. Purpose

This note records the result of inspecting the repository branch and commit identified above for the Flint case-scope inventory required by Manifest v1.0.1 §5. It is an evidence-bound reconciliation record. It does not reconstruct, replace, or claim to recover a historical inventory.

## 2. Manifest requirement

Manifest v1.0.1 §5 requires a case-scope inventory to identify the records and claims in scope and to preserve reproducible selection rules. In particular, the inventory is expected to carry:

- a recorded `records_head`;
- `scope_definition.selection_expression`;
- `claim_association_rule.selection_expression`; and
- the associated rule identity/version and generation information required by the Manifest.

The two selection expressions must be reproducible against the recorded record snapshot. G1-INV-01 is required to re-execute the expressions and reject divergence.

Manifest v1.0.1 does not itself define the expression grammar or settle the operand and membership semantics. Those matters remain within SRCVAL's execution contract.

## 3. Inspection scope and findings

The following repository locations were inspected at the stated branch commit:

- `artifacts/flint/`, including the publication-bundle material;
- `artifacts/REQ-006_v2.1_Flint_Water_Crisis_Fully_Audited.md`;
- `scripts/validate_flint_artifacts.py`;
- `specifications/MANIFEST.yaml`;
- `specifications/PR-25_RECONCILIATION_AND_FLINT_VERTICAL_SLICE.md`; and
- the `public/cases/` tree.

The recursive tree inspection found no Flint case-scope inventory containing the Manifest §5 inventory structure. In particular, no file was found in the inspected tree that records the required `records_head` together with both selection-expression fields. No separately stored AT-25 fixture or parser fixture containing the exact historical Flint expressions was identified in that tree.

The branch does contain machine-readable Flint claim, source, evidence, and event records. It also contains historical publication-bundle material and a Flint artifact validator. These are not, by themselves, a substitute for the Manifest case-scope inventory.

The inspected `scripts/validate_flint_artifacts.py` validates artifact-level properties, including YAML/schema validity and record references. The inspected implementation does not re-execute Manifest §5 scope and claim-association expressions against a recorded `records_head`. Therefore, its successful execution, if any, would not establish Manifest §5 inventory reproducibility.

The historical `artifacts/flint/PUBLICATION_BUNDLE.md` identifies itself as historical/superseded and cautions that an earlier validation result is not evidence that the current repository/case passes the current PL-307 validation requirements. It must not be treated as a current Manifest-compliant inventory or current validation receipt.

## 4. Evidence boundary

This finding is limited to the repository tree and files inspected at commit `e8102ca5c6103138bd1b566dee102a1f777d89cb` on `fix/research-intake-validation`.

It does **not** establish that the inventory never existed, that it is absent from every branch or external archive, or that no historical expression exists outside the inspected repository state. It establishes only that the required inventory and exact historical expression bytes were not located in the inspected branch tree.

No historical expression has been inferred from the current claim records, publication bundle, or validator. No replacement inventory has been fabricated.

## 5. SRCVAL F-3 / F-12 consequence

SRCVAL-1.0.2 §4.4 expressly permits membership against a literal set or the record universe. SRCVAL-1.0.4 §5.2 describes membership against literal sets or typed collections but does not explicitly define record-universe membership.

The repository inspection did not identify an actual Flint expression or fixture demonstrating use of record-universe membership. Consequently, the inspection supplies no concrete legacy expression whose behavior can be preserved or used to validate a retained record-universe membership operator.

The pre-adoption removal disposition in `SRCVAL-1.0.5_RECORD_UNIVERSE_AMENDMENT_DRAFT.md` therefore remains a proposed correction, not an adopted rule. This note does not close F-3 or F-12 and does not authorize adoption of the amendment.

## 6. Required follow-up

1. Search any authoritative parser/fixture corpus, project export, or archived branch not represented in the inspected tree for the original Flint inventory and exact expression bytes.
2. If found, preserve the original bytes and provenance; do not rewrite or normalize the expressions before recording them. Reconcile their operands and semantics against SRCVAL-1.0.2 and SRCVAL-1.0.4.
3. If no authoritative historical expression can be recovered, record that result explicitly in the relevant change-control record. Create any new negative grammar fixture as a controlled test with a newly authored expression, clearly labelled as new—not as a recovered legacy expression.
4. If a Manifest-compliant Flint inventory is newly generated, bind it to an identified records snapshot and record its generation method and rule versions. Label it as a new inventory; do not represent it as historical reconstruction.
5. Implement and test G1-INV-01 re-execution against the recorded snapshot before claiming Manifest §5 conformance.
6. Keep F-3/F-12 open until the grammar disposition, fixture requirement, implementation behavior, and required review/adoption steps are completed.

## 7. Disposition

| Item | Disposition |
|---|---|
| Manifest §5 inventory located in inspected branch tree | Not located |
| Exact historical Flint selection expressions recovered | No |
| Flint artifact records located | Yes; they do not replace the inventory |
| Current Flint validator shown to re-execute Manifest expressions | No |
| Historical use of record-universe membership established | No |
| Proposed SRCVAL removal disposition adopted | No |
| F-3 / F-12 closed | No |
| Historical reconstruction possible from inspected branch alone | No |

**Conclusion:** The inspected branch does not provide the evidence needed to reconstruct the historical Flint case-scope inventory or validate the historical selection expressions. The correct repository state is to preserve this absence as an explicit finding, keep the related SRCVAL findings open, and distinguish any future newly generated inventory or fixture from historical evidence.


## 8. Expanded search of Library materials, archives, and repository history

A follow-up search was conducted after this note was first committed. It expanded beyond the PR #25 head tree to the available Project Loom Library materials, the retained SRCVAL correction-package archive, active repository branches, and selected historical repository commits.

### 8.1 Normative and review documents located

The Library contains the authoritative SRCVAL-1.0.2 PDF. Its §4.4 expressly permits set membership against literal sets or the record universe and states that a grammar or field-surface change is breaking under §7(b). The provision establishes the historical permission but does not specify an executable token spelling, candidate representation, or concrete expression.

The Library also contains SRCVAL-1.0.4 and the RECON-1.1 actual-text review. SRCVAL-1.0.4 describes AT-25-E01 through E12 at scenario level and defines the standardized error vocabulary, including INVALID_MEMBERSHIP_TARGET. Those descriptions are not a stored executable fixture corpus: the inspected material does not provide a concrete record-universe membership expression, exact expression bytes, or a Flint-specific expression. The review document restates F-12 and the under-specification; it does not supply the missing expression.

The retained `Project-Loom-SRCVAL-1.0.3-Correction-Package.zip` was materialized and inspected. It contains only `PL-LOOM-SRCVAL-1.0.3.docx` and `PL-LOOM-CCREV-1.0.2.docx`; it contains no parser source, executable AT-25 fixture corpus, or Flint inventory. The `Project_Loom_Case_Study_Recovery.zip` contains case-study Markdown and a recovery manifest, not SRCVAL parser/fixture materials or the Manifest §5 Flint inventory.

### 8.2 Repository branches and historical commits inspected

Recursive repository trees were inspected for the active branches available at the time of search: `main`, `fix/research-intake-validation`, `loom-research-system-patch-1`, `ontology/operationalization-v0-4`, and the two Dependabot branches. None contains a selection-expression parser, an executable AT-25 corpus, or a Manifest §5 Flint case-scope inventory. The PR #25 head contains the Flint artifact validator and ordinary repository tests, but no selection-expression implementation.

Historical repository trees were also inspected at these commits:

- `0331505322d0cff5860805e4b2e8221bfa23691c` — initial import of extracted Loom artifacts, schemas, validator, and case studies. It contains older generic adversarial YAML fixtures and validator modules, but no selection-expression parser, AT-25 corpus, or Flint inventory.
- `742aad372fd8608c0cacd15e676eaa75dba23787` — Phase 1–3 memorialization of schemas, validator, fixtures, errata, and Manifest. Its test fixtures are the general claim/source/evidence/event adversarial fixtures; no AT-25 selection-expression corpus or Flint inventory is present.
- `2cbe7b370e0331fcd3e0787a0893f8605f6ae54c` — Phase 6 commit describing the first real Flint artifact validation. The tree contains individual Flint claim, evidence, event, and source YAML records, but no Manifest §5 case-scope inventory or selection-expression implementation.

The inspected historical `specifications/MANIFEST.yaml` at the initial import commit is a short predecessor artifact and does not contain the v1.0.1 §5 inventory object. The historical Flint artifact commit therefore does not establish that a Manifest-compliant inventory ever existed in that repository state.

### 8.3 Search conclusion

No authoritative parser implementation, executable AT-25 fixture corpus, original Flint selection expression, or historical Manifest §5 Flint inventory was recovered from the searched Library materials, retained correction archives, active branches, or inspected historical commits.

This is a bounded negative finding, not proof that no external or unindexed project export exists. If another source is later supplied or found, its provenance and exact bytes must be checked before changing this conclusion.

## 9. Controlled new negative fixture

Because the search did not recover historical expression bytes, a new controlled negative grammar vector has been added at:

`tests/fixtures/at25/AT-25-E13_record_universe_membership_rejected.yaml`

The vector uses the newly selected test-only sentinel target `record_universe` and the exact UTF-8 expression:

`"CLM-FLINT-001" in record_universe`

The rejected target begins at zero-based Unicode-scalar offset 19. The expected result under the proposed corrected grammar is `INVALID_MEMBERSHIP_TARGET` with `expression_location: 19`. The vector binds to the immutable repository snapshot `e8102ca5c6103138bd1b566dee102a1f777d89cb`.

This vector is explicitly new and is not a recovered legacy expression, a claim that Flint used record-universe membership, or a demonstration that an implementation currently rejects it. No selection-expression parser was found in the inspected repository branches, so parser execution, regression-vector conformance, cross-implementation conformance, and G1-INV-01 operational demonstration remain NOT RUN.

The SRCVAL-1.0.5 draft has been updated to point to this new vector and to distinguish the newly authored sentinel spelling from any historical syntax. The amendment remains a pre-adoption draft and F-3/F-12 remain open pending implementation, conformance, and human approval.


## 10. Reference parser implementation and E13 execution

A bounded Python reference parser/evaluator has now been added in `loom_validator/selection_expression.py`, with its proposed EBNF and semantic profile in `specifications/SRCVAL-EXEC-1.0_BOUNDED_GRAMMAR_IMPLEMENTATION_PROFILE.md`. The implementation uses an explicit tokenizer, recursive-descent parser, typed evaluator, immutable input mapping, and no Python `eval` or `exec`. It enforces the closed SRCVAL-EXEC-1.0 error-category vocabulary and reports zero-based Unicode-scalar offsets.

The newly authored E13 expression was run through the registered test runner. Result: `INVALID_MEMBERSHIP_TARGET` at offset `19`, as expected. The local reference suite passed 16 tests. The E13 result is one-engine regression evidence only; no second independent implementation is present, so cross-implementation conformance remains NOT RUN. The complete AT-25 E01–E12 executable corpus is not present in the repository, so full AT-25 regression conformance is not claimed. G1-INV-01 operational demonstration remains not established.

This implementation does not alter the historical evidence finding: the sentinel `record_universe` and E13 expression are newly authored, not recovered Flint syntax. F-3/F-12 remain open pending grammar-version assignment, owner review, complete corpus coverage, cross-engine conformance, and human approval. The amendment remains PRE-ADOPTION DRAFT.


### 10.1 Repository CI result

The Research Pipeline Tests workflow was run against the updated PR head (run #62, commit `1b72ed7c40d505e47f16367235221665573e9d58`):

- Repository unit-test step: **PASS**.
- AT-25-E13 runner: **PASS**.
- Complete research repository validator: **PASS**.
- Persisted inquiry/plan record validation: **FAIL**, because the repository tree contains no JSON records under either `research/inquiries/` or `research/plans/`; the validator is intentionally non-vacuous and refuses an empty-record pass.
- Overall workflow: **FAIL** solely at the persisted inquiry/plan record gate.

This unrelated persisted-record gate was not bypassed and no placeholder inquiry or plan was fabricated. The selection-expression implementation and E13 checks passed in CI. The full AT-25 E01–E12 corpus and a second independent engine remain unavailable, so neither complete AT-25 regression conformance nor cross-implementation conformance is claimed.

Workflow run: https://github.com/loom-research-system/loom-research-system/actions/runs/50758055891
