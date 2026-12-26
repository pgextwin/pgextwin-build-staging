#!/usr/bin/env python3
"""Offline integrity test suite for NOTICE-83 sidecar direct inputs pack (0/83 -> 15/83 READY)."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "notice-83-sidecar-direct-inputs.json"
CSV_PATH = PACK_DIR / "notice-83-sidecar-direct-inputs.csv"
README_PATH = PACK_DIR / "README.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class TestNotice83SidecarDirectInputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))

    def test_governance_and_zero_formal_closure(self) -> None:
        gov = self.data["governance"]
        self.assertEqual(gov["formalBindingCount"], 0)
        self.assertEqual(gov["finalProductionNoticeClosure"], "0/83")
        self.assertEqual(gov["sidecarActualClosure"], "0/83")
        self.assertFalse(gov["workflowDispatched"])
        self.assertFalse(gov["prMerged"])
        self.assertFalse(gov["signed"])
        self.assertFalse(gov["published"])
        self.assertTrue(gov["zeroFabricationEnforced"])

    def test_exact_83_slots_and_15_ready_68_not_ready(self) -> None:
        slots = self.data["slots"]
        self.assertEqual(len(slots), 83)
        self.assertEqual(len(self.csv_rows), 83)

        ready = [s for s in slots if s["readyForImmediateSidecarApply"]]
        not_ready = [s for s in slots if not s["readyForImmediateSidecarApply"]]
        self.assertEqual(len(ready), 15)
        self.assertEqual(len(not_ready), 68)

        p = self.data["progress"]
        self.assertEqual(p["totalSlots"], 83)
        self.assertEqual(p["readyBefore"], 0)
        self.assertEqual(p["readyAfter"], 15)
        self.assertEqual(p["increment"], 15)
        self.assertEqual(p["notReadyCount"], 68)
        self.assertEqual(p["formalClosureCount"], 0)

    def test_all_15_ready_slots_have_complete_cryptographic_inputs(self) -> None:
        ready = [s for s in self.data["slots"] if s["readyForImmediateSidecarApply"]]
        self.assertEqual(len(ready), 15)
        self.assertEqual(sorted({s["extension"] for s in ready}), ["h3", "orafce", "pg_stat_monitor"])
        for s in ready:
            self.assertEqual(s["readyStatus"], "READY_FOR_IMMEDIATE_SIDECAR_APPLY")
            self.assertTrue(s["embeddedPackageInfoStandard"])
            self.assertRegex(s["targetZipSha256"], SHA256_RE)
            self.assertGreater(s["targetZipBytes"], 0)
            expected_line = f"{s['targetZipSha256']}  {s['localZipName']}\n"
            self.assertEqual(s["expectedSha256SidecarContent"], expected_line)
            expected_hash = hashlib.sha256(expected_line.encode("utf-8")).hexdigest()
            self.assertEqual(s["expectedSha256SidecarSha256"], expected_hash)
            self.assertEqual(s["spdxExpectedRootSha256"], s["targetZipSha256"])
            self.assertIsNone(s["missingInput"])

    def test_all_68_not_ready_slots_have_null_target_fields_and_missing_input(self) -> None:
        not_ready = [s for s in self.data["slots"] if not s["readyForImmediateSidecarApply"]]
        self.assertEqual(len(not_ready), 68)
        for s in not_ready:
            self.assertEqual(s["readyStatus"], "NOT_READY_MISSING_STANDARD_PACKAGE_INFO")
            self.assertFalse(s["embeddedPackageInfoStandard"])
            self.assertIsNone(s["targetZipSha256"])
            self.assertIsNone(s["targetZipBytes"])
            self.assertIsNone(s["expectedSha256SidecarContent"])
            self.assertIsNone(s["expectedSha256SidecarSha256"])
            self.assertIsNone(s["spdxExpectedRootSha256"])
            self.assertIsNone(s["spdxFileSha256"])
            self.assertTrue(isinstance(s["missingInput"], str) and len(s["missingInput"]) > 20)

    def test_json_csv_parity(self) -> None:
        for j, c in zip(self.data["slots"], self.csv_rows):
            self.assertEqual(j["slot"], c["slot"])
            self.assertEqual(j["readyStatus"], c["readyStatus"])
            self.assertEqual(str(j["readyForImmediateSidecarApply"]), c["readyForImmediateSidecarApply"])
            self.assertEqual(j["sha256SidecarName"], c["sha256SidecarName"])
            self.assertEqual(j["spdxSidecarName"], c["spdxSidecarName"])
            self.assertEqual("" if j["targetZipSha256"] is None else j["targetZipSha256"], c["targetZipSha256"])

    def test_readme_references_15_of_83_and_zero_formal(self) -> None:
        text = README_PATH.read_text(encoding="utf-8")
        self.assertIn("0/83 → 15/83", text)
        self.assertIn("68/83", text)
        self.assertIn("0/83", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
