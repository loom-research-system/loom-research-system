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

## Original-byte recovery — acquired and hash-verified; repository integration pending

The three previously missing PDFs have now been uploaded from the research
receipts folder and measured as binary files. SHA-256 was calculated over the
uploaded bytes, and byte lengths were measured directly.

| RDM Source | Document | Byte length | Measured SHA-256 | Result |
|---|---|---:|---|---|
| SRC-FLINT-003 | Original Lead and Copper Report and Consumer Notice of Lead Result Certificate for Community Water Supply (MDEQ, 2015-08-20) | 95,823 | `ee7a3384d57bf1fb4a0638c2fa4f4ffe4d994fe73f2c5a47edf3c003dae95576` | Exact match to historical digest |
| SRC-FLINT-004 | Revised Lead and Copper Report and Consumer Notice of Lead Result Certificate for Community Water Supply (MDEQ, 2015-08-20) | 365,219 | `8eefeacf0eccd826a6150bfe7083504461a5e74fd73db6b0d7d0f63165f4bbbf` | Exact match to historical digest |
| SRC-FLINT-007 | EPA OIG Management Alert, Report 17-P-0004 (2016-10-20) | 937,529 | `15109e7b642045b60ac48ccc603dd3111a025de33ea0fb947199a86ac896e4a1` | Acquired; newly measured digest (no historical digest in legacy record) |

The two LCR files match their historical SHA-256 targets byte-for-byte.
The EPA PDF is identified as the 16-page OIG Management Alert, Report 17-P-0004,
dated October 20, 2016; its digest and byte length are newly recorded here.

### Source-derived content checks

- The original LCR PDF's visible report page identifies the City of Flint Water
  Plant, a monitoring period of January 1–June 30, 2015, a stated minimum of
  100 samples, 71 samples taken (with red editorial markings), and comments
  that 175 sample bottles and instructions were distributed and sampling
  continued because the minimum had not been reached.
- The revised LCR PDF's visible report page states a minimum of 60 samples and
  69 samples taken. Its comment says two samples were removed for not meeting
  sample criteria and the sample requirement was reduced to 60 due to
  population. The report is dated August 20, 2015.
- The EPA OIG PDF is 16 pages. Its cover identifies Project No. 17-P-0004 and
  October 20, 2016. The report states that EPA Region 5 had authority and
  sufficient information to issue a SDWA Section 1431 emergency order as early
  as June 2015, and recommends updating the 1991 guidance and training
  relevant EPA staff.

These content observations are descriptive only; they do not replace the
binary hash checks or make findings beyond what the PDFs state.

### Repository integration still required

The uploaded PDFs are verified in this conversation, but have not yet been
committed as repository preservation artifacts. Therefore the three RDM Source
records must remain P0 in the repository until the exact bytes are placed at
repository-contained artifact paths and the Source records are updated to
reference those paths, measured hashes, and byte lengths.

Next integration steps:

1. Add the three exact PDF binaries under the repository's designated
   preservation-artifact directory.
2. Update SRC-FLINT-003, SRC-FLINT-004, and SRC-FLINT-007 with P1 original-byte
   preservation metadata and one complete `original_source_bytes` artifact
   each, using the measured SHA-256 and byte lengths above.
3. Run `loom_validator/source_preservation_v1.py` against the actual
   repository files and confirm that all three artifacts pass path containment,
   SHA-256, and byte-length verification.
4. Update the Flint fixture expectations: remove the six P0 preservation
   errors only after successful binary validation; retain any unrelated graph
   or schema errors.
5. Rerun the Flint schema/graph tests and full repository CI. Do not claim that
   the Source adapter is operationally wired into the release/import gate
   unless that separate integration is implemented and tested.
6. Do not create canonical Events or historical actor identities from
   assumptions; migrate those only when source records support them.

The previous local retrieval attempt failed because the execution environment
could not resolve the external hosts. That acquisition limitation is now
resolved by the user-supplied PDFs. Repository-byte integration and validation
remain open.
