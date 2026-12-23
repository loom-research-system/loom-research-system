# Publication interface schemas — dry-run set

These schemas describe the separate publication-control documents consumed by the RDM v1 integration:

- `manifest.schema.json`: Publication Candidate Manifest Contract v1.0.1 field shape.
- `case-scope-inventory.schema.json`: frozen inventory field shape, with the proposed RDM bridge that only Claim members carry PL-307's four dimensions.
- `release-integrity.schema.json`: release-stage integrity record field shape, including the M7 reviewer-custody receipt hash binding.
- `reviewer-package-custody.schema.json`: dry-run custody receipt binding package digest, custodian, receipt time, and Event-chain head.
- `gate-result.schema.json`: dry-run S9 gate outcome binding the release-integrity hash and Event-chain head.

**Status:** implementation drafts only. The source contracts remain freeze candidates pending human adoption. These schemas do not make them normative and do not replace the 13 canonical RDM object schemas.

The Manifest is identified externally by a repository-relative filename of the form `MANIFEST-{CASE}-{NNN}.yaml`; its body does not contain `manifest_id` or `manifest_hash`. The Artifact is a separate RDM object and binds to the external Manifest identity and canonical Manifest hash.

Canonical hashing and cross-document semantic validation are not supplied by JSON Schema alone. `validate_s9_anchors_against_event_chain` verifies the RDM Event chain, derives its head, and checks the ordered custody → release-integrity → gate-result bindings. The schemas and validator remain implementation drafts pending reconciliation with the controlling pre-adoption contracts.
