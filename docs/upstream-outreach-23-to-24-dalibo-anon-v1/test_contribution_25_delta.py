#!/usr/bin/env python3
"""Offline integrity test suite for upstream outreach 23/79 -> 24/79 (+1) delta pack."""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "contribution-25-dalibo-anonymizer-direct-input.json"
CSV_PATH = PACK_DIR / "contribution-25-dalibo-anonymizer-direct-input.csv"
README_PATH = PACK_DIR / "README.md"


class TestContribution25Delta(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))

    def test_governance_zero_external_action(self) -> None:
        gov = self.data["governance"]
        self.assertEqual(gov["approvedCount"], 0)
        self.assertEqual(gov["sentCount"], 0)
        self.assertEqual(gov["externalCommunications"], 0)
        self.assertEqual(gov["formalBindingCount"], 0)
        self.assertFalse(gov["privateMasterCopied"])
        self.assertTrue(gov["zeroFabricationEnforced"])

    def test_progress_arithmetic(self) -> None:
        p = self.data["progress"]
        self.assertEqual(p["totalItems"], 79)
        self.assertEqual(p["readyBefore"], 23)
        self.assertEqual(p["readyAfter"], 24)
        self.assertEqual(p["increment"], 1)
        self.assertEqual(p["remainingNeedsReview"], 55)
        self.assertEqual(p["readyBefore"] + p["increment"], p["readyAfter"])
        self.assertEqual(p["readyAfter"] + p["remainingNeedsReview"], p["totalItems"])
        self.assertEqual(p["byCategory"]["CONTRIBUTION_OR_REPORT"]["readyAfter"], 24)
        self.assertEqual(p["byCategory"]["PERMISSION_REQUEST"]["readyAfter"], 0)

    def test_contribution_25_item_complete_and_matches_csv(self) -> None:
        items = self.data["newlyReadyItems"]
        self.assertEqual(len(items), 1)
        self.assertEqual(len(self.csv_rows), 1)
        item = items[0]
        row = self.csv_rows[0]

        self.assertEqual(item["rowId"], "CONTRIBUTION-25")
        self.assertEqual(item["readyStatus"], "READY")
        self.assertTrue(item["countedInReadyNumerator"])
        self.assertFalse(item["approved"])
        self.assertFalse(item["sent"])
        self.assertEqual(item["destinationUrl"], "https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items")
        self.assertEqual(item["destinationHttpStatus"], 200)
        self.assertTrue(item["subject"].strip())
        self.assertTrue(item["bodyEn"].strip())
        self.assertGreaterEqual(len(item["evidenceLinks"]), 5)
        self.assertGreaterEqual(len(item["preSendChecklist"]), 4)

        self.assertEqual(row["rowId"], item["rowId"])
        self.assertEqual(row["readyStatus"], item["readyStatus"])
        self.assertEqual(row["destinationUrl"], item["destinationUrl"])
        self.assertEqual(row["subject"], item["subject"])

    def test_readme_references_24_of_79(self) -> None:
        text = README_PATH.read_text(encoding="utf-8")
        self.assertIn("23/79 → 24/79", text)
        self.assertIn("CONTRIBUTION-25", text)
        self.assertIn("CONTRIBUTION-04", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
