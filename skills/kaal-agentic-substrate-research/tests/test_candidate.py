#!/usr/bin/env python3
# Offline, read-only. Standard library only. No network. No writes.
"""In-package self-checks for kaal-agentic-substrate-research. Run from the package root: python3 tests/test_candidate.py"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

PROHIBITED = {
    "currentphase", "currentstatus", "currentcapabilities", "currentstanding", "livestatus",
    "production", "adoption", "registered", "registrationstatus", "callable", "callability",
    "users", "customers", "installations", "invocations", "active", "latest", "uptime",
    "availability",
}


def load(name: str) -> dict:
    return json.loads((BASE / name).read_text(encoding="utf-8"))


class TestTimelessPackage(unittest.TestCase):
    def test_permission_manifest_denies_network_and_writes(self) -> None:
        manifest = load("permission-manifest.json")
        self.assertFalse(manifest["network"]["allowed"])
        self.assertEqual(manifest["network"]["hosts"], [])
        self.assertFalse(manifest["filesystemWrite"])
        self.assertFalse(manifest["shell"])
        self.assertIsNone(manifest["liveAuthorityObject"])
        self.assertEqual(manifest["liveRoutes"], [])
        self.assertEqual(manifest["runtimeSecrets"], [])
        self.assertFalse(manifest["publicationAuthorized"])
        self.assertFalse(manifest["attestationAuthorized"])
        self.assertFalse(manifest["signingAuthorized"])

    def test_refusal_policy_is_closed_and_fails_closed(self) -> None:
        policy = load("references/live-state-refusal-policy.json")
        self.assertTrue(policy["failClosed"])
        self.assertFalse(policy["liveRetrievalPermitted"])
        self.assertFalse(policy["networkFetchPermitted"])
        self.assertIn("asOf", policy["requiredFieldsOnEveryAnswer"])
        self.assertIn("sourceSnapshotDate", policy["requiredFieldsOnEveryAnswer"])
        self.assertIn("authority_valid_production", policy["unmintableValues"])

    def test_source_map_disables_retrieval(self) -> None:
        source_map = load("references/source-map.json")
        self.assertFalse(source_map["networkPolicy"]["retrievalPermitted"])
        self.assertEqual(source_map["networkPolicy"]["allowedHosts"], [])
        for source in source_map["sources"]:
            self.assertEqual(source["status"], "frozen_citation_pointer_only")

    def test_no_shipped_script_imports_a_network_module(self) -> None:
        banned = ("socket", "urllib", "http.client", "requests", "httpx", "ssl", "ftplib",
                  "smtplib", "telnetlib", "asyncio", "subprocess")
        for script in sorted((BASE / "scripts").glob("*.py")):
            text = script.read_text(encoding="utf-8")
            for module in banned:
                self.assertNotIn("import " + module, text, script.name)

    def test_no_prohibited_live_state_key_in_any_shipped_json(self) -> None:
        def walk(node: object) -> None:
            if isinstance(node, dict):
                for key, value in node.items():
                    self.assertNotIn(str(key).lower(), PROHIBITED, key)
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        for path in sorted(BASE.rglob("*.json")):
            walk(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
