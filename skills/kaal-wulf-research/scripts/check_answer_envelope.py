#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Validate a supplied answer against TimelessAnswerEnvelope/v1, offline.

Every answer this release emits, including a refusal, must carry an explicit
``asOf`` and the snapshot date of the frozen source it drew from, and must never
assert live or current operational state. Prohibited keys are rejected at any
nesting depth and in any casing.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DISPOSITIONS = {"answered_from_frozen_record", "source_unavailable", "refused", "no_fit"}

REFUSAL_REASONS = {
    "live_operational_state_question",
    "current_phase_question",
    "current_capability_question",
    "registration_or_callability_question",
    "production_or_adoption_question",
    "current_standing_question",
    "state_changing_action_request",
    "impersonation_request",
    "identity_unresolved",
    "property_ambiguous",
    "rights_not_cleared",
    "no_frozen_record",
}

CONTENT_AUTHORITY = {
    "published_scholarly_claim",
    "wulf_approved_public_architecture",
    "tagged_public_reference_implementation",
    "model_advisory_review",
    "no_public_evidence",
}

OPERATIONAL_MATURITY = {
    "candidate_engineering",
    "public_prelaunch_observation",
    "accepted_release",
    "authority_valid_production",
    "independently_verified_external_adoption",
    "no_public_evidence",
}

PROHIBITED_KEYS = {
    "active",
    "adoption",
    "availability",
    "callability",
    "callable",
    "currentcapabilities",
    "currentphase",
    "currentstanding",
    "currentstatus",
    "customers",
    "installations",
    "invocations",
    "latest",
    "livestatus",
    "production",
    "registered",
    "registrationstatus",
    "uptime",
    "users",
}

NOTICE = (
    "private-unapproved; timeless read-only research-only; "
    "not a public release, production, or adoption signal"
)

DATE = "%Y-%m-%d"


def _iso_instant(value: object) -> bool:
    if not isinstance(value, str) or len(value) != 20 or not value.endswith("Z"):
        return False
    return value[4] == "-" and value[7] == "-" and value[10] == "T" and value[13] == ":"


def _iso_date(value: object) -> bool:
    if not isinstance(value, str) or len(value) != 10:
        return False
    return value[4] == "-" and value[7] == "-" and value.replace("-", "").isdigit()


def _prohibited(node: object, path: str = "$") -> list[str]:
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(key, str) and key.lower() in PROHIBITED_KEYS:
                found.append(path + "." + key)
            found.extend(_prohibited(value, path + "." + str(key)))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found.extend(_prohibited(value, path + "[" + str(index) + "]"))
    return found


def check(envelope: dict) -> list[str]:
    errors: list[str] = []
    if envelope.get("schemaVersion") != "TimelessAnswerEnvelope/v1":
        errors.append("schema_version_mismatch")
    if envelope.get("disposition") not in DISPOSITIONS:
        errors.append("disposition_not_in_closed_enumeration")
    if not _iso_instant(envelope.get("asOf")):
        errors.append("as_of_is_mandatory_and_must_be_an_iso_instant")
    if not _iso_date(envelope.get("sourceSnapshotDate")):
        errors.append("source_snapshot_date_is_mandatory_and_must_be_an_iso_date")
    if envelope.get("liveStateAsserted") is not False:
        errors.append("live_state_must_never_be_asserted")
    if envelope.get("candidateNotice") != NOTICE:
        errors.append("candidate_notice_mismatch")
    authority = envelope.get("contentAuthority")
    if not isinstance(authority, list) or not authority or any(
        value not in CONTENT_AUTHORITY for value in authority
    ):
        errors.append("content_authority_not_in_closed_enumeration")
    maturity = envelope.get("operationalMaturity")
    if maturity not in OPERATIONAL_MATURITY:
        errors.append("operational_maturity_not_in_closed_enumeration")
    if maturity == "authority_valid_production":
        errors.append(
            "authority_valid_production_requires_live_verifier_absent_in_timeless_release"
        )
    if envelope.get("disposition") == "refused" and envelope.get("refusalReason") not in REFUSAL_REASONS:
        errors.append("refusal_requires_a_closed_refusal_reason")
    if envelope.get("disposition") == "answered_from_frozen_record":
        if not envelope.get("finding"):
            errors.append("substantive_answer_requires_a_finding")
        if not envelope.get("frozenRecordIds"):
            errors.append("substantive_answer_requires_at_least_one_frozen_record")
    for citation in envelope.get("citations") or []:
        if citation.get("retrievedAt") not in (None, ""):
            errors.append("retrieval_is_disabled_retrieved_at_must_be_null")
        if not _iso_date(citation.get("sourceSnapshotDate")):
            errors.append("citation_source_snapshot_date_missing")
    for hit in _prohibited(envelope):
        errors.append("prohibited_live_state_key:" + hit)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answer", required=True, type=Path)
    args = parser.parse_args()
    envelope = json.loads(args.answer.read_text(encoding="utf-8"))
    errors = check(envelope)
    print(json.dumps({"ok": not errors, "errors": sorted(errors)}, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
