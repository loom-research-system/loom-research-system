# RDM-TEST-001 — RDM v1 Validation Execution Report

**Result:** <span>PASS</span> for the tested draft implementation and repository checks.
**Tested commit:** `9863fbba418301afc1330a862b82c4ff69b5a961`
**GitHub Actions run:** [51106673284](https://github.com/loom-research-system/loom-research-system/actions/runs/51106673284)
**Branch:** `work/research-data-model-v1-current`
**Execution date:** 2026-12-22

## 1. Executed checks

| Check | Result |
|---|---|
| Python unit suite | 148 tests passed |
| All 13 RDM Draft-07 schemas | Validated within unit suite |
| Positive synthetic 13-object graph | Passed |
| Negative schema/reference/lifecycle tests | Passed |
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
- that Manifest/G1/S9 publication closure is implemented;
- that all PL-307 transition and Actor authority/capacity rules are implemented;
- that the data model is normatively adopted or frozen.

## 4. Remaining gates

1. Resolve or explicitly grandfather each of the 17 legacy schema-invalid records without altering originals.
2. Define the canonical case registry and case-token/ID allocation rules.
3. Define and validate the Manifest contract and integrate Artifact/Manifest dependency closure with G1/S9.
4. Wire filesystem integrity checking into the actual release/import pipeline for real RDM v1 records.
5. Complete PL-307 transition, Actor authority, reviewer independence/capacity and temporal conformance checks.
6. Map one real case end-to-end, preserving all original provenance and explicitly recording missing objects rather than inventing them.
7. Obtain the required human editorial and independent review before normative adoption or freeze.

This is an implementation test report, not an adoption, certification or publication approval.
