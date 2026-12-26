#!/usr/bin/env python3
"""Offline integrity test suite for NOTICE private pair 65/83 real-ZIP verification pack."""

from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
REPORT_PATH = PACK_DIR / "notice-private-pair-65-of-83-verification.json"
CSV_PATH = PACK_DIR / "remaining-18-missing-slots.csv"
README_PATH = PACK_DIR / "README.md"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class TestNoticePrivatePair65(unittest.TestCase):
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
        self.assertEqual(p["originalBaselinePrivatePairs"], 22)
        self.assertEqual(p["musePriorSnapshotPrivatePairs"], 52)
        self.assertEqual(p["newlyVerifiedFrom61Group"], 43)
        self.assertEqual(p["verifiedPrivatePairsTotal"], 65)
        self.assertEqual(p["incrementFromMuse52"], 13)
        self.assertEqual(p["incrementFromBaseline22"], 43)
        self.assertEqual(p["remainingMissingSlots"], 18)
        self.assertEqual(p["originalBaselinePrivatePairs"] + p["newlyVerifiedFrom61Group"], p["verifiedPrivatePairsTotal"])
        self.assertEqual(p["verifiedPrivatePairsTotal"] + p["remainingMissingSlots"], p["totalNoticeSlots"])

    def test_all_43_records_cryptographically_verified(self) -> None:
        records = self.report["newlyVerified43PrivatePairs"]
        self.assertEqual(len(records), 43)
        seen_slots = set()
        total_deltas = 0
        for r in records:
            slot = r["slot"]
            self.assertNotIn(slot, seen_slots)
            seen_slots.add(slot)
            self.assertEqual(r["readbackMode"], "BUILD_COMPARE")
            self.assertTrue(r["sameRunZipShaMatch"], f"ZIP SHA mismatch on {slot}")
            self.assertTrue(r["readbackNoticeMembersAllMatched"], f"readback notice member mismatch on {slot}")
            self.assertTrue(r["deltaAllMatched"], f"delta mismatch on {slot}")
            self.assertRegex(r["zipSha256"], SHA256_RE)
            self.assertRegex(r["readbackSha256"], SHA256_RE)
            self.assertEqual(r["zipSha256"], r["readbackReportedZipSha256"])
            self.assertEqual(r["zipBytes"], r["readbackReportedZipBytes"])
            self.assertEqual(r["deltaCount"], len(r["deltaChecks"]))
            self.assertEqual(r["deltaMatched"], r["deltaCount"])
            for dc in r["deltaChecks"]:
                self.assertTrue(dc["match"], f"delta member mismatch on {slot} {dc['member']}")
                self.assertRegex(dc["expectedSha256"], SHA256_RE)
                self.assertRegex(dc["actualSha256"], SHA256_RE)
                self.assertEqual(dc["expectedSha256"], dc["actualSha256"])
                self.assertEqual(dc["expectedBytes"], dc["actualBytes"])
                total_deltas += 1

        vs = self.report["verificationSummary"]
        self.assertEqual(vs["sameRunZipShaAndBytesMatched"], 43)
        self.assertEqual(vs["readbackNoticeMembersMatched"], 43)
        self.assertEqual(vs["pr601Pr815DeltaSlotsAllMatched"], 43)
        self.assertEqual(vs["pr601Pr815DeltaMembersMatched"], total_deltas)
        self.assertEqual(vs["pr601Pr815DeltaMembersTotal"], 85)
        self.assertEqual(vs["mismatches"], 0)

    def test_remaining_18_csv_matches_json_and_disjoint_from_43(self) -> None:
        missing_json = self.report["remainingMissingBreakdown"]["slots"]
        self.assertEqual(len(missing_json), 18)
        self.assertEqual(len(self.csv_rows), 18)

        json_slots = [m["slot"] for m in missing_json]
        csv_slots = [r["slot"] for r in self.csv_rows]
        self.assertEqual(json_slots, csv_slots)

        verified_slots = {r["slot"] for r in self.report["newlyVerified43PrivatePairs"]}
        self.assertTrue(verified_slots.isdisjoint(set(json_slots)))

        eligible_cnt = sum(1 for m in missing_json if m["prerequisitePr"] == "#817")
        pr827_cnt = sum(1 for m in missing_json if m["prerequisitePr"] == "#827")
        self.assertEqual(eligible_cnt, 3)
        self.assertEqual(pr827_cnt, 15)

    def test_readme_exists_and_references_key_counts(self) -> None:
        text = README_PATH.read_text(encoding="utf-8")
        self.assertIn("52/83 → 65/83", text)
        self.assertIn("85/85", text)
        self.assertIn("43/43", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
