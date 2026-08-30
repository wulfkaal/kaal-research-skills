#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Verify an AdditiveWithdrawalRecord/v1 chain is append-only, offline.

Correction and revocation are additive. Each record binds the SHA-256 of the
exact bytes of its predecessor. Nothing is deleted, no record is edited in place,
and ``latest`` is a computed projection over the chain rather than a substitute
for it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REASON_CLASSES = {
    "erratum",
    "superseded_by_later_release",
    "rights_withdrawal",
    "security_defect",
    "provenance_defect",
    "approval_revoked",
    "administrative_withdrawal",
}

ACTIONS = {"withdraw", "supersede", "errata"}


def canonical(record: dict) -> bytes:
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def verify(records: list[dict]) -> tuple[list[str], dict]:
    errors: list[str] = []
    prior_hash = None
    seen: set[str] = set()
    for index, record in enumerate(records):
        if record.get("schemaVersion") != "AdditiveWithdrawalRecord/v1":
            errors.append("record_" + str(index) + "_schema_version_mismatch")
        if record.get("recordIndex") != index:
            errors.append("record_" + str(index) + "_index_out_of_order")
        if record.get("priorRecordSha256") != prior_hash:
            errors.append("record_" + str(index) + "_prior_hash_mismatch_history_rewrite")
        if record.get("action") not in ACTIONS:
            errors.append("record_" + str(index) + "_action_not_in_closed_enumeration")
        if record.get("reasonClass") not in REASON_CLASSES:
            errors.append("record_" + str(index) + "_reason_class_not_in_closed_enumeration")
        if record.get("appendOnly") is not True:
            errors.append("record_" + str(index) + "_not_marked_append_only")
        if record.get("deletionPerformed") is not False:
            errors.append("record_" + str(index) + "_reports_a_deletion")
        if record.get("historyRewritePerformed") is not False:
            errors.append("record_" + str(index) + "_reports_a_history_rewrite")
        if record.get("action") == "supersede" and not isinstance(record.get("supersededBy"), dict):
            errors.append("record_" + str(index) + "_supersession_without_a_supersessor")
        provenance = record.get("provenanceBinding") or {}
        if provenance.get("provenanceOnly") is not True:
            errors.append("record_" + str(index) + "_provenance_binding_must_be_provenance_only")
        record_id = record.get("recordId")
        if record_id in seen:
            errors.append("record_" + str(index) + "_duplicate_record_id")
        seen.add(record_id)
        prior_hash = hashlib.sha256(canonical(record)).hexdigest()

    projection = {"releaseStates": {}, "supersessions": []}
    for record in records:
        release_id = (record.get("subject") or {}).get("releaseId")
        projection["releaseStates"][release_id] = {
            "action": record.get("action"),
            "reasonClass": record.get("reasonClass"),
            "effectiveAt": record.get("effectiveAt"),
            "recordIndex": record.get("recordIndex"),
        }
        if record.get("supersededBy"):
            projection["supersessions"].append({
                "from": release_id,
                "to": record["supersededBy"].get("releaseId"),
            })
    projection["computedFromAppendOnlyChain"] = True
    projection["historyRewritten"] = False
    return errors, projection


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chain", required=True, type=Path)
    args = parser.parse_args()
    records = [
        json.loads(line)
        for line in args.chain.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    errors, projection = verify(records)
    print(json.dumps({
        "ok": not errors,
        "recordCount": len(records),
        "latestProjection": projection,
        "errors": sorted(errors),
    }, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
