# SRCVAL-1.0.5 — Record-Universe Membership Amendment (Draft)

**Status:** PRE-ADOPTION DRAFT — not adopted, not frozen, not normative.  
**Owner:** SRCVAL.  
**Finding addressed:** F-3 residual / F-12.  
**Predecessor:** PL-LOOM-SRCVAL-1.0.4.  
**Normative authority unchanged:** PL-307 v1.0.  
**Proposed execution contract:** SRCVAL-EXEC-1.0, subject to owner confirmation that the pre-adoption grammar correction does not require a new execution-contract version.

## 1. Purpose and bounded scope

SRCVAL-1.0.2 §4.4 expressly permits set membership against literal sets or the record universe. SRCVAL-1.0.4 §5.2, however, permits membership only against a literal set or a typed collection. The 1.0.4 contract does not define the record-universe operand's candidate type, membership identity, or canonical evaluation behavior. The review register F-12 expressly requires one of two dispositions: retain and define the construct, or remove it as a documented pre-adoption breaking-change correction.

**Disposition selected in this draft: remove record-universe membership from the SRCVAL-EXEC-1.0 permitted expression surface before adoption.**

This is the more defensible pre-adoption correction because the available normative text does not define what is tested for membership (a record object, a record identifier, or another representation), nor does it provide an executable lexical production or fixture from which that behavior can be recovered. Defining these semantics now would add behavior not established by the frozen predecessor. The existing contract already provides typed-collection membership, which remains available without narrowing its declared scope.

This is a deliberate correction to the previously frozen grammar, not a claim that the construct was never permitted. Because SRCVAL-1.0.4 is still an unadopted freeze candidate, this correction is governed by the explicit pre-adoption corrections paragraph of SRCVAL-1.0.2 §7. It is an erratum to the candidate, not a breaking change under §7(b). The §7(b) major-version and full re-approval rule would apply if the same grammar removal were made after adoption. The document owner MUST assign and record the resulting grammar-version identifier in the controlled document before adoption. The execution-contract version remains SRCVAL-EXEC-1.0 only if the change is confined to the pre-adoption grammar correction and does not alter any of its defined value or error semantics; otherwise the owner must route a new execution-contract version. This draft does not authorize adoption.

## 2. Normative replacement text for §5.2

Replace the membership paragraph in SRCVAL-1.0.4 §5.2 with:

> Membership is permitted only against a literal set or a typed collection. A bare string is not a collection for membership. Literal sets MUST contain one non-null declared type, may additionally contain the null literal only when the set is explicitly nullable, and MUST NOT contain duplicate members. Null membership uses the null equality rules in §5.1. Membership against the record universe is not a permitted expression construct in the corrected grammar. An attempted record-universe membership target MUST fail closed with INVALID_MEMBERSHIP_TARGET and the deterministic §5.5 expression_location at the first character of the rejected target token or field path. Implementations MUST NOT silently reinterpret the record universe as a typed collection, infer candidate identity, or substitute a manifest summary.

No new error category is introduced. The existing 14-category closed vocabulary and §5.5 expression-location convention remain unchanged. The existing §5.1 null-equality precedence and §5.2 nullable literal-set behavior remain unchanged.

## 3. Grammar and determinism

The grammar correction removes record-universe membership from the permitted expression surface. The complete bounded implementation profile, including EBNF, tokenization, operand forms, precedence, type/null semantics, quantifier rules, evaluation order, and location rules, is recorded in `SRCVAL-EXEC-1.0_BOUNDED_GRAMMAR_IMPLEMENTATION_PROFILE.md`. The profile is an implementation proposal subordinate to this pre-adoption draft; it does not assign the corrected grammar-version identifier or authorize adoption. The reference parser is implemented as a separate module at `loom_validator/selection_expression.py` without dynamic evaluation. The profile's newly explicit grammar productions are subject to SRCVAL owner review before normative incorporation.

The document-control section of the adoption candidate MUST identify:
- the predecessor grammar version;
- the corrected grammar version assigned for this pre-adoption grammar correction;
- the exact grammar change (record-universe membership removed; literal-set and typed-collection membership retained); and
- the reason: the predecessor did not define an executable operand representation or membership identity, and the 1.0.4 execution contract did not define the construct.

The determinism tuple remains the tuple defined in SRCVAL-1.0.4 §5.5, including the corrected grammar-version identifier and exact expression bytes.

## 4. AT-25 fixture disposition

The existing AT-25 fixtures E01–E12 remain unchanged. In particular:
- E08 continues to cover null equality, inequality, ordered comparison, and nullable-set membership under §§5.1–5.2.
- E11 continues to cover bare-string membership rejection and duplicate/mixed-type literal-set rejection.
- E12 continues to cover standardized error output and expression location.

Add one required negative fixture. The authoritative-source search did not recover an executable historical Flint expression or a parser/fixture implementation. A controlled **new** test spelling is therefore recorded without representing it as historical syntax:

| Fixture | Exact expression | Rejected target | Expected result |
|---|---|---|---|
| AT-25-E13 | `"CLM-FLINT-001" in record_universe` | Newly selected test-only sentinel identifier `record_universe`; target begins at zero-based Unicode-scalar offset 19. | Fail closed with INVALID_MEMBERSHIP_TARGET and expression_location 19. |

The byte-for-byte UTF-8 expression and test vector are stored at `tests/fixtures/at25/AT-25-E13_record_universe_membership_rejected.yaml`. The sentinel spelling `record_universe` is newly selected for this controlled negative vector only. It is not claimed to be the lexical spelling used by the predecessor grammar or any historical Flint expression. The vector binds to the immutable snapshot `e8102ca5c6103138bd1b566dee102a1f777d89cb`.

E13 has been executed against the reference parser. The observed standardized result is `{"execution_contract_version":"SRCVAL-EXEC-1.0","error_category":"INVALID_MEMBERSHIP_TARGET","expression_location":19}`. This establishes one-engine regression-vector conformance for E13 only; it does not recover the historical expression, prove that Flint used the construct, establish conformance for the full E01–E12 corpus, or demonstrate G1-INV-01 operation. Cross-implementation conformance remains NOT RUN because no second independent engine is present. AT-25-E14–E20 from the superseded draft are withdrawn; they tested an unadopted semantic design and MUST NOT be registered.

## 5. Change register and migration

Add the following entry to the SRCVAL change register:

| Register item | Prior condition | Correction | Status |
|---|---|---|---|
| F-12 / SRCVAL-1.0.5 (P1) | SRCVAL-1.0.2 §4.4 expressly listed membership against the record universe; SRCVAL-1.0.4 §5.2 did not define its execution semantics. | Remove record-universe membership from the corrected pre-adoption grammar; retain literal-set and typed-collection membership; reject the removed target with the existing `INVALID_MEMBERSHIP_TARGET` category; add AT-25-E13 as a newly authored controlled negative vector; do not represent it as legacy syntax. | Draft correction; not adopted; E13 passes one-engine regression; full AT-25 and cross-engine conformance remain open. |

## 6. Change-control and migration

This is a pre-adoption grammar correction governed by SRCVAL-1.0.2 §7's pre-adoption corrections paragraph and selected as a disposition route by the F-12 review finding. It is an erratum to an unadopted candidate, not a §7(b) breaking change. If adopted text later required the same removal, §7(b)'s major-version and full re-approval requirements would apply. It does not retroactively alter an adopted SRCVAL contract, because SRCVAL-1.0.4 remains an unadopted freeze candidate. The correction MUST be visible in the change register and document-control history; no historical source text or prior fixture record may be silently rewritten.

Before adoption:
1. Assign the corrected grammar-version identifier.
2. Preserve the search record establishing that no authoritative historical expression or parser/fixture implementation was recovered in the inspected sources.
3. Retain the newly authored AT-25-E13 vector as a new controlled negative test, not as historical evidence.
4. Preserve the E13 one-engine result; run the complete AT-25 corpus when E01–E12 executable vectors are available; obtain an independent second implementation for cross-engine conformance.
5. Regenerate any affected fixture vectors and record the supersession relationship.
6. Confirm that no implementation or document still treats record-universe membership as permitted.
7. Obtain human approval of the complete corrected package.

No implementation test, regression-vector pass, cross-implementation pass, or adoption is implied by this amendment.

## 7. Closure record

| Closure layer | Current status | Evidence required |
|---|---|---|
| F-12 disposition choice | **Selected in draft: remove record-universe membership** | Human approval of the pre-adoption grammar correction under §7 |
| Corrected grammar-version identifier | **OPEN — owner assignment required** | Version identifier recorded in document control and change register |
| Historical legacy syntax | **NOT RECOVERED in inspected sources** | Any later recovery must be independently preserved and reconciled; the present E13 is not historical syntax |
| AT-25-E13 controlled negative vector | **PASS — one reference implementation** | Retain exact standardized result and CI evidence; no historical syntax claim |
| Regression-vector conformance | **PARTIAL — E13 only** | Execute all retained AT-25 E01–E13 vectors; E01–E12 executable corpus is not present in this repository |
| Cross-implementation conformance | **NOT RUN** | Two independent engines pass the same AT-25 corpus against identical snapshots with byte-identical outputs |
| Adoption/freeze | **NOT AUTHORIZED** | Human adoption of the complete publication package |

**F-12 has a proposed disposition, not closure.** The semantic choice is now explicit: remove the under-specified construct through a documented pre-adoption breaking grammar correction. The corrected grammar-version identifier, owner review of the implementation profile, full E01–E13 regression corpus, independent second engine, and human adoption remain outstanding. E13 alone passes against the Python reference implementation. Regression-vector and cross-implementation results must be reported separately.
