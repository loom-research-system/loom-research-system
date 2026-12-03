"""
Loom Research System Validator
Enforces PL-307 v1.0 schemas and cross-object validation rules.
Exit code 0 = valid, non-zero = invalid.
"""
import json
import yaml
import jsonschema
import sys
from pathlib import Path
from typing import List, Dict
from dataclasses import dataclass
import re

@dataclass
class ValidationError:
    rule_code: str
    severity: str
    object_id: str
    reason: str
    remediation: str
    override_allowed: bool = False

class LoomValidator:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.objects: Dict[str, dict] = {}
        self.events: List[dict] = []
        self.errors: List[ValidationError] = []
        self.schema_errors: List[ValidationError] = []
        self.object_paths: Dict[str, str] = {}

    def _schema_for(self, obj: dict, path: Path):
        obj_type = obj.get("type")
        if path.parts and path.parts[0] == "research":
            mapping = {
                "inquiry": "inquiry.schema.yaml",
                "research_plan": "research_plan.schema.yaml",
                "plan": "research_plan.schema.yaml",
                "source": "source.schema.yaml",
                "evidence": "evidence.schema.yaml",
                "observation": "observation.schema.yaml",
                "claim": "claim.schema.yaml",
                "verification_event": "verification.schema.yaml",
                "diagnostic": "diagnostic.schema.yaml",
                "evidence_gap": "evidence_gap.schema.yaml",
                "research_protocol": "research-protocol.schema.yaml",
                "mechanism": "mechanism.schema.yaml",
                "dependency": "dependency.schema.yaml",
                "transition": "transition.schema.yaml",
                "provenance_event": "provenance-event.schema.yaml",
                "assessment_event": "provenance-event.schema.yaml",
                "cascade_trigger_event": "provenance-event.schema.yaml",
                "promotion_event": "provenance-event.schema.yaml",
                "revision_event": "provenance-event.schema.yaml",
                "extraction_event": "provenance-event.schema.yaml",
                "demotion_event": "provenance-event.schema.yaml",
                "contradiction_search_event": "provenance-event.schema.yaml",
                "retraction_event": "provenance-event.schema.yaml",
                "correction_event": "provenance-event.schema.yaml",
            }
            filename = mapping.get(obj_type)
            if not filename and str(obj.get("id", "")).startswith("ACT-"):
                filename = "actor.schema.yaml"
            if not filename and str(obj.get("event_id", "")).startswith("VER-"):
                filename = "verification.schema.yaml"
            if not filename:
                self.schema_errors.append(ValidationError(
                    "SCHEMA-001", "error", str(obj.get("id") or obj.get("event_id") or path),
                    f"No PL-307 schema mapping exists for research object type '{obj_type}'",
                    "Add or select the correct object schema; do not bypass validation", False))
                return None
            schema_path = self.repo_root / "schemas" / filename
            if not schema_path.is_file():
                self.schema_errors.append(ValidationError(
                    "SCHEMA-002", "error", str(obj.get("id") or obj.get("event_id") or path),
                    f"Required schema is missing: schemas/{filename}",
                    "Restore the required schema before validating or importing records", False))
                return None
            return schema_path
        return None

    def load_repository(self, package_root: Path = None):
        self.objects = {}
        self.events = []
        self.schema_errors = []
        self.object_paths = {}
        candidates = []
        if package_root is not None:
            package_root = Path(package_root).resolve()
            if not package_root.is_dir():
                self.schema_errors.append(ValidationError(
                    "PACKAGE-001", "error", str(package_root),
                    "Requested package directory does not exist or is not a directory",
                    "Provide an extracted package directory containing its JSON/YAML research records", False))
            else:
                for pattern in ("*.yaml", "*.yml", "*.json"):
                    for record in package_root.rglob(pattern):
                        package_relative = record.relative_to(package_root)
                        # Package-level manifests describe the bundle; they are not
                        # PL-307 research objects and must not be sent through object schemas.
                        if (len(package_relative.parts) == 1
                                and package_relative.name.lower() in {"manifest.json"}):
                            continue
                        candidates.append((record, Path("research") / package_relative))
        else:
            for directory in ("artifacts", "tests/fixtures", "research"):
                root = self.repo_root / directory
                if root.exists():
                    for pattern in ("*.yaml", "*.yml", "*.json"):
                        candidates.extend((record, record.relative_to(self.repo_root))
                                          for record in root.rglob(pattern))

        for record_path, relative in sorted(candidates, key=lambda item: str(item[1])):
            try:
                raw = record_path.read_text(encoding="utf-8-sig")
                obj = json.loads(raw) if record_path.suffix.lower() == ".json" else yaml.safe_load(raw)
            except (OSError, json.JSONDecodeError, yaml.YAMLError) as exc:
                if relative.parts[0] == "research":
                    self.schema_errors.append(ValidationError(
                        "REPOSITORY-001", "error", str(relative),
                        f"Unable to parse research record: {exc}",
                        "Repair the JSON/YAML record; malformed records cannot be skipped", False))
                continue
            if not isinstance(obj, dict):
                if relative.parts[0] == "research":
                    self.schema_errors.append(ValidationError(
                        "REPOSITORY-002", "error", str(relative),
                        "Research record must contain one JSON/YAML object",
                        "Store one object per record file", False))
                continue
            obj_id = obj.get("id") or obj.get("event_id")
            if not obj_id:
                if relative.parts[0] == "research":
                    self.schema_errors.append(ValidationError(
                        "REPOSITORY-003", "error", str(relative),
                        "Research record has no id or event_id",
                        "Add a stable object identifier", False))
                continue
            if obj_id in self.objects:
                self.schema_errors.append(ValidationError(
                    "REPOSITORY-004", "error", str(obj_id),
                    f"Duplicate object identifier also used by {self.object_paths[obj_id]}",
                    "Assign unique stable identifiers; do not overwrite an existing object", False))
                continue
            self.objects[obj_id] = obj
            self.object_paths[obj_id] = str(relative)
            if "event_id" in obj or str(obj.get("type", "")).endswith("_event"):
                self.events.append(obj)

            schema_path = self._schema_for(obj, relative)
            if schema_path:
                try:
                    schema = yaml.safe_load(schema_path.read_text(encoding="utf-8-sig"))
                    jsonschema.Draft7Validator.check_schema(schema)
                    validator = jsonschema.Draft7Validator(
                        schema, format_checker=jsonschema.FormatChecker())
                    for error in sorted(validator.iter_errors(obj),
                                        key=lambda item: list(map(str, item.absolute_path))):
                        location = ".".join(str(part) for part in error.absolute_path) or "<root>"
                        self.schema_errors.append(ValidationError(
                            "SCHEMA-003", "error", str(obj_id),
                            f"{relative} [{location}]: {error.message}",
                            f"Correct the record to satisfy schemas/{schema_path.name}", False))
                except (OSError, yaml.YAMLError, jsonschema.SchemaError) as exc:
                    self.schema_errors.append(ValidationError(
                        "SCHEMA-004", "error", str(obj_id),
                        f"Schema could not be loaded or is invalid ({schema_path}): {exc}",
                        "Repair the schema before treating any record as validated", False))

    def validate_all(self) -> List[ValidationError]:
        self.errors = list(self.schema_errors)
        for obj_id, obj in self.objects.items():
            obj_type = obj.get("type")
            try:
                if obj_type == "claim": self._validate_claim(obj)
                elif obj_type == "diagnostic": self._validate_diagnostic(obj)
                elif obj_type == "evidence": self._validate_evidence(obj)
                elif obj_type == "observation": self._validate_observation(obj)
                elif obj_type == "verification_event": self._validate_verification_event(obj)
                elif obj_type == "source": self._validate_source(obj)
                elif obj_type == "evidence_gap": self._validate_evidence_gap(obj)
                elif obj_type == "mechanism": self._validate_mechanism(obj)
                elif obj_type == "dependency": self._validate_dependency(obj)
                elif obj_type == "transition": self._validate_transition(obj)
            except (KeyError, TypeError, ValueError, AttributeError) as exc:
                self.errors.append(ValidationError(
                    "VALIDATOR-001", "error", str(obj_id),
                    f"Cross-object validation could not safely inspect this malformed object: {exc}",
                    "Repair schema violations before cross-object validation; the object was not accepted", False))
        try:
            self._validate_cascade_integrity()
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            self.errors.append(ValidationError(
                "VALIDATOR-002", "error", "repository",
                f"Cascade-integrity validation could not complete safely: {exc}",
                "Repair malformed event records and rerun validation", False))
        return self.errors

    def _is_usable_evidence(self, evidence_id: str) -> bool:
        evd = self.objects.get(evidence_id)
        if not evd or evd.get("type") != "evidence":
            return False
        source = self.objects.get(evd.get("source_id"))
        if not source or source.get("type") != "source" or source.get("retrieved") is not True:
            return False
        content = str(evd.get("extracted_content", "")).strip().lower()
        location = str(evd.get("location", "")).strip().lower()
        placeholder_markers = ("placeholder", "to be inserted", "pending retrieval",
                                "pending extraction", "actual text", "not yet retrieved")
        return bool(content) and not any(marker in content for marker in placeholder_markers) \
            and location not in {"", "pending", "tbd"}

    def _validate_claim(self, claim: dict):
        claim_id = claim["id"]
        epistemic = claim.get("epistemic_status")
        verification = claim.get("verification_level")
        contradiction = claim.get("contradiction_status")
        promotion = claim.get("promotion_stage")
        claim_type = claim.get("claim_type")
        claim_category = claim.get("claim_category")
        related_evidence = claim.get("related_evidence", [])

        if epistemic == "known" and contradiction == "unresolved":
            self.errors.append(ValidationError("EPISTEMIC-004", "error", claim_id, "Claim declares 'known' while contradictory evidence remains unresolved", "Resolve contradiction or downgrade epistemic_status", False))
        if epistemic == "supported" and contradiction == "unresolved":
            self.errors.append(ValidationError("EPISTEMIC-005", "error", claim_id, "Claim declares 'supported' while contradictory evidence remains unresolved", "Resolve contradiction or downgrade epistemic_status", False))
        if epistemic == "contested" and contradiction == "resolved":
            self.errors.append(ValidationError("EPISTEMIC-003", "error", claim_id, "Claim is 'contested' but contradiction is marked 'resolved' (stale state)", "Reassess contradiction_status or update epistemic_status", False))
        if epistemic in ["supported", "known"] and verification in ["none", "source_backed"]:
            self.errors.append(ValidationError("VERIFICATION-001", "error", claim_id, f"epistemic_status '{epistemic}' requires verification_level >= cross_verified", "Upgrade verification_level or downgrade epistemic_status", False))
        if promotion in ["accepted", "canonical"] and verification in ["none", "source_backed"]:
            self.errors.append(ValidationError("PROMOTION-002", "error", claim_id, f"promotion_stage '{promotion}' requires verification_level >= cross_verified", "Complete cross-verification before promotion", False))
        if promotion in ["accepted", "canonical"]:
            promotion_events = [event for event in self.events
                                if event.get("type") == "promotion_event"
                                and event.get("target_object_id") == claim_id]
            if not promotion_events:
                self.errors.append(ValidationError("PROMOTION-005", "error", claim_id,
                    "Accepted/canonical promotion has no distinct promotion_event",
                    "Record the human governance decision as an append-only promotion_event; eligibility alone does not promote", False))

        if verification == "cross_verified":
            source_ids = set()
            for evd_id in related_evidence:
                evd = self.objects.get(evd_id)
                if self._is_usable_evidence(evd_id):
                    source = self.objects.get(evd.get("source_id"))
                    if source and source.get("independence") is True:
                        source_ids.add(source["id"])
            if len(source_ids) < 2:
                self.errors.append(ValidationError("VERIFICATION-002", "error", claim_id, f"cross_verified requires evidence from 2+ sources marked independent, found {len(source_ids)}", "Add evidence from a second independent source and record its independence assessment", False))

        if promotion == "canonical" and verification in ["none", "source_backed"]:
            self.errors.append(ValidationError("PROMOTION-001", "error", claim_id, "canonical promotion requires verification_level >= cross_verified", "Complete cross-verification before canonical promotion", False))
        if promotion == "canonical" and epistemic in ["proposed", "unknown", "unresolved", "contested", "contradicted"]:
            self.errors.append(ValidationError("PROMOTION-003", "error", claim_id, f"canonical promotion requires epistemic_status 'supported' or 'known', found '{epistemic}'", "Resolve epistemic barriers before canonical promotion", False))
        if promotion == "accepted" and epistemic in ["proposed", "unknown", "unresolved", "contested"]:
            self.errors.append(ValidationError("PROMOTION-004", "error", claim_id, f"accepted promotion requires epistemic_status 'supported' or 'known', found '{epistemic}'", "Resolve epistemic barriers before accepted promotion", False))

        if verification == "primary_verified" and claim_type == "standard":
            independent_source_ids = set()
            for evd_id in related_evidence:
                evd = self.objects.get(evd_id)
                if self._is_usable_evidence(evd_id):
                    source = self.objects.get(evd.get("source_id"))
                    if source and source.get("independence") is True:
                        independent_source_ids.add(source["id"])
            if len(independent_source_ids) < 2:
                self.errors.append(ValidationError("VERIFICATION-004", "error", claim_id, "primary_verified on a 'standard' claim requires evidence from 2+ independent sources", "Add evidence from a second independent source or use claim_type 'dispositive_document' when justified", False))
        if verification == "primary_verified" and claim.get("primary_applicability") in ["not_applicable", "destroyed_or_inaccessible"]:
            self.errors.append(ValidationError("VERIFICATION-005", "error", claim_id, "primary_verified requires primary_applicability to be 'applicable'", "Correct primary_applicability or downgrade verification_level", False))
        if verification == "primary_verified":
            primary_evidence = []
            for evd_id in related_evidence:
                evd = self.objects.get(evd_id)
                src = self.objects.get(evd.get("source_id")) if evd else None
                if self._is_usable_evidence(evd_id) and src and src.get("primary_secondary") == "primary":
                    primary_evidence.append(evd_id)
            if not primary_evidence:
                self.errors.append(ValidationError("VERIFICATION-006", "error", claim_id,
                    "primary_verified has no mapped evidence from a source classified as primary",
                    "Map applicable primary evidence or downgrade verification_level", False))

        ai_evidence = []
        for evd_id in related_evidence:
            evd = self.objects.get(evd_id)
            if not evd or evd.get("type") != "evidence":
                continue
            extractor = str(evd.get("extracted_by", "")).lower()
            method = str(evd.get("extraction_method", "")).lower()
            if method == "ocr" or extractor.startswith(("model:", "agent:")) or "ai" in extractor:
                ai_evidence.append(evd_id)
        for evd_id in ai_evidence:
            confirmed = any(
                event.get("type") == "verification_event"
                and (event.get("claim_id") == claim_id or event.get("target_object_id") == claim_id)
                and str(event.get("actor", "")).lower().startswith("human")
                and evd_id in event.get("inputs", [])
                and "original" in str(event.get("method", "")).lower()
                and ("source" in str(event.get("method", "")).lower()
                     or "image" in str(event.get("method", "")).lower())
                for event in self.events
            )
            if not confirmed and verification in ["cross_verified", "primary_verified"]:
                self.errors.append(ValidationError("VERIFICATION-007", "error", claim_id,
                    f"AI/OCR-extracted material evidence '{evd_id}' lacks independent human re-examination of the original source",
                    "Add an append-only human verification_event documenting re-examination of the original source/image, or cap verification at source_backed", False))

        if epistemic == "known":
            if claim.get("primary_applicability") != "applicable":
                self.errors.append(ValidationError("KNOWN-003", "error", claim_id,
                    "known requires explicit applicable primary-source examination",
                    "Establish primary applicability and examine applicable primary evidence, or downgrade epistemic_status", False))
            if not claim.get("scope"):
                self.errors.append(ValidationError("KNOWN-001", "error", claim_id,
                    "known claim lacks an explicit scope statement",
                    "Document geography, timeframe, subjects, and exclusions in claim scope", False))
            human_review = any(
                (event.get("target_object_id") == claim_id or event.get("claim_id") == claim_id)
                and event.get("type") in ["assessment_event", "verification_event"]
                and str(event.get("actor", "")).lower().startswith("human")
                and "review" in str(event.get("action", "")).lower()
                for event in self.events
            )
            if not human_review:
                self.errors.append(ValidationError("KNOWN-002", "error", claim_id,
                    "known claim lacks a documented human review event",
                    "Record a human review event; automated eligibility is not human review", False))

        if claim.get("status") == "completed" and epistemic == "proposed":
            self.errors.append(ValidationError("WORKFLOW-001", "error", claim_id, "Claim status is 'completed' but epistemic_status is still 'proposed'", "Complete epistemic assessment or revert status to 'under_review'", False))
        if claim.get("status") == "completed" and verification == "none":
            self.errors.append(ValidationError("WORKFLOW-002", "error", claim_id, "Completed claim must have at least source_backed verification", "Map evidence or downgrade status", False))
        if promotion == "canonical" and claim.get("status") == "deprecated":
            self.errors.append(ValidationError("WORKFLOW-003", "error", claim_id, "Claim is 'deprecated' but remains in 'canonical' promotion stage", "Demote promotion_stage to 'candidate' or remove deprecated status", False))

        if claim_type == "dispositive_document":
            if not claim.get("dispositive_document_justification"):
                self.errors.append(ValidationError("DISPOSITIVE-001", "error", claim_id, "dispositive_document claim missing justification", "Add dispositive_document_justification", False))
            if not claim.get("dispositive_document_scope_check"):
                self.errors.append(ValidationError("DISPOSITIVE-002", "error", claim_id, "dispositive_document claim missing scope check", "Confirm claim is strictly about document content", False))

        if epistemic == "unknown" and not claim.get("search_protocol_id"):
            self.errors.append(ValidationError("UNKNOWN-001", "error", claim_id, "unknown claim missing search_protocol_id", "Reference a formalized research protocol", False))
        protocol_id = claim.get("search_protocol_id")
        if protocol_id and (protocol_id not in self.objects or self.objects[protocol_id].get("type") != "research_protocol"):
            self.errors.append(ValidationError("UNKNOWN-002", "error", claim_id,
                f"Claim references missing or invalid research protocol '{protocol_id}'",
                "Create and validate the referenced research_protocol object or correct the ID", False))

        if contradiction == "resolved":
            if not claim.get("contradiction_resolution"):
                self.errors.append(ValidationError("CONTRADICTION-001", "error", claim_id, "Resolved contradiction missing contradiction_resolution", "Explain how the evidence supports the resolution", False))
            resolution_evidence = claim.get("contradiction_resolution_evidence", [])
            if not resolution_evidence:
                self.errors.append(ValidationError("CONTRADICTION-002", "error", claim_id, "Resolved contradiction missing contradiction_resolution_evidence", "Reference evidence supporting the resolution", False))
            for evd_id in resolution_evidence:
                if evd_id not in self.objects or self.objects[evd_id].get("type") != "evidence":
                    self.errors.append(ValidationError("PHANTOM-003", "error", claim_id, f"Contradiction resolution references non-existent evidence '{evd_id}'", "Create evidence object or correct the reference", False))

        if claim.get("status") == "system_flagged_for_review":
            cascade_events = [e for e in self.events if e.get("type") == "cascade_trigger_event" and claim_id in e.get("affected_object_ids", [])]
            if not cascade_events:
                self.errors.append(ValidationError("CASCADE-001", "error", claim_id, "Claim has status 'system_flagged_for_review' but no cascade_trigger_event", "Add cascade_trigger_event or change status to 'under_review'", False))

        atomicity_events = [e for e in self.events if e.get("type") == "assessment_event" and e.get("action") == "atomicity_verification" and e.get("target_object_id") == claim_id]
        if not atomicity_events:
            self.errors.append(ValidationError("ATOMICITY-001", "error", claim_id, "Claim lacks a human atomicity_verification event", "Add assessment_event confirming the claim contains only one discrete assertion", False))

        if claim_category == "meta_state":
            if epistemic == "unknown" or promotion in ["accepted", "canonical"]:
                self.errors.append(ValidationError("METACLAIM-001", "error", claim_id, "Meta-claims about establishability cannot be 'unknown' or promoted", "Rewrite as a world-state claim or downgrade to observation", False))

    def _validate_diagnostic(self, diag: dict):
        diag_id = diag["id"]
        diag_epistemic = diag.get("epistemic_status")
        lattice = {"proposed": 0, "unknown": 1, "unresolved": 2, "contested": 3, "supported": 4, "known": 5}
        material_claims = [sc["claim_id"] for sc in diag.get("supporting_claims", []) if sc.get("materiality")]
        if not material_claims:
            self.errors.append(ValidationError("DIAG-001", "error", diag_id, "Diagnostic has no material supporting claims", "Mark at least one supporting claim as material", False))
            return
        min_level = min(lattice.get(self.objects.get(cid, {}).get("epistemic_status"), -1) for cid in material_claims)
        if lattice.get(diag_epistemic, -1) > min_level:
            self.errors.append(ValidationError("SCOPE-001", "error", diag_id, f"Diagnostic epistemic_status '{diag_epistemic}' exceeds weakest material claim", f"Downgrade diagnostic to at most '{list(lattice.keys())[min_level]}'", False))

    def _validate_observation(self, observation: dict):
        observation_id = observation.get("id", "<missing-id>")
        evidence_ids = observation.get("related_evidence", [])
        if not evidence_ids:
            self.errors.append(ValidationError("OBSERVATION-001", "error", observation_id,
                "Observation has no linked evidence", "Link the evidence from which the preliminary interpretation was derived", False))
        for evidence_id in evidence_ids:
            if evidence_id not in self.objects or self.objects[evidence_id].get("type") != "evidence":
                self.errors.append(ValidationError("OBSERVATION-002", "error", observation_id,
                    f"Observation references missing or non-evidence object '{evidence_id}'",
                    "Create the evidence object or correct related_evidence", False))
        if any(key in observation for key in ("promotion_stage", "epistemic_status", "verification_level")):
            self.errors.append(ValidationError("OBSERVATION-003", "error", observation_id,
                "Observation contains claim-state or promotion fields; observations cannot enter the promotion ladder",
                "Keep claim-state dimensions on a separate claim object", False))

    def _validate_verification_event(self, event: dict):
        event_id = event.get("event_id", "<missing-event-id>")
        target_id = event.get("claim_id") or event.get("target_object_id")
        target = self.objects.get(target_id) if target_id else None
        declared_type = event.get("target_object_type")

        # PL-307 verification events may document examination of either a claim
        # or its underlying evidence. Do not misclassify a valid evidence-targeted
        # source-confirmation event as a dangling claim reference.
        expected_type = declared_type or ("claim" if event.get("claim_id") else "claim")
        if (not target_id or target is None
                or target.get("type") != expected_type):
            self.errors.append(ValidationError("VERIFICATION-EVENT-001", "error", event_id,
                f"Verification event target '{target_id}' is missing or is not a '{expected_type}' object",
                "Create the target object or correct target_object_id/target_object_type", False))
        if not str(event.get("actor", "")).strip():
            self.errors.append(ValidationError("VERIFICATION-EVENT-002", "error", event_id,
                "Verification event has no actor identity",
                "Record the human or system actor responsible for this event", False))

    def _validate_evidence(self, evd: dict):
        source = self.objects.get(evd.get("source_id"))
        if not source or source.get("type") != "source":
            self.errors.append(ValidationError("PHANTOM-001", "error", evd["id"], f"Evidence references non-existent source '{evd.get('source_id')}'", "Create source object or correct source_id reference", False))
            return
        if source.get("retrieved") is not True:
            self.errors.append(ValidationError("PROVENANCE-003", "error", evd["id"],
                f"Evidence points to source '{source['id']}' that is not marked retrieved",
                "Retrieve and preserve usable source content before treating this record as evidence", False))
        content = str(evd.get("extracted_content", "")).strip().lower()
        location = str(evd.get("location", "")).strip().lower()
        placeholder_markers = ("placeholder", "to be inserted", "pending retrieval",
                                "pending extraction", "actual text", "not yet retrieved")
        if (not content or any(marker in content for marker in placeholder_markers)
                or location in {"", "pending", "tbd"}):
            self.errors.append(ValidationError("PROVENANCE-004", "error", evd["id"],
                "Evidence content or locator is a placeholder rather than an inspectable source excerpt",
                "Replace placeholder text with a faithful excerpt and precise source locator; do not count placeholders as evidence", False))
        source_hash = source.get("document_hash")
        evidence_hash = evd.get("document_hash")
        if source_hash and evidence_hash != source_hash:
            self.errors.append(ValidationError("PROVENANCE-001", "error", evd["id"], "Evidence document_hash does not match its source document_hash", "Use the hash of the exact source version from which the evidence was extracted", False))
        if not source_hash and evidence_hash:
            self.errors.append(ValidationError("PROVENANCE-002", "error", evd["id"], "Evidence has a document_hash while its source has no document_hash", "Hash and record the source artifact, or set evidence document_hash to null", False))

    def _validate_source(self, src: dict):
        if src.get("retrieved") and not src.get("retrieval_method"):
            self.errors.append(ValidationError("SOURCE-002", "error", src["id"], "Retrieved source missing retrieval_method", "Record how the source was obtained", False))
        if src.get("retrieved") and src.get("source_format") == "pdf" and src.get("primary_secondary") == "primary" and not src.get("document_hash"):
            self.errors.append(ValidationError("SOURCE-003", "error", src["id"], "Retrieved primary PDF missing document_hash", "Hash the exact retrieved PDF bytes", False))
        if src.get("document_hash") is not None and not re.fullmatch(r"sha256:[a-f0-9]{64}", str(src.get("document_hash"))):
            self.errors.append(ValidationError("SOURCE-004", "error", src["id"], "document_hash is not a valid SHA-256 value", "Use sha256: followed by 64 lowercase hexadecimal characters", False))

    def _validate_evidence_gap(self, gap: dict):
        gap_id = gap["id"]
        claim_id = gap.get("related_claim_id")
        protocol_id = gap.get("search_protocol_id")
        if claim_id and (claim_id not in self.objects or self.objects[claim_id].get("type") != "claim"):
            self.errors.append(ValidationError("GAP-001", "error", gap_id, f"Evidence gap references non-existent claim '{claim_id}'", "Create claim object or correct related_claim_id", False))
        if protocol_id and protocol_id not in self.objects:
            self.errors.append(ValidationError("GAP-002", "error", gap_id, f"Evidence gap references non-existent search protocol '{protocol_id}'", "Create protocol object or correct search_protocol_id", False))
        if gap.get("search_result") in ["exhausted", "confirmed_absent"] and not gap.get("search_performed"):
            self.errors.append(ValidationError("GAP-003", "error", gap_id, "Search result indicates a completed search but search_performed is false", "Record the search as performed or use pending", False))
        result_evidence = gap.get("result_evidence", [])
        for evd_id in result_evidence:
            if evd_id not in self.objects or self.objects[evd_id].get("type") != "evidence":
                self.errors.append(ValidationError("GAP-005", "error", gap_id, f"Evidence gap references non-existent evidence '{evd_id}'", "Create the evidence object or correct result_evidence", False))
        if gap.get("search_result") == "confirmed_absent":
            if not gap.get("absence_basis"):
                self.errors.append(ValidationError("GAP-004", "error", gap_id, "confirmed_absent requires an absence_basis", "Cite the evidence establishing that the material is absent", False))
            if not result_evidence:
                self.errors.append(ValidationError("GAP-006", "error", gap_id, "confirmed_absent requires at least one result_evidence reference", "Link the source evidence that establishes the absence", False))

    def _validate_mechanism(self, mech: dict):
        mech_id = mech["id"]
        if mech.get("effective_from") and mech.get("effective_to"):
            if mech["effective_from"] > mech["effective_to"]:
                self.errors.append(ValidationError("MECH-001", "error", mech_id, "effective_from is after effective_to", "Correct the dates", False))

    def _validate_dependency(self, dep: dict):
        dep_id = dep["id"]
        if dep.get("source_node_id") and dep["source_node_id"] not in self.objects:
            self.errors.append(ValidationError("DEP-001", "error", dep_id, f"Dependency references non-existent source node '{dep.get('source_node_id')}'", "Create source node or correct ID", False))
        if dep.get("target_node_id") and dep["target_node_id"] not in self.objects:
            self.errors.append(ValidationError("DEP-002", "error", dep_id, f"Dependency references non-existent target node '{dep.get('target_node_id')}'", "Create target node or correct ID", False))

    def _validate_transition(self, trans: dict):
        trans_id = trans["id"]
        if trans.get("target_node_id") and trans["target_node_id"] not in self.objects:
            self.errors.append(ValidationError("TRANS-001", "error", trans_id, f"Transition references non-existent target node '{trans.get('target_node_id')}'", "Create target node or correct ID", False))
        if trans.get("sequence_order") is not None and trans["sequence_order"] < 1:
            self.errors.append(ValidationError("TRANS-002", "error", trans_id, "sequence_order must be >= 1", "Update sequence order", False))

    def _validate_cascade_integrity(self):
        for event in self.events:
            if event.get("type") == "cascade_trigger_event":
                trigger_src = event.get("trigger_source_id")
                if trigger_src and trigger_src not in self.objects:
                    self.errors.append(ValidationError("CASCADE-002", "error", event.get("event_id"), f"Cascade trigger references non-existent object '{trigger_src}'", "Correct trigger_source_id", False))

    def report(self) -> str:
        if not self.errors: return "✓ All validation rules passed"
        lines = [f"✗ {len(self.errors)} validation error(s) found:\n"]
        for err in self.errors:
            lines.extend([f"[{err.rule_code}] {err.object_id}", f"  Reason: {err.reason}", f"  Remediation: {err.remediation}", f"  Override allowed: {err.override_allowed}", ""])
        return "\n".join(lines)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Validate Loom research records against PL-307 v1.0.")
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path("."))
    parser.add_argument("--package", type=Path,
                        help="Validate an extracted package directory against this repository's schemas.")
    args = parser.parse_args()
    validator = LoomValidator(args.repo_root)
    validator.load_repository(package_root=args.package)
    errors = validator.validate_all()
    print(validator.report())
    sys.exit(1 if errors else 0)
