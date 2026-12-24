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

## Outstanding original-byte recovery

The three Sources below are publicly located, but their original PDF bytes have
not yet been acquired into the migration package or verified. A URL, HTML page,
search result, extracted text, or print-to-PDF is not a substitute for the
publisher/archival PDF bytes. Keep each Source at P0 and keep dependent Evidence
ineligible until the binary is acquired and the preservation adapter verifies
the file.

| RDM Source | Document | Retrieval target | Required byte check |
|---|---|---|---|
| SRC-FLINT-003 | Original Lead and Copper Report and Consumer Notice of Lead Result Certificate for Community Water Supply (MDEQ, 2015-08-20) | [Original PDF at Flint Water Study](https://flintwaterstudy.org/wp-content/uploads/2015/09/ORIGINAL-LCR-REPORT-FLINT-2015.pdf) | 1,872,746? No. Compare the acquired file's SHA-256 to the legacy digest below; do not assume a byte length. |
| SRC-FLINT-004 | Revised Lead and Copper Report and Consumer Notice of Lead Result Certificate for Community Water Supply (MDEQ, 2015-08-20) | [Revised PDF at Flint Water Study](https://flintwaterstudy.org/wp-content/uploads/2015/09/Revised-LCR-Report-Flint-2015-9-30-2015.pdf) | Compare the acquired file's SHA-256 to the legacy digest below; do not assume a byte length. |
| SRC-FLINT-007 | EPA OIG Management Alert, Report 17-P-0004 (2016-10-20) | [Official EPA report page](https://www.epa.gov/office-inspector-general/report-drinking-water-contamination-flint-michigan-demonstrates-need) · [Official full-report PDF](https://www.epa.gov/sites/default/files/2016-10/documents/_epaoig_20161020-17-p-0004.pdf) | Calculate and record the acquired PDF's byte length and SHA-256; the legacy Source record has no historical digest. |

### Historical digest targets

- `SRC-FLINT-003`: `ee7a3384d57bf1fb4a0638c2fa4f4ffe4d994fe73f2c5a47edf3c003dae95576`
- `SRC-FLINT-004`: `8eefeacf0eccd826a6150bfe7083504461a5e74fd73db6b0d7d0f63165f4bbbf`

A matching digest is the acceptance criterion for byte-identical recovery of
the two LCR files. If a retrieved PDF does not match, preserve it as a new
capture with its own digest and provenance; do not overwrite the legacy digest
or label it original-byte verified. For SRC-FLINT-007, preserve the official
EPA PDF bytes and retain the NEPIS text rendition only as an alternate
reference, not as the preserved original PDF.

### Recovery procedure

1. Acquire the three PDFs as binary files without browser re-rendering.
2. Record the retrieval URL, retrieval timestamp, HTTP metadata where available,
   byte length, and SHA-256 before opening or transforming the files.
3. Compare the two LCR digests to the historical targets above.
4. Add the binaries as preservation artifacts and update each Source's
   preservation state only from the measured results.
5. Run the source-preservation adapter against the actual repository files,
   then rerun the Flint fixture schema and graph tests.
6. Close only the P0 errors supported by verified preservation artifacts.
   Do not create canonical Events or historical actor identities from
   assumptions; migrate those only when source records support them.

The previous local retrieval attempt failed because the execution environment
could not resolve the external hosts. This is an acquisition limitation, not
evidence that the source documents are unavailable.
