# AT-25 E01–E12 — Owner-Authorized Reconstruction Record

**Record status:** Authored and authorized for use as a new regression suite  
**Authorization date:** 2026-12-21  
**Authority:** Project owner  
**Suite:** `tests/fixtures/at25/AT-25-E01-E12_owner_authorized_reconstruction.json`  
**Reference engine:** `loom_validator/selection_expression.py`

## 1. Authorization and limits

The project owner expressly instructed: “reconstruct E01–E12 as explicitly new, owner-approved vectors”.

This is authorization to author and use replacement executable vectors E01–E12. It is **not** evidence that the historical E01–E12 expressions, snapshots, or expected outputs have been recovered. The earlier scenario-level references to AT-25-E01–E12 remain historical references; this record does not overwrite, reinterpret, or claim to reproduce their missing executable content.

The new suite was authored against the bounded grammar implementation profile currently in the repository. It is suitable for regression testing that implementation profile. It is not, by itself, normative adoption of SRCVAL-1.0.5, assignment of the corrected grammar-version identifier, approval to freeze or publish the grammar, proof of historical Flint inventory semantics, or proof that G1-INV-01 has operated against a recorded historical snapshot.

## 2. Vector coverage

| Vector | New authored coverage | Principal expected behavior |
|---|---|---|
| E01 | Nested field paths; scalar equality | Resolve paths; return true/false without coercion |
| E02 | JSON string decoding; exact string comparison | Decode escaped newline; preserve case-sensitive exact comparison |
| E03 | Signed integer literals; ordered comparison | Evaluate negative and large safe-integer values |
| E04 | Boolean predicates; unary `not` | Require Boolean operands |
| E05 | Boolean precedence; left associativity | `not` before `and` before `or`; left-to-right association |
| E06 | Parentheses; grouped predicates | Parentheses override precedence |
| E07 | Literal sets; nullable sets; typed arrays | Enforce membership target and element typing |
| E08 | `every` quantifier | Evaluate all records; empty collection identity is true |
| E09 | `exists` quantifier; item-only scope | Empty collection identity is false; root context is not visible inside predicate |
| E10 | Null and missing distinction | Missing is an error; null equality is explicit; ordered null comparison fails |
| E11 | Type strictness; invalid membership targets | Reject type mismatch, string-as-collection, mixed-type arrays, and structured equality |
| E12 | Strict evaluation; malformed syntax; nested quantifiers | Evaluate both Boolean operands; reject malformed tokens and nested quantifiers |

E13 remains a separate controlled negative vector for the newly selected `record_universe` sentinel and its exact `INVALID_MEMBERSHIP_TARGET` location. It is not represented as a historical expression.

## 3. Execution and acceptance

The JSON fixture is loaded by `SelectionExpressionContractTests.test_owner_authorized_at25_e01_e12_reconstruction_vectors`. Every check must produce its declared Boolean result or exact standardized error category. The ordinary unit-test workflow executes this test alongside the rest of the parser regression suite.

A passing Python test run establishes only that the Python reference engine matches these newly authored checks. It does not establish:
- recovery or reproduction of the historical AT-25 E01–E12 executable corpus;
- conformance to a final adopted execution contract not yet approved;
- independent cross-implementation conformance;
- historical Flint inventory reproducibility; or
- operational proof of G1-INV-01.

## 4. Provenance and change control

- Historical corpus recovery status: **not recovered in inspected sources**.
- Replacement vector authorship: **newly authored**.
- Project-owner authorization for reconstruction: **given in the 2026-12-21 conversation instruction**.
- Corrected grammar-version assignment: **open**.
- Final normative adoption/freeze: **not authorized by this record**.
- Independent second implementation: **not present; cross-implementation conformance not run**.

If original E01–E12 source material is recovered later, preserve it as a separate historical artifact, compare it against this replacement suite, and record any supersession or divergence explicitly. Do not silently rewrite these vectors or relabel them as historical.
