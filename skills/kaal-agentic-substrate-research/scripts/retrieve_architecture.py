#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Read the frozen architecture record, or one component of it. No network."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "references" / "architecture.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--component-id", default=None)
    parser.add_argument("--architecture", type=Path, default=DEFAULT)
    args = parser.parse_args()
    architecture = json.loads(args.architecture.read_text(encoding="utf-8"))
    if args.component_id is None:
        print(json.dumps(architecture, indent=2, sort_keys=True))
        return 0
    for component in architecture.get("components", []):
        if component.get("componentId") == args.component_id:
            print(json.dumps(component, indent=2, sort_keys=True))
            return 0
    print(json.dumps({
        "disposition": "source_unavailable",
        "refusalReason": "no_frozen_record",
        "componentId": args.component_id,
        "liveStateAsserted": False,
    }, indent=2, sort_keys=True))
    return 1


if __name__ == "__main__":
    sys.exit(main())
