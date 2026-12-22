# RDM-TEST-001 — RDM v1 Validation Execution Report

**Result:** PASS for the tested draft implementation and repository checks.
**Tested commit:** `54cf8ecc20e4ea4702fc8010e306f10087840ca6`
**GitHub Actions run:** [51130423709](https://github.com/loom-research-system/loom-research-system/actions/runs/51130423709)
**Branch:** `work/research-data-model-v1-current`
**Execution date:** 2026-12-22

## 1. Executed checks

| Check | Result |
|---|---|
| Python unit suite | 166 tests passed |
| All 13 RDM Draft-07 schemas | Validated within unit suite |\n| Three publication-control Draft-07 schemas (Manifest, inventory, release integrity) | Validated within unit suite |
| Positive synthetic 13-object graph | Passed |
| Negative schema/reference/lifecycle tests | Passed |\n| Publication canonicalization, self-hash, event-envelope chain, and S9 binding tests | Passed |\n| Manifest/inventory selection-expression re-execution and claim-selection tests | Passed |\n| M7 reviewer-package custody and approval-hash binding tests | Passed |
| Source/Artifact filesystem hash and byte-length helper tests | Passed using temporary test files |
| RDM v1 graph CLI | Passed; 13 synthetic objects |
| Independent Python/JavaScript selection-expression cross-check | Passed |
| AT-25 E13 grammar vector | Passed |
| Persisted Inquiry and Research Plan validation | Passed |
| 73-file legacy artifact YAML audit | Passed |
| Complete legacy repository validator | Passed |

## 2. Legacy audit result

- 73 artifact YAML files parsed and classified.
- 55 passed the candidate legacy schema.
- 17 failed one or more candidate legacy schema constraints.
- 1 Manifest was unmapped because no dedicated legacy Manifest schema exists.
- No duplicate internal IDs.
- Two filename/internal-ID mismatches.
- All 73 lack the six prospective RDM v1 common fields.

Record-level findings are in RDM-LEGACY-AUDIT-001 and RDM-MIG-REG-001.

## 3. Scope of this PASS

This run establishes that the tested draft schemas are syntactically valid, the synthetic 13-object graph conforms to the current schema and graph rules, the tested positive/negative cases behave as expected, the new CLI executes, the legacy audit covers all 73 files, and the existing repository validation pipeline passes.

It does **not** establish:
- that any real research case has been migrated to RDM v1;
- that the synthetic Flint fixture contains historical evidence;
- that hashes of real Source or Artifact files have been verified through the new filesystem CLI;
- that all 17 legacy schema-invalid records should be repaired or migrated;
- that full Manifest/G1/S9 publication closure is implemented; the new publication validator is a partial dry-run implementation only;\n- that RDM Event, Review, and Source records have a lossless mapping to SRCVAL v1.0.2;\n- that external-review finding completeness, per-finding disposition, researcher response, or reviewer independence is mechanically validated;\n- that release-integrity preservation enumeration is complete against the full rendered dependency closure;\n- that the event-chain adapter is integrated with the current RDM Event schema;
- that all PL-307 transition and Actor authority/capacity rules are implemented;
- that the data model is normatively adopted or frozen.

## 4. Remaining gates

1. Resolve or explicitly grandfather each of the 17 legacy schema-invalid records without altering originals.
2. Define the canonical case registry and case-token/ID allocation rules.
3. Resolve the pre-adoption Manifest/Inventory state mapping and complete typed dependency-closure validation.\n4. Reconcile RDM Event, Review, and Source representations with SRCVAL v1.0.2 before claiming G1/S9 conformance.
5. Wire filesystem integrity checking into the actual release/import pipeline for real RDM v1 records.
6. Complete PL-307 transition, Actor authority, reviewer independence/capacity and temporal conformance checks.
7. Map one real case end-to-end, preserving all original provenance and explicitly recording missing objects rather than inventing them.
8. Obtain the required human editorial and independent review before normative adoption or freeze.

## 5. Publication integration implemented in this run\n\nThe dry-run implementation now includes:\n\n- `schemas/publication-v1/manifest.schema.json`, `case-scope-inventory.schema.json`, and `release-integrity.schema.json`;\n- `loom_validator/publication_v1.py` for canonical JSON-subset hashing, Manifest/inventory validation, recorded selection-expression re-execution, exact rendered/excluded claim-set checks, Claim-only state-summary recomputation, SRCVAL event-envelope chain checks, and S9 release-integrity hash/custody checks;\n- an RDM Artifact `manifest_hash` binding, required for candidate, approved, and published Artifacts;\n- the reconciliation draft `RDM-G1-S9-INT-001` recording unresolved cross-contract mismatches.\n\nThe current implementation is deliberately not wired as a complete release gate. The Source preservation adapter, RDM Event envelope mapping, Review finding/disposition structure, complete dependency-closure proof, external reviewer independence, editorial ordering, and interim approval-event semantics remain open. The tests use synthetic records and bytes only.\n\nThis is an implementation test report, not an adoption, certification or publication approval.
