# SRCVAL-EXEC-1.0 — Independent Implementation and Cross-Engine Conformance

**Status:** Two-engine conformance passed on CI run #94 (commit `197d49ace30c1ac2099e0b6258ce846e9a0e41af`)  
**Reference implementation:** Python, `loom_validator/selection_expression.py`  
**Second implementation:** JavaScript, `conformance/selection_expression_independent.mjs`  
**Shared vectors:** Owner-authorized E01–E12 reconstruction suite; E13 remains a separate negative vector.

## 1. Purpose

A second executable implementation is being used to test whether the bounded expression profile can be implemented outside the Python reference engine and whether both implementations produce the same result or standardized error for the same input.

The JavaScript engine has its own code-point lexer, recursive-descent parser, syntax-node representation, field resolver, comparator, and evaluator. It does not import or invoke the Python parser. The cross-check runner invokes both engines independently against the same E01–E12 fixture and compares each outcome, including error category and expression location.

## 2. Execution

Run:

```sh
node scripts/run_selection_expression_crosscheck.mjs
```

CI run #94 passed: 12 reconstructed vectors plus E13, 47 checks. All Boolean results, standardized error categories, and expression locations matched. E13 matched exactly at `INVALID_MEMBERSHIP_TARGET@19`.

The runner obtains Python outcomes from `scripts/selection_expression_python_oracle.py`, evaluates the same checks using the JavaScript engine, and requires exact agreement for:
- Boolean result; or
- standardized error category and zero-based Unicode-scalar expression location.

It also checks each outcome against the fixture's declared expected result or error category. This makes the test a three-way comparison: fixture expectation, Python reference engine, and JavaScript second engine.

The research-pipeline GitHub Actions workflow installs Node.js 22 and runs this cross-check after the Python unit suite.

## 3. Independence boundary

The JavaScript implementation is a separate codebase and runtime path. It does not call the Python implementation to parse or evaluate expressions. However, both implementations and the cross-check harness were prepared within the same project work session using the same implementation profile and vector suite. This is **implementation diversity**, not independent third-party authorship, independent review, or an external certification.

A stronger independence claim requires a separate implementer who receives the approved grammar/profile and vectors, implements without copying either codebase, and submits an independently reviewable result.

## 4. Conformance status

The CI cross-check passed on commit `197d49ace30c1ac2099e0b6258ce846e9a0e41af`. This establishes agreement between these two implementations on the current owner-authorized E01–E12 corpus and E13 only. It does not establish historical AT-25 E01–E12 recovery, exhaustive grammar coverage, normative adoption, or production fitness.

The E01–E12 suite is newly authored and owner-authorized, not historical. E13 remains a separate controlled negative test for the rejected `record_universe` membership target.

## 5. Known scope limits

- The vector suite is finite and does not exhaust every malformed lexical sequence, Unicode boundary, deeply nested parenthesis pattern, or data-shape edge case.
- The profile's treatment of non-ASCII whitespace should be clarified before claiming exact lexical portability; the current implementations use their host-language whitespace predicates.
- JavaScript JSON snapshots represent integer values as Number unless callers supply BigInt; exact integer conversion is guarded to safe integers. Current fixture data stays within JavaScript's exact integer range. Full signed-64-bit snapshot interchange needs a canonical JSON representation for large integers before claiming cross-runtime parity for all possible snapshots.
- Cross-engine agreement does not prove the profile itself is normatively complete or correct.

