#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Read one frozen claim record from the bundled record set. No network.

The name is historical: this reads a local frozen file. There is no retrieval
path, no host, and no socket anywhere in this release.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "references" / "claims.candidate.jsonl"


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim-id", required=True)
    parser.add_argument("--claims", type=Path, default=DEFAULT)
    args = parser.parse_args()
    for record in load(args.claims):
        if record.get("claimId") == args.claim_id:
            record = dict(record)
            record["retrievedAt"] = None
            record["liveStateAsserted"] = False
            print(json.dumps(record, indent=2, sort_keys=True))
            return 0
    print(json.dumps({
        "disposition": "source_unavailable",
        "refusalReason": "no_frozen_record",
        "claimId": args.claim_id,
        "liveStateAsserted": False,
    }, indent=2, sort_keys=True))
    return 1


if __name__ == "__main__":
    sys.exit(main())
