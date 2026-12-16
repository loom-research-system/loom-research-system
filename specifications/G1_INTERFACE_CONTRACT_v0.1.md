# Project Loom — Preservation and G1 Interface Contract v0.1

**Document ID:** PL-LOOM-G1-IFACE-0.1  
**Status:** Implementation contract draft for adoption  
**Normative authority:** PL-307 v1.0 (locked 2026-09-10)  
**Companions:** PL-307 Enforcement Architecture v1.1; Publication Pipeline Specification v0.1  
**Implementation branch:** `fix/research-intake-validation`

## 1. Purpose and boundary

This contract fixes the data interfaces that must exist before `gate_g1.py` is written. It covers source preservation, the publication-candidate manifest, AI extraction provenance and human re-examination, and the tamper-evident event log. It does not amend PL-307 v1.0, decide whether a claim is true, or confer epistemic status or promotion.

The validator may establish that required records, references, hashes, review events and disclosures are present and internally consistent. It cannot establish that a source is authentic, that two sources are genuinely independent, or that a claim is substantively supported. Those remain human research judgments.

## 2. Source preservation policy

### 2.1 Two separate byte identities

- `document_hash` identifies the original source bytes only. It is SHA-256 over the exact bytes acquired from the publisher, issuing body, or originating repository.
- Each preservation artifact has its own `sha256`, calculated over the exact locally saved artifact bytes.
- A capture hash must never be copied into `document_hash` unless the captured file is itself the original source file.
- Hashes use the literal form `sha256:` followed by 64 lowercase hexadecimal characters. No URL hash, placeholder, or uncomputed digest is permitted.

### 2.2 Preservation levels

| Level | Acceptable capture | Evidence eligibility | Required disclosure |
|---|---|---|---|
| `original_bytes` | Exact source file obtained from the originating publisher/agency/repository and saved locally. | Yes, subject to inspection and other PL-307 requirements. | Acquisition URL/method, timestamp, file format, byte length, SHA-256. |
| `archival_capture` | A locally saved WARC or equivalent archive export containing the captured response(s), not merely an archive permalink. | Yes, limited to the content actually captured. | Original URL, archive/capture timestamp, capture format, completeness, missing resources or replay limitations, artifact hash. |
| `rendered_capture` | Locally saved complete PDF print capture or full-page screenshot set when original bytes/archive export cannot reasonably be obtained. | Yes, but only for the visible content preserved and inspected. | URL, UTC access/capture timestamp, tool and method, artifact path/hash/byte length, page coverage, omissions, dynamic/hidden content limitations. |
| `metadata_only` | URL, citation metadata, and access timestamp without a preserved local content artifact. | **No.** A discovery lead only; it cannot support evidence or cross-verification. | State that content was not preserved and has not been independently re-examinable from the record. |

A link to the Wayback Machine or another archive is not itself an archival capture. Save the WARC/export or a rendered capture locally and hash that file. If an archive export is incomplete, label it `partial` or `unknown`; do not describe it as complete.

### 2.3 Pending-hash rule

`preservation.original_hash_status: pending` means the original source bytes could not be obtained and hashed. It does **not** mean that no preservation artifact exists.

A pending original hash is permitted only when:
1. the preservation level is `archival_capture` or `rendered_capture`;
2. at least one preservation artifact is saved locally;
3. every saved artifact has a SHA-256 computed from its actual bytes, a repository-relative path, byte length, capture timestamp and method; and
4. the limitations field explains why the original bytes are unavailable and what the capture cannot establish.

A URL plus access timestamp, with no saved and hashed artifact, is `metadata_only` and is not evidence-eligible. Do not use `pending` as a substitute for a failed hash calculation. If the bytes exist locally, calculate the hash or record a validation error.

### 2.4 Inspection and limitations

Inspection is recorded separately from preservation. The source record must state when and how the artifact was inspected. A capture may preserve what a browser displayed without preserving the original server response, scripts, hidden content, metadata, interactive behavior, or historical page state. Reviewers must be able to reopen the exact artifact and reproduce the cited locator.

`preservation.artifacts[].path` is repository-relative and points to the saved bytes. The validator must eventually confirm that the file exists, its byte length matches, and its recomputed SHA-256 matches the recorded value. Schema validity alone is not byte-integrity validation.

### 2.5 Migration rule

The source schema retains legacy capture fields and permits a missing `preservation` object temporarily so existing records are not silently invalidated by a schema-only migration. This is a compatibility window, not a permanent exemption. Every new or materially revised source record must use `preservation.policy_version: LOOM-PRES-1.0`. Before publication-gate release, a migration report must identify all legacy records and classify them as preserved, metadata-only, or not yet assessed. Metadata-only records must not be counted as usable evidence.

## 3. Publication-candidate manifest interface

### 3.1 Identity and serialization

- Manifest record IDs use `MANIFEST-{CASE}-{NNN}`, where `CASE` is uppercase alphanumeric and `NNN` is a zero-padded sequence of at least three digits; example: `MANIFEST-FLINT-001`.
- The manifest is UTF-8 YAML for human authoring. G1 parses it to a typed data object and validates it against the manifest contract.
- The manifest declares exact record IDs; G1 resolves every ID against the records head and rejects missing, duplicate, wrong-type, or undeclared dependency references.
- The manifest hash is SHA-256 over the UTF-8 bytes of the exact committed manifest file. The reconciliation footer records that hash and the Git commit SHA used for the build.

### 3.2 Required manifest fields

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Manifest ID in the format above. |
| `type` | const `publication_manifest` | Record type. |
| `case_id` | string | Stable case identifier. |
| `title` | string | Public artifact title. |
| `scope` | object | Question, temporal/geographic/jurisdictional boundaries, and explicit exclusions. |
| `records` | object of arrays | Explicit IDs for sources, evidence, observations, claims, diagnostics, dependencies and required events. Empty arrays are allowed when the type is genuinely absent. |
| `limitations` | array of strings | Known limitations not fully generated from dependency closure. |
| `disclosures` | object | Solo-mode status, reviewer status, funding, conflicts, methods and other required disclosures. |
| `editorial_approval` | object | Human approver ID, approval timestamp, approved artifact/manifest hash, decision and rationale. |
| `build` | object | Requested artifact format/version and target release identifier. |

The final manifest schema must reject unknown fields. The record arrays must preserve the four claim dimensions as stored; G1 does not collapse epistemic status into promotion stage.

### 3.3 Dependency closure

G1 computes the transitive dependency closure from every declared material claim and diagnostic. Any referenced source, evidence, observation, contradiction, correction, retraction, verification, promotion or review event required to interpret that record must be present or explicitly identified as unavailable. Unresolved, contested and contradicted records in the closure must appear in the manifest and the rendered limitations. G1 must not drop them to make a build pass.

## 4. AI extraction and human re-examination interface

### 4.1 Extraction identification

Every evidence record identifies its extractor and method. AI-assisted extraction is present if any of the following is true:
- `extracted_by` begins with `agent:` or `model:`;
- the extraction method or provenance event identifies OCR, an LLM, model, agent, automated transcription, or machine extraction; or
- the record carries a model identifier or automated extraction tool identifier.

The record/event must identify the tool or model when known, extraction timestamp, source ID, preservation-artifact ID, and the exact page/section/paragraph/timecode locator. If AI assisted only part of an extraction, that portion is still marked AI-assisted.

### 4.2 Human original-source re-examination

An AI extraction does not become human-confirmed because a person reads or approves the extracted text. The human must reopen the original source bytes or the preserved capture, inspect the cited location directly, and compare the extracted content against it.

The confirmation event must include:
- event ID and UTC timestamp;
- human actor identifier and reviewer role;
- target evidence ID and source ID;
- preservation artifact ID and exact locator examined;
- action `human_original_source_reexamination`;
- method, result, rationale and any correction made;
- the extraction/provenance event being confirmed.

A confirmation event that omits the artifact or locator, or merely says “approved,” does not satisfy the requirement. Where the original source bytes are unavailable, the event must say that the human examined a specific preserved capture; it must not claim examination of original bytes.

### 4.3 Status effect

G1 checks the existence, target, actor type, event linkage and required fields of the human re-examination record. It does not itself raise verification level or promote a claim. PL-307 v1.0 continues to govern the ceiling and human promotion decision. An unconfirmed AI-extracted material evidence item remains subject to the PL-307 cap.

## 5. Event-log interface

### 5.1 Record format and IDs

The authoritative event stream is UTF-8 JSON Lines: one complete event object per line, newline-delimited, no blank lines, and no rewriting of prior lines. Event IDs use `EVT-{CASE}-{NNN}`; they are unique within the case namespace. Each event contains:

- `event_id`, `schema_version`, `sequence`, `timestamp` (UTC RFC 3339);
- `event_type`, `action`, `actor`, `target_object_id`, `target_object_type`;
- `inputs` (ordered record/event IDs), `result`, `method`, `rationale`;
- `previous_event_hash` and `event_hash`.

No event is overwritten or deleted. Corrections, supersessions, demotions and retractions append new events that reference the event or record they supersede.

### 5.2 Canonical serialization and hash calculation

- Hash algorithm: SHA-256.
- Canonical serialization: RFC 8785 JSON Canonicalization Scheme (JCS), UTF-8 encoded.
- For each event, construct the event-hash payload by removing only `event_hash`; retain `previous_event_hash` and every other field.
- `event_hash = SHA256(JCS(event_without_event_hash))`, represented as `sha256:` plus lowercase hexadecimal.
- The first event uses `previous_event_hash: null`; each subsequent event's `previous_event_hash` must equal the immediately preceding event's `event_hash`.
- Sequence numbers start at 1 and increase by exactly 1. Duplicate IDs, duplicate sequence numbers, gaps, reordered events, altered prior events and broken links fail G1.

This is a hash chain, not a digital signature. A hash chain detects alteration relative to a trusted checkpoint; it does not by itself prove who authored an event or prevent an attacker from rewriting the entire chain and its checkpoint.

### 5.3 Trusted checkpoint

A release checkpoint is a committed `checkpoints/records-HEAD.json` record containing:
- case ID and checkpoint ID;
- last event ID and sequence;
- records-head commit SHA;
- final event hash;
- manifest ID and manifest SHA-256;
- creation timestamp and actor.

The release tag must be an annotated, signed Git tag pointing to the exact commit containing the checkpoint and records. The external reviewer (or designated independent custodian) verifies the tag/signature and checkpoint values before M7 acceptance. If signing infrastructure is not yet configured, the checkpoint is explicitly provisional and cannot be described as independently authenticated. A Git commit SHA alone is not the trusted human checkpoint.

## 6. G1 rule ownership and outputs

G1 is a procedural gate. It returns a deterministic report containing rule ID, severity, affected record ID, reason, remediation, and whether a narrowly defined procedural override is permitted. Epistemic, verification, promotion, preservation-integrity and missing-human-review failures are non-overridable. G1 never changes record states.

At minimum, G1 must expose separate checks for:
- manifest schema and record identity;
- dependency closure and uncertainty declaration;
- source preservation level, artifact existence, byte length and recomputed hash;
- pending-original-hash conditions;
- AI extraction provenance and human re-examination;
- event schema, ordering, canonical hash chain and checkpoint match;
- required research review and external adversarial review;
- human editorial approval of the exact release candidate.

## 7. Implementation sequence and acceptance fixtures

1. Adopt this interface contract and the preservation schema.
2. Migrate the existing EROS and Flint source records; identify all remaining legacy sources.
3. Implement actual-file existence, byte-length and SHA-256 verification before treating a source as preserved.
4. Define and validate the manifest schema and representative real manifests.
5. Add event-log canonicalization and tamper fixtures before connecting the release gate.
6. Implement G1 only after fixtures establish the real data contract.

Required preservation fixtures: original bytes with correct hash; altered bytes with stale hash; missing capture file; pending original hash with a valid saved capture; pending original hash without capture; URL-only metadata record; incomplete screenshot set; partial archive export; capture hash mistakenly placed in `document_hash`.

Required interface fixtures: malformed manifest ID; duplicate/dangling record IDs; omitted unresolved dependency; AI extraction without human re-examination; approval-only event; re-examination of the wrong artifact/locator; non-monotonic event sequence; altered prior event; broken previous-hash link; rewritten chain without matching trusted checkpoint; editorial approval for a different manifest hash.

**Implementation boundary:** this document specifies the contract. It does not claim that the manifest validator, capture-byte verifier, event chain, signed checkpoint, or publication gate has been implemented.
