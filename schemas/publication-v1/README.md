# Publication interface schemas — dry-run set

These schemas describe separate publication-control documents consumed by the RDM v1 integration:

- `manifest.schema.json`: draft implementation of PL-LOOM-MANIFEST-1.0.1, whose corrected full text was located in the Library export; the deprecated v1.0 PDF is superseded. The v1.0.1 source text still needs to be reconciled into the repository's governed specification/version ledger.
- `case-scope-inventory.schema.json`: frozen inventory field shape, with the proposed RDM bridge that only Claim members carry PL-307's four dimensions.
- `release-integrity.schema.json`: draft release-stage integrity record.
- `reviewer-package-custody.schema.json`: current draft receipt binds package digest, custodian, receipt time, and a hash-only Event head.
- `gate-result.schema.json`: current draft gate outcome binds the release-integrity hash and a hash-only Event head.

**Status:** implementation drafts only; not conformant to the full pre-adoption anchor model. The source contracts remain freeze candidates pending human adoption. These schemas do not make them normative and do not replace the 13 canonical RDM object schemas.

The Manifest is identified externally by a repository-relative filename of the form `MANIFEST-{CASE}-{NNN}.yaml`; its body does not contain `manifest_id` or `manifest_hash`. The Artifact is a separate RDM object and binds to the external Manifest identity and canonical Manifest hash. The controlling target is PL-LOOM-MANIFEST-1.0.1 (freeze candidate, not adopted); the older PL-LOOM-MANIFEST-1.0 PDF is superseded by that corrected text.

**Anchor limitation:** the current helper validates a shared final Event-head hash and a custody → release-integrity → gate-result hash chain. SRCVAL v1.0.3 / CCREV v1.0.2 instead require sequence-addressed historical prefix anchors for build gate results and reviewer-package custody, an independently retained editorial-approval checkpoint/receipt, and a final release-integrity anchor equal to the S9 chain head. The current helper is not a conforming implementation of that model and must not be used to claim S9 conformance.

See `specifications/RDM-G1-S9-REALCASE-RECONCILIATION-002.md` for the evidence-bound real-case blockers, version reconciliation, exact schema conflicts, and acceptance gates.
