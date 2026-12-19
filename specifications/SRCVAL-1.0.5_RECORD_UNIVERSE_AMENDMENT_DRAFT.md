# SRCVAL-1.0.5 — Record-Universe Membership Amendment (Draft)

**Status:** PRE-ADOPTION DRAFT — not adopted, not frozen, not normative.  
**Owner:** SRCVAL.  
**Finding addressed:** F-3 residual / F-12.  
**Predecessor:** PL-LOOM-SRCVAL-1.0.4.  
**Normative authority unchanged:** PL-307 v1.0.  
**Execution contract:** SRCVAL-EXEC-1.0 (unchanged by this semantic clarification).

## 1. Purpose and bounded scope

SRCVAL-1.0.2 §4.4 expressly permits set membership against literal sets or the record universe. SRCVAL-1.0.4 §5.2 expressly defines membership against literal sets and typed collections but does not expressly define the record-universe operand. This omission leaves a conformance ambiguity.

This amendment retains the record-universe membership construct and pins its evaluation semantics. It does not amend PL-307 v1.0, add a G1 rule, change the 14-category SRCVAL-EXEC-1.0 error vocabulary, or change the execution-contract version.

**Lexical dependency — unresolved pending source confirmation:** The supplied predecessor text establishes that the grammar permits membership against the record universe, but does not show the exact lexical production or token spelling for that operand. This draft therefore does not invent a spelling. Before this amendment can become an executable freeze candidate, the exact grammar notation MUST be recovered from the authoritative frozen grammar source (or an authoritative parser/fixture artifact) and reproduced byte-for-byte. If the notation cannot be recovered, the owner must route an explicit grammar-change proposal under SRCVAL-1.0.2 §7(b); it must not be disguised as a clarification.

## 2. Normative semantic clarification for §5.2

Add the following subsection after the existing membership paragraph in SRCVAL-1.0.4 §5.2:

### Record-universe membership

1. The record-universe operand permitted by the frozen SRCVAL-1.0.2 §4.4 grammar remains a valid membership target. This provision retains the existing construct; it does not introduce a new lexical token or alternate spelling.
2. The record universe is the set of canonical record identifiers for all claim, evidence, source, and observation records reachable from the exact immutable `records_head` snapshot bound to the evaluation. It excludes records outside that snapshot and excludes manifest-declared counts, summaries, or other derived outputs.
3. The snapshot MUST be resolved by its exact recorded `records_head` identifier/hash. The universe MUST be constructed once from that resolved snapshot before expression evaluation and MUST remain immutable for the complete evaluation. Implementations MUST NOT substitute a later or earlier snapshot, use a partial universe, or fall back to manifest summaries.
4. Membership compares the candidate identifier with the universe's canonical identifiers using exact, case-sensitive Unicode scalar-value string equality. No normalization, case folding, trimming, coercion, or locale-sensitive comparison is permitted.
5. Explicit null is handled before ordinary cross-type membership restrictions, consistently with §5.1: a null candidate is not equal to any non-null record identifier and therefore produces the Boolean result `false`. This is a defined result, not an evaluation error.
6. A MISSING candidate is an evaluation error with category `MISSING_FIELD`. MISSING MUST NOT be coerced to null or false.
7. A non-null candidate that is not a string is an evaluation error with category `TYPE_MISMATCH`. No numeric, Boolean, or other cross-type coercion is permitted.
8. A well-formed string identifier absent from the resolved record universe produces the Boolean result `false`. An exact identifier present in the universe produces `true`.
9. If the bound `records_head` snapshot cannot be resolved, or the implementation cannot construct the complete record universe from it, evaluation fails closed with `INVALID_COLLECTION`. A partial or substitute universe MUST NOT be used.
10. The error's `expression_location` MUST follow §5.5: the zero-based Unicode-scalar offset of the first character of the offending candidate field path or token. Implementations MUST NOT report parser-internal or AST-dependent locations.

The existing §5.1 null-equality precedence is controlling. The existing §5.5 closed error vocabulary and standardized error-result format remain unchanged.

## 3. Determinism and conformance

Add the following sentence to the determinism paragraph in §5.5:

> For record-universe membership, the resolved universe is derived solely from the exact `records_head` snapshot in the determinism tuple; its canonical identifiers are compared in exact identifier form, and the universe is immutable for that evaluation.

The existing determinism tuple remains unchanged:
- execution-contract version;
- grammar version;
- records_head snapshot identifier/hash;
- rule version; and
- exact expression bytes.

This amendment does not claim cross-implementation conformance. That requires two independently implemented engines to execute the same AT-25 corpus against the same immutable snapshots and produce byte-identical outputs and standardized errors.

## 4. AT-25 fixture additions

The following fixture definitions are required. They are semantic test cases, not yet executable fixture records: the exact expression bytes and offsets remain blocked on recovery of the frozen grammar's record-universe operand spelling. No placeholder expression may be accepted as a passing fixture.

| Fixture | Scenario | Expected result |
|---|---|---|
| AT-25-E13 | Exact string identifier exists in the record universe at the bound snapshot. | `true` |
| AT-25-E14 | Well-formed string identifier does not exist in the record universe. | `false` |
| AT-25-E15 | Candidate differs from an existing identifier only by case. | `false` |
| AT-25-E16 | Candidate is explicit null. | `false` under §5.1 null-equality precedence |
| AT-25-E17 | Candidate field is absent (MISSING). | `MISSING_FIELD` |
| AT-25-E18 | Candidate is a non-null, non-string value. | `TYPE_MISMATCH` |
| AT-25-E19 | Exact records_head cannot be resolved or a complete universe cannot be constructed. | `INVALID_COLLECTION`; no fallback |
| AT-25-E20 | Same expression and candidate evaluated against two immutable snapshots, where the identifier is absent in the first and present in the second. | `false` against snapshot A; `true` against snapshot B |

Each executable fixture MUST record:
- fixture identifier and fixture-corpus version;
- exact records_head identifier/hash;
- exact expression bytes (not a paraphrase);
- grammar version and execution-contract version;
- candidate field path and candidate type/value or MISSING state;
- expected Boolean result or standardized error category;
- expected expression_location for every error case; and
- the minimal snapshot records necessary to establish the expected universe.

AT-25-E13 through E20 MUST be registered in the normative AT-25 corpus only after the exact grammar notation is confirmed and each expression and expected offset is byte-checked. Until then they remain pending fixture specifications.

## 5. Change-control disposition

This amendment is a pre-adoption correction to the SRCVAL-1.0.4 freeze candidate. It retains a construct expressly permitted by SRCVAL-1.0.2 §4.4 and pins its semantics. It does not silently remove or rename the construct.

The exact grammar notation is not reproduced in the available source text. The owner MUST resolve that lexical dependency before declaring the grammar unchanged. If the recovered authoritative grammar shows that implementing the clarification requires a new or altered production, that is a grammar change and MUST be routed under SRCVAL-1.0.2 §7(b), with the required versioning and re-approval consequences. No implementation may independently choose a spelling.

## 6. Closure record

| Closure layer | Current status | Evidence required |
|---|---|---|
| Semantic disposition of F-3 residual / F-12 | **Drafted; pending owner review** | Approval of the record-universe definition and null/MISSING/type semantics in this amendment |
| Lexical grammar confirmation | **OPEN — blocking** | Authoritative frozen grammar production or parser/fixture artifact establishing exact operand notation |
| Executable AT-25 registration | **OPEN — blocked by lexical confirmation** | E13–E20 with exact expression bytes, snapshot fixtures, expected results, and expression offsets |
| Regression-vector conformance | **NOT RUN** | One implementation passes every retained AT-25 vector, including E13–E20 |
| Cross-implementation conformance | **NOT RUN** | Two independent engines pass the same AT-25 corpus against identical snapshots with byte-identical outputs |
| Adoption/freeze | **NOT AUTHORIZED** | Human adoption of the complete publication package |

**No finding is marked fully closed by this draft.** F-12 remains open until the lexical dependency is resolved, the amendment is adopted through the controlled process, and the required fixture/conformance evidence is retained. Regression-vector and cross-implementation results must be reported separately.
