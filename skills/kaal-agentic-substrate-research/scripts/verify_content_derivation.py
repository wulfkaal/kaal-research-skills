#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Re-derive the candidate content from the Wulf-approved source bytes, offline.

The approved basis under ``references/authority-basis/`` is byte-identical to the
bytes Wulf approved. This script recomputes the derived claim set, concept map,
and architecture record from that basis, applying only the closed transform list,
and fails closed on any drift.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "references"

ALLOWED_TRANSFORMS = [
    "release_identifier_advance",
    "eligible_claim_authority_status_and_release_eligibility_activation",
    "mandatory_concept_status_activation",
    "architecture_status_projection",
    "noncounting_claim_reference_removal",
    "live_authority_pointer_retirement",
]

INELIGIBLE_KINDS = {"limitation", "live-authority-pointer"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stable(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def jsonl(value: list) -> str:
    return "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in value)


def derive(basis_claims: list[dict], basis_concepts: dict, basis_arch: dict, release_id: str,
           architecture_release_id: str) -> tuple[list[dict], dict, dict, list[str]]:
    eligible: list[str] = []
    claims: list[dict] = []
    for record in basis_claims:
        row = dict(record)
        row["releaseId"] = release_id
        if record.get("kind") not in INELIGIBLE_KINDS and (
            record.get("proposedContentAuthority") == "wulf_approved_public_architecture"
        ):
            row["contentAuthority"] = record["proposedContentAuthority"]
            row["status"] = "active"
            row["publicReleaseEligible"] = True
            eligible.append(record["claimId"])
        elif record.get("kind") == "live-authority-pointer":
            row["status"] = "retired_live_authority_out_of_scope_in_timeless_release"
            row["publicReleaseEligible"] = False
        claims.append(row)
    keep = set(eligible)

    concepts = json.loads(json.dumps(basis_concepts))
    concepts["releaseId"] = release_id
    for concept in concepts.get("concepts", []):
        if concept.get("definitionStatus") == "candidate_pending_wulf_approval":
            concept["definitionStatus"] = "wulf_approved_public_architecture"

    arch = json.loads(json.dumps(basis_arch))
    arch["architectureReleaseId"] = architecture_release_id
    arch["status"] = "wulf_approved_public_architecture"
    arch["limitations"] = [
        "Architecture prose and eligible claims are Wulf-approved public architecture in this"
        " private candidate; publication remains unauthorized.",
    ] + [row for row in basis_arch.get("limitations", [])[1:]]
    for field in ("components", "invariants", "flows", "actors"):
        rows = []
        for entry in arch.get(field, []):
            filtered = [cid for cid in entry.get("claimIds", []) if cid in keep]
            if not filtered:
                continue
            entry = dict(entry)
            entry["claimIds"] = filtered
            rows.append(entry)
        arch[field] = rows
    return claims, concepts, arch, eligible


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--references", type=Path, default=BASE)
    args = parser.parse_args()
    base = args.references
    ab = base / "authority-basis"
    receipt = json.loads((base / "content-authority-derivation.json").read_text(encoding="utf-8"))

    errors: list[str] = []
    for key, name in (("architecture", "architecture.approved-source.json"),
                      ("claims", "claims.approved-source.jsonl"),
                      ("conceptMap", "concept-map.approved-source.json")):
        if digest(ab / name) != receipt["approvedBasisSha256"][key]:
            errors.append("approved_basis_drift:" + key)
    if sorted(receipt["allowedTransforms"]) != sorted(ALLOWED_TRANSFORMS):
        errors.append("transform_list_drift")

    basis_claims = [
        json.loads(line)
        for line in (ab / "claims.approved-source.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    basis_concepts = json.loads((ab / "concept-map.approved-source.json").read_text(encoding="utf-8"))
    basis_arch = json.loads((ab / "architecture.approved-source.json").read_text(encoding="utf-8"))
    claims, concepts, arch, eligible = derive(
        basis_claims, basis_concepts, basis_arch,
        receipt["releaseId"], receipt["architectureReleaseId"],
    )
    if len(eligible) != receipt["eligibleClaimCount"]:
        errors.append("eligible_claim_count_drift")
    recomputed = {
        "claims": hashlib.sha256(jsonl(claims).encode("utf-8")).hexdigest(),
        "conceptMap": hashlib.sha256(stable(concepts).encode("utf-8")).hexdigest(),
        "architecture": hashlib.sha256(stable(arch).encode("utf-8")).hexdigest(),
    }
    for key, name in (("claims", "claims.candidate.jsonl"),
                      ("conceptMap", "concept-map.json"),
                      ("architecture", "architecture.json")):
        shipped = digest(base / name)
        if shipped != recomputed[key]:
            errors.append("derived_content_drift:" + key)
        if shipped != receipt["derivedSha256"][key]:
            errors.append("derivation_receipt_drift:" + key)
    print(json.dumps({
        "ok": not errors,
        "eligibleClaimCount": len(eligible),
        "recomputed": recomputed,
        "errors": sorted(errors),
    }, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
