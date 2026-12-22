# SRCVAL-EXEC-1.0 — External Blind Implementation Packet

**Status:** Prepared for owner review; not an engagement, approval, or conformance result.
**Purpose:** Enable a separately engaged implementer to build and test a genuinely independent selection-expression engine without access to either existing implementation.

## 1. Independence objective

This packet defines the materials and procedure for an external implementer. The implementer must create a fresh implementation from the grammar and vector inputs only. The existing Python and JavaScript engines, their source code, internal tests, and the cross-check harness must not be supplied or consulted during implementation.

A passing result would establish independent implementation agreement over the supplied finite corpus. It would not by itself establish normative adoption, exhaustive grammar correctness, historical AT-25 recovery, or production fitness.

## 2. Authorized input package

Provide the implementer only these materials, frozen at one recorded commit:

1. `specifications/SRCVAL-EXEC-1.0_BOUNDED_GRAMMAR_IMPLEMENTATION_PROFILE.md` — grammar and semantics under review.
2. `tests/fixtures/at25/AT-25-E01-E12_owner_authorized_reconstruction.json` — newly authored, owner-authorized vectors; not historical fixtures.
3. `tests/fixtures/at25/AT-25-E13_record_universe_membership_rejected.yaml` — newly authored negative vector; not historical Flint syntax.
4. This packet.

Record the exact commit SHA and SHA-256 for each delivered file in the engagement record. Do not provide the implementer with `loom_validator/selection_expression.py`, `conformance/selection_expression_independent.mjs`, `scripts/selection_expression_python_oracle.py`, `scripts/run_selection_expression_crosscheck.mjs`, or either implementation's tests.

The implementer should work in a separate repository or isolated workspace. Do not grant access to the project repository if that would expose the excluded implementation materials.

## 3. Required implementation boundary

The implementer must independently implement:
- lexical analysis and token locations;
- parsing according to the supplied EBNF and precedence rules;
- operand and field-path resolution;
- membership and quantifier semantics;
- strict evaluation order;
- standardized error categories and exact expression locations.

No dynamic evaluation facility (including Python `eval` or equivalent) may be used. The implementation language and runtime must be declared. Any interpretation choice not settled by the profile must be documented rather than silently inferred.

## 4. Required deliverables

The implementer must return:

1. Complete source code for the implementation.
2. A clean-room execution harness that reads the supplied fixtures and emits machine-readable outcomes.
3. A test report mapping every vector/check to its actual result or error category and expression location.
4. A statement identifying the exact input-file hashes and commit/package identifier.
5. A short implementation note identifying ambiguous provisions, deviations, unsupported cases, and any additional tests.
6. A declaration of independence: who implemented it, when, whether they had access to either existing engine or its source, and whether generative AI or other code-generation assistance was used.

The project should retain the implementation source, test harness, raw output, and review record as evidence. A summary assertion that tests passed is insufficient.

## 5. Acceptance procedure

The reviewer will:

1. Verify the implementer's input hashes against the frozen packet.
2. Inspect the implementation for prohibited access to, copying from, or invocation of the existing engines.
3. Run the supplied fixtures in the clean-room harness.
4. Compare each result against the declared fixture expectation and the existing two-engine results.
5. Check exact standardized error categories and zero-based Unicode-scalar expression locations, including E13 = `INVALID_MEMBERSHIP_TARGET@19`.
6. Record any mismatch as a conformance failure or an unresolved profile ambiguity; do not edit expected results merely to obtain a pass.
7. Re-run the harness from a clean environment and preserve the command, runtime versions, logs, and output hashes.

Acceptance requires exact agreement for all supplied checks, no unexplained deviations, and a reviewable implementation. A mismatch must be triaged before any conformance claim is made.

## 6. Independence and evidence labels

Use these labels precisely:

- **Implementation diversity:** two implementations exist, but their authorship or development context is shared.
- **External independent implementation:** a separately engaged implementer produced an implementation without access to the existing engines.
- **External conformance passed:** the external implementation passed the frozen corpus under the acceptance procedure.
- **Normative conformance:** not established by this packet. It requires an adopted execution contract and a corpus governed by that contract.

Do not call the current Python/JavaScript pair an external independent implementation. Their existing result is implementation diversity only.

## 7. Known limitations to disclose to the implementer

The current profile is a review draft. It does not settle every portability detail. In particular:
- non-ASCII whitespace behavior should be made explicit before claiming cross-language lexical portability;
- the current JavaScript implementation is guarded to safe integers for JSON-number interchange, while the profile declares signed 64-bit integers; a canonical representation for values outside JavaScript's safe-integer range is not yet specified;
- the E01–E12 corpus is newly authored and owner-authorized, not recovered historical AT-25 material;
- E13's `record_universe` spelling is a newly selected test sentinel, not recovered historical Flint syntax.

The implementer should report these limitations and any consequences. They must not unilaterally revise the profile or fixture expectations.

## 8. Authorization boundary

This packet prepares a process only. It does not engage or appoint an auditor, authorize payment, assert that an external implementer exists, adopt SRCVAL-1.0.5, assign a new normative grammar version, freeze the profile, or authorize merge of PR #25.
