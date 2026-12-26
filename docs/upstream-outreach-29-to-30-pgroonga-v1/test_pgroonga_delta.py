#!/usr/bin/env python3
"""Offline verification for HEAD-independent upstream outreach prep (pgroonga/pgroonga)."""
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "pgroonga-direct-input.json"
CSV_PATH = ROOT / "pgroonga-direct-input.csv"
README_PATH = ROOT / "README.md"


class TestPgroongaOutreachDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_and_governance(self):
        self.assertTrue(self.data["headIndependent"])
        p = self.data["progress"]
        self.assertEqual(p["totalItems"], 79)
        self.assertEqual(p["readyBeforeExcludingConcurrentPrs"], 25)
        self.assertEqual(p["readyBeforeIncludingPr960ToPr963"], 29)
        self.assertEqual(p["readyAfterIncludingPr960ToPr963"], 30)
        self.assertEqual(p["increment"], 1)
        self.assertEqual(p["remainingNeedsReview"], 49)
        self.assertEqual(p["byCategory"]["CONTRIBUTION_OR_REPORT"]["readyAfter"], 25)
        self.assertEqual(p["byCategory"]["PERMISSION_REQUEST"]["readyAfterIncludingPr960ToPr963"], 5)

        g = self.data["governance"]
        self.assertEqual(g["approvedCount"], 0)
        self.assertEqual(g["sentCount"], 0)
        self.assertEqual(g["externalCommunications"], 0)
        self.assertEqual(g["formalBindingCount"], 0)
        self.assertFalse(g["privateMasterCopied"])
        self.assertTrue(g["zeroFabricationEnforced"])
        self.assertTrue(g["noPersonalEmailPublished"])
        self.assertTrue(g["noCandidateHeadDependency"])

    def test_02_item_validity_and_disjoint_from_pr960_to_pr963(self):
        items = self.data["newlyReadyItems"]
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["rowId"], "PERMISSION-WATCH-PUBLIC-03")
        self.assertEqual(item["upstreamProject"], "pgroonga/pgroonga")
        self.assertEqual(item["extensionName"], "pgroonga")
        self.assertEqual(item["version"], "4.1.1")
        self.assertEqual(item["destinationUrl"], "https://github.com/pgroonga/pgroonga/issues/1078")
        self.assertTrue(item["priorWatchOnly"])
        self.assertEqual(
            item["candidatePrivateMasterRowIds"],
            ["PERMISSION-05", "PERMISSION-34", "PERMISSION-43", "PERMISSION-45"],
        )
        self.assertNotIn("PERMISSION-31", item["candidatePrivateMasterRowIds"])
        self.assertNotIn("PERMISSION-47", item["candidatePrivateMasterRowIds"])
        self.assertEqual(item["exactRowIdStatus"], "UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED")
        self.assertFalse(item["approved"])
        self.assertFalse(item["sent"])
        self.assertEqual(item["existingThreadCommentsCount"], 2)
        self.assertEqual(item["latestMaintainerReplyAuthor"], "abetomo")
        self.assertEqual(len(item["verificationItemsForNextRelease"]), 3)
        self.assertGreaterEqual(len(item["evidenceLinks"]), 9)
        self.assertGreaterEqual(len(item["unconfirmedItems"]), 4)
        self.assertTrue(len(item["bodyEnTemplate"].strip()) > 100)

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), 1)
        row = self.csv_rows[0]
        item = self.data["newlyReadyItems"][0]
        self.assertEqual(row["rowId"], item["rowId"])
        self.assertEqual(row["upstreamProject"], item["upstreamProject"])
        self.assertEqual(row["extensionName"], item["extensionName"])
        self.assertEqual(row["version"], item["version"])
        self.assertEqual(row["destinationUrl"], item["destinationUrl"])
        self.assertEqual(row["exactRowIdStatus"], item["exactRowIdStatus"])
        self.assertEqual(row["approved"], "false")
        self.assertEqual(row["sent"], "false")
        self.assertEqual(row["existingThreadCommentsCount"], "2")
        self.assertEqual(row["latestMaintainerReplyAuthor"], "abetomo")

    def test_04_no_private_master_leak_no_email_and_head_independent(self):
        raw = JSON_PATH.read_text(encoding="utf-8") + "\n" + CSV_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in (
            "OWNER_PRIVATE_EVIDENCE_STORE",
            "bbcb6e440e",
            "9cad39bc0e",
            "andrew@dunslane.net",
            "candidate/final-296-v1",
            "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
            "1717da22",
        ):
            self.assertNotIn(forbidden, raw)
        self.assertIn("29/79 → 30/79", self.readme)
        self.assertIn("pgroonga/pgroonga", self.readme)
        self.assertIn("UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
