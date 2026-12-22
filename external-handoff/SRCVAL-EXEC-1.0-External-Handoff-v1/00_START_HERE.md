# START HERE — External SRCVAL Implementation Handoff

This is a self-contained input package for an independent implementation of the Project Loom SRCVAL-EXEC-1.0 bounded selection-expression language.

## Your task

Build a new lexer, parser, resolver, evaluator, and test harness from the written profile. Execute every supplied vector in E01–E12 and E13. Return source code, runnable harness, per-check machine-readable outcomes, test report, implementation notes, and independence declaration.

## Read in this order

1. `02_BOUNDED_GRAMMAR_PROFILE.md` — authoritative technical input for this exercise (draft; not adopted).
2. `03_AT-25_E01-E12_VECTORS.json` — twelve newly authored, owner-authorized vector groups.
3. `04_AT-25_E13_NEGATIVE_VECTOR.yaml` — controlled rejection case.
4. `01_EXTERNAL_IMPLEMENTATION_PACKET.md` — independence rules, deliverables, acceptance process, and limitations.

## Independence boundary

Do not access the Loom repository or any source beyond this handoff package while implementing. In particular, do not inspect or reuse the existing Python implementation, JavaScript implementation, Python oracle, cross-engine harness, or their tests. Work in a separate workspace. Language documentation and standard libraries are allowed. Disclose any AI or third-party assistance.

## Two known portability questions

The profile does not fully settle (a) the exact Unicode whitespace set outside strings, or (b) an interchange representation for all signed 64-bit integers when a JSON consumer uses IEEE-754 numbers. Document your implementation choices and the impact. Do not silently amend the profile or test expectations.

## E13 must match exactly

Expression: `"CLM-FLINT-001" in record_universe`

Expected: `INVALID_MEMBERSHIP_TARGET` at zero-based Unicode-scalar expression location `19`.

## Evidence to return

- Complete source code.
- Clean-room test harness and exact run commands.
- Machine-readable result for every check, including result/error category and expression location.
- Human-readable report with totals and per-vector results.
- Runtime/language versions and additional tests.
- Independence declaration identifying any assistance.
- Hashes of the input files as listed in `05_PACKAGE_MANIFEST.json`.

Do not make a public conformance claim. The project owner will independently inspect and rerun the work.

## Status and limits

This is an implementation-conformance exercise against a finite, newly authored test corpus. E01–E12 are not recovered historical tests; E13 is not recovered historical Flint syntax. A pass does not adopt or freeze SRCVAL-EXEC-1.0, establish exhaustive grammar correctness, prove historical AT-25 conformance, or authorize any project merge.

Package source commit: `9e48ff3214bfeba9ae287ff31f7c9f845cb087f2`.
