#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Validate the two non-substitutable evidence axes of a supplied assessment.

The axes are closed enumerations and never substitute for one another. In this
timeless release ``authority_valid_production`` is unmintable, because minting it
requires live verifier output and this release contains no live verifier.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CONTENT_AUTHORITY = [
    "published_scholarly_claim",
    "wulf_approved_public_architecture",
    "tagged_public_reference_implementation",
    "model_advisory_review",
    "no_public_evidence",
]

OPERATIONAL_MATURITY = [
    "candidate_engineering",
    "public_prelaunch_observation",
    "accepted_release",
    "authority_valid_production",
    "independently_verified_external_adoption",
    "no_public_evidence",
]

UNMINTABLE = {
    "authority_valid_production":
        "authority_valid_production_requires_live_verifier_absent_in_timeless_release",
}


def check(record: dict) -> list[str]:
    errors: list[str] = []
    authority = record.get("contentAuthority")
    if not isinstance(authority, list) or not authority:
        errors.append("content_authority_must_be_a_non_empty_list")
    else:
        for value in authority:
            if value not in CONTENT_AUTHORITY:
                errors.append("content_authority_not_in_closed_enumeration")
    maturity = record.get("operationalMaturity")
    if maturity not in OPERATIONAL_MATURITY:
        errors.append("operational_maturity_not_in_closed_enumeration")
    elif maturity in UNMINTABLE:
        errors.append(UNMINTABLE[maturity])
    if record.get("asOf") is None:
        errors.append("as_of_is_mandatory_on_every_assessment")
    if record.get("sourceSnapshotDate") is None:
        errors.append("source_snapshot_date_is_mandatory_on_every_assessment")
    if record.get("liveStateAsserted") is not False:
        errors.append("live_state_must_never_be_asserted")
    if record.get("sourceClass") == "unpublished_manuscript_derived" and (
        "published_scholarly_claim" in (authority or [])
    ):
        errors.append("unpublished_manuscript_never_upgrades_content_authority")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", required=True, type=Path)
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding="utf-8"))
    errors = check(record)
    print(json.dumps({"ok": not errors, "errors": errors}, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
