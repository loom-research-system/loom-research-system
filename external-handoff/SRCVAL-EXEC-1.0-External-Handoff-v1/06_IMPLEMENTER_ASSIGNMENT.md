# Technical Assignment — Independent SRCVAL-EXEC-1.0 Implementation

## Objective
Produce a genuinely independent implementation of the bounded selection-expression language described in the supplied profile. This is a narrow parser/evaluator conformance exercise, not a review of all Project Loom.

## Independence rules
- Work in a separate repository/workspace.
- Use only the four supplied technical inputs.
- Do not inspect the Loom repository, existing Python or JavaScript engines, their tests, Python oracle, or cross-engine harness.
- Do not copy, import, invoke, wrap, or otherwise reuse those implementations.
- Language documentation and standard libraries are permitted.
- Disclose generative-AI, code-generation, and third-party assistance.

## Required implementation
1. Lexer: identifiers/field paths, JSON strings and escapes, signed 64-bit integers, Boolean/null/nullable keywords, operators, punctuation, and zero-based Unicode-scalar offsets.
2. Parser: implement the supplied EBNF and full-input consumption. Precedence: parentheses, `not`, `and`, `or`; same-precedence binary operators associate left-to-right.
3. Resolver: nested field paths; distinguish missing from null; enforce quantifier item-only scope.
4. Evaluator: strict scalar typing; null equality; reject ordered null comparisons; literal sets, nullable sets, typed-array membership; no implicit coercion.
5. Quantifiers: `every(path, predicate)` and `exists(path, predicate)`; sort records by ascending UTF-8 bytes of string `id`; evaluate exhaustively; empty every=true and empty exists=false; prohibit nested quantifiers.
6. Errors: emit only the standardized categories in the profile, with expression location. No dynamic evaluation facility (Python eval or equivalent).

## Tests
Execute every check in E01–E12 and E13. Do not cherry-pick. Build a harness that reads the supplied fixtures and emits machine-readable results per check. Record Boolean outcomes or error category and exact expression location.

E13 is a mandatory exact check:
- Expression: `"CLM-FLINT-001" in record_universe`
- Expected error: `INVALID_MEMBERSHIP_TARGET`
- Expected expression location: `19`

## Known profile ambiguities
The profile is a review draft. Document (a) your interpretation of whitespace outside strings, because the Unicode whitespace set is not fully specified, and (b) how your implementation/test harness preserves all signed 64-bit integer values without unsafe IEEE-754 conversion. Do not silently modify the profile or fixture expectations.

## Deliverables
- Complete source code.
- Clean-room, reproducible test harness.
- Machine-readable result for every supplied check.
- Human-readable report: language/runtime versions, commands, totals, per-vector results, failures, and deviations.
- Additional tests and implementation notes.
- Independence declaration: implementer identity, dates, confirmation of excluded-source non-access, and all AI/third-party assistance.
- SHA-256 verification of all input files against the package manifest.

## Acceptance
The project owner will verify hashes, inspect independence and source, run the harness in a clean environment, compare every result with the fixture expectation and current two-engine outcomes, check exact error categories/locations, and preserve logs/output hashes. Any mismatch will be investigated as a possible implementation defect, profile ambiguity, or fixture issue—not concealed by changing expected results.

A pass supports only: **External Independent Implementation — Conformance Passed for the Supplied Corpus.** It does not establish normative adoption, exhaustive grammar correctness, historical AT-25 recovery, or production certification.

## Authorization boundary
This assignment does not authorize edits to Loom's existing engines, fixtures, normative specifications, PR #25, or any publication/freeze decision. No payment or other financial commitment is created by this document.
