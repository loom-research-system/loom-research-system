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
