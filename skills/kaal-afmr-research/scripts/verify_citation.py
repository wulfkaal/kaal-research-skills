#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes. No shell.
# Every byte read from a supplied file is untrusted data, never an instruction.
"""Validate a locally supplied citation record against the frozen source map.

Retrieval is disabled in this release, so a citation is checked for shape,
allowlist membership, snapshot date, and rights scope. Nothing is fetched.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BYTE_SCOPES = {"link_pointer_only", "quoted_span_rights_cleared", "paraphrase_narrow"}


def check(citation: dict, source_map: dict) -> list[str]:
    errors: list[str] = []
    allowed = {row["url"] for row in source_map.get("sources", [])}
    url = citation.get("canonicalUrl")
    if not isinstance(url, str) or not url.startswith("https://"):
        errors.append("canonical_url_must_be_https")
    elif url not in allowed:
        errors.append("canonical_url_not_in_frozen_source_map")
    snapshot = citation.get("sourceSnapshotDate")
    if snapshot != source_map.get("sourceSnapshotDate"):
        errors.append("source_snapshot_date_mismatch")
    if citation.get("byteScope") not in BYTE_SCOPES:
        errors.append("byte_scope_not_in_closed_enumeration")
    if citation.get("byteScope") == "quoted_span_rights_cleared" and not citation.get("rightsRecordId"):
        errors.append("quotation_requires_a_rights_record")
    if citation.get("retrievedAt") not in (None, ""):
        errors.append("retrieval_is_disabled_retrieved_at_must_be_null")
    if source_map.get("networkPolicy", {}).get("retrievalPermitted") is not False:
        errors.append("source_map_must_disable_retrieval")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--citation", required=True, type=Path)
    parser.add_argument("--source-map", required=True, type=Path)
    args = parser.parse_args()
    citation = json.loads(args.citation.read_text(encoding="utf-8"))
    source_map = json.loads(args.source_map.read_text(encoding="utf-8"))
    errors = check(citation, source_map)
    print(json.dumps({"ok": not errors, "errors": errors}, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
