#!/usr/bin/env python3
"""Offline integrity test suite for NOTICE private pair 65/83 -> 70/83 (+5) delta verification pack."""

from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
REPORT_PATH = PACK_DIR / "notice-private-pair-delta-verification.json"
CSV_PATH = PACK_DIR / "remaining-missing-slots.csv"
README_PATH = PACK_DIR / "README.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class TestNoticePrivatePairDelta70(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))

    def test_governance_boundaries(self) -> None:
        gov = self.report["governance"]
        self.assertEqual(gov["formalBindingCount"], 0)
        self.assertEqual(gov["finalProductionNoticeClosure"], "0/83")
        self.assertFalse(gov["workflowDispatched"])
        self.assertFalse(gov["prMerged"])
        self.assertFalse(gov["signed"])
        self.assertFalse(gov["published"])

    def test_progress_arithmetic(self) -> None:
        p = self.report["progress"]
        self.assertEqual(p["totalNoticeSlots"], 83)
        self.assertEqual(p["priorVerifiedPrivatePairs"], 65)
        self.assertEqual(p["newlyVerifiedDeltaSlots"], 5)
        self.assertEqual(p["verifiedPrivatePairsTotal"], 70)
        self.assertEqual(p["remainingMissingSlots"], 13)
        self.assertEqual(p["priorVerifiedPrivatePairs"] + p["newlyVerifiedDeltaSlots"], p["verifiedPrivatePairsTotal"])
        self.assertEqual(p["verifiedPrivatePairsTotal"] + p["remainingMissingSlots"], p["totalNoticeSlots"])

    def test_all_5_delta_records_cryptographically_verified(self) -> None:
        records = self.report["newlyVerifiedDeltaRecords"]
        self.assertEqual(len(records), 5)
        expected_slots = ["orafce|15", "orafce|16", "pglogical|17", "pglogical|18", "pglogical|19"]
        self.assertEqual([r["slot"] for r in records], expected_slots)

        total_deltas = 0
        for r in records:
            self.assertEqual(r["readbackMode"], "BUILD_COMPARE")
            self.assertTrue(r["sameRunZipShaMatch"])
            self.assertTrue(r["readbackNoticeMembersAllMatched"])
            self.assertTrue(r["deltaAllMatched"])
            self.assertRegex(r["zipSha256"], SHA256_RE)
            self.assertRegex(r["readbackSha256"], SHA256_RE)
            self.assertEqual(r["zipSha256"], r["readbackReportedZipSha256"])
            self.assertEqual(r["zipBytes"], r["readbackReportedZipBytes"])
            self.assertEqual(r["deltaCount"], len(r["deltaChecks"]))
            self.assertEqual(r["deltaMatched"], r["deltaCount"])
            for dc in r["deltaChecks"]:
                self.assertTrue(dc["match"])
                self.assertRegex(dc["expectedSha256"], SHA256_RE)
                self.assertRegex(dc["actualSha256"], SHA256_RE)
                self.assertEqual(dc["expectedSha256"], dc["actualSha256"])
                self.assertEqual(dc["expectedBytes"], dc["actualBytes"])
                total_deltas += 1

        vs = self.report["deltaVerificationSummary"]
        self.assertEqual(vs["deltaSlotsChecked"], 5)
        self.assertEqual(vs["sameRunZipShaAndBytesMatched"], 5)
        self.assertEqual(vs["readbackNoticeMembersMatched"], 5)
        self.assertEqual(vs["pr601Pr815DeltaMembersMatched"], total_deltas)
        self.assertEqual(vs["pr601Pr815DeltaMembersTotal"], 7)
        self.assertEqual(vs["mismatches"], 0)

    def test_remaining_13_csv_matches_json_and_disjoint_from_delta(self) -> None:
        missing_json = self.report["remainingMissingSlots"]
        self.assertEqual(len(missing_json), 13)
        self.assertEqual(len(self.csv_rows), 13)
        self.assertEqual([m["slot"] for m in missing_json], [r["slot"] for r in self.csv_rows])
        delta_slots = {r["slot"] for r in self.report["newlyVerifiedDeltaRecords"]}
        self.assertTrue(delta_slots.isdisjoint({m["slot"] for m in missing_json}))

    def test_readme_references_70_of_83(self) -> None:
        text = README_PATH.read_text(encoding="utf-8")
        self.assertIn("65/83 → 70/83", text)
        self.assertIn("7/7", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
