# Flint RDM migration fixture

`flint_migration_001.json.gz` is the compressed, non-normative record payload
for snapshot `FLINT-RDM-MIG-001`. It contains 20 migrated RDM records:
2 Actors, 7 Sources, 7 Evidence records, 3 Claims, and 1 Diagnostic.

The fixture is intentionally not an accepted or complete research graph.
Three Evidence records (EVD-FLINT-003, EVD-FLINT-004, and EVD-FLINT-007)
retain dependencies on metadata-only P0 Sources. The repository test validates
all records against the branch's actual RDM schemas, then asserts that the
graph validator returns exactly the six expected preservation-blocking errors
(two per P0 Evidence dependency). Those failures are expected preservation
limitations, not schema defects, and must not be waived to make the graph pass.

The compressed file contains record data only. Original preservation binaries
remain in the separately distributed FLINT-RDM-MIG-001 package; this fixture
does not substitute synthetic bytes for the missing original Sources and does
not claim filesystem-byte verification in CI.
