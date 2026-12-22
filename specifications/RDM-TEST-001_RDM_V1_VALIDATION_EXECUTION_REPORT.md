# RDM-TEST-001 — RDM v1 Validation Execution Report

**Result:** PASS for the tested draft implementation and repository checks.  
**Tested commit:** `61c021b127dc4644a6036b5d25642c0576f1a31e`  
**GitHub Actions run:** [#171](https://github.com/loom-research-system/loom-research-system/actions/runs/51131845681)  
**Branch:** `work/research-data-model-v1-current`  
**Execution date:** 2026-12-22

## 1. Executed checks

| Check | Result |
|---|---|
| Python unit suite | 181 tests passed |
| All 13 RDM Draft-07 schemas | Validated |
| Three publication-control Draft-07 schemas | Validated |
| Positive synthetic 13-object graph | Passed |
| Negative schema/reference/lifecycle tests | Passed |
| Source preservation adapter: level mapping, artifact hashes, byte lengths, P1/P2/P3 completeness, original-hash state semantics, unsafe paths, duplicate assignments, exact Source-set binding | Passed using synthetic files |
| RDM Event/SRCVAL envelope: canonical event hashes, genesis, sequence, predecessor ID/hash, typed reference coverage and resolution | Passed using synthetic events |
| Publication canonicalization, self-hash, Manifest/inventory selection re-execution and S9 integrity tests | Passed |
| M7 reviewer-package custody and approval-hash binding tests | Passed |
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

This run establishes that the tested draft schemas are syntactically valid, the synthetic 13-object graph conforms to the current schema and graph rules, the Source preservation adapter correctly validates synthetic preserved files and derives a publication summary, the RDM Event validator checks the SRCVAL envelope on synthetic events, the publication-control tests pass, the legacy audit covers all 73 files, and the existing repository validation pipeline passes.

It does **not** establish:

- that any real research case has been migrated to RDM v1;
- that the synthetic Flint fixture contains historical evidence;
- that real Source or Artifact preservation files have been certified by the new adapter;
- that Manifest.sources is the complete transitive dependency closure of every rendered Claim;
- that the three external event-chain anchors (gate result, reviewer-package custody receipt, release-integrity record) are integrated and verified together;
- that all 17 legacy schema-invalid records should be repaired or migrated;
- that external-review finding completeness, per-finding disposition, researcher response, or reviewer independence is mechanically validated;
- that all PL-307 transition and Actor authority/capacity rules are implemented;
- that the data model or publication contracts are normatively adopted or frozen.

## 4. Remaining gates

1. Resolve or explicitly grandfather each of the 17 legacy schema-invalid records without altering originals.
2. Define the canonical case registry and case-token/ID allocation rules.
3. Complete typed transitive dependency-closure validation from rendered Claims through Evidence, Sources, and all required preservation artifacts.
4. Integrate the verified Event chain head with gate-result, reviewer-package custody, and release-integrity anchors, including ordering and invalidation behavior.
5. Extend Review/Artifact/Event representation for M7 finding-level dispositions, researcher responses, reviewer independence evidence, and exact editorial candidate-hash binding.
6. Wire the Source and Artifact byte checks into the actual import/release pipeline and validate them against real case files.
7. Complete PL-307 transition, Actor authority, reviewer independence/capacity, and temporal conformance checks.
8. Map one real case end-to-end, preserving original provenance and explicitly recording missing objects rather than inventing them.
9. Obtain required human editorial and independent review before normative adoption or freeze.

## 5. Publication integration implemented

The dry-run implementation now includes:

- Three publication-control schemas: Manifest, case-scope inventory, and release-integrity record.
- `loom_validator/source_preservation_v1.py`: RDM Source level/hash-state mapping, Source schema validation, repository-contained path checks, SHA-256 and byte-length recomputation for every declared preservation artifact, duplicate artifact assignment rejection, and derived publication preservation summaries.
- `validate_manifest_preservation`: exact equality between supplied Source IDs and Manifest.sources, plus comparison of the derived preservation summary with the Manifest declaration.
- RDM Event schema fields that map directly to the SRCVAL v1.0.2 envelope: `id` to `event_id`, `event_type`, `actor_id` to `actor`, `occurred_at` to `timestamp`, typed `references`, `rationale`, `prev_event_hash`, and `event_hash`.
- `validate_rdm_event_chain`: genesis, contiguous sequence, predecessor linkage, canonical envelope hash, typed reference ordering, target/input coverage, reference resolution, type matching, and case-boundary checks.
- `loom_validator/publication_v1.py`: canonical JSON-subset hashing, Manifest/inventory validation, selection-expression re-execution, Claim selection/state-summary checks, and S9 integrity/custody checks.
- An RDM Artifact `manifest_hash` binding, required for candidate, approved, and published Artifacts.
- Updated reconciliation draft `RDM-G1-S9-INTERFACE-RECONCILIATION-001.md` documenting implemented mappings and unresolved gates.

These are draft dry-run checks, not a complete operational release gate. In particular, transitive dependency closure and the three external event-chain anchors remain unimplemented. Tests use synthetic records and bytes only.

This is an implementation test report, not an adoption, certification, or publication approval.
