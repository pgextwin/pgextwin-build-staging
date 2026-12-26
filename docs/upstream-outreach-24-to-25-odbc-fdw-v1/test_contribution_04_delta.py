#!/usr/bin/env python3
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "contribution-04-odbc-fdw-direct-input.json"
CSV_PATH = ROOT / "contribution-04-odbc-fdw-direct-input.csv"
README_PATH = ROOT / "README.md"


class TestContribution04Delta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_and_governance(self):
        p = self.data["progress"]
        self.assertEqual(p["totalItems"], 79)
        self.assertEqual(p["readyBefore"], 24)
        self.assertEqual(p["readyAfter"], 25)
        self.assertEqual(p["increment"], 1)
        self.assertEqual(p["remainingNeedsReview"], 54)
        self.assertEqual(p["byCategory"]["CONTRIBUTION_OR_REPORT"]["readyAfter"], 25)
        self.assertEqual(p["byCategory"]["CONTRIBUTION_OR_REPORT"]["needsReview"], 0)
        self.assertEqual(p["byCategory"]["PERMISSION_REQUEST"]["needsReview"], 54)

        g = self.data["governance"]
        self.assertEqual(g["approvedCount"], 0)
        self.assertEqual(g["sentCount"], 0)
        self.assertEqual(g["externalCommunications"], 0)
        self.assertEqual(g["formalBindingCount"], 0)
        self.assertFalse(g["privateMasterCopied"])
        self.assertTrue(g["zeroFabricationEnforced"])

    def test_02_contribution_04_item_validity(self):
        items = self.data["newlyReadyItems"]
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["rowId"], "CONTRIBUTION-04")
        self.assertEqual(item["readyStatus"], "READY")
        self.assertTrue(item["countedInReadyNumerator"])
        self.assertEqual(item["disposition"], "NO_OFFICIAL_CONTACT_CHANNEL_ARCHIVED_READ_ONLY_OUT_OF_SCOPE")
        self.assertEqual(item["actionUponOwnerApproval"], "SKIP_NO_OUTREACH_REQUIRED")
        self.assertEqual(item["ownerDecision"], "PENDING")
        self.assertFalse(item["approved"])
        self.assertFalse(item["sent"])
        self.assertTrue(item["archived"])
        self.assertFalse(item["successorRepoFound"])
        self.assertIsNone(item["destinationUrl"])
        self.assertIsNone(item["subject"])
        self.assertIsNone(item["bodyEn"])
        self.assertGreaterEqual(len(item["evidenceLinks"]), 5)

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), 1)
        row = self.csv_rows[0]
        item = self.data["newlyReadyItems"][0]
        self.assertEqual(row["rowId"], item["rowId"])
        self.assertEqual(row["readyStatus"], item["readyStatus"])
        self.assertEqual(row["disposition"], item["disposition"])
        self.assertEqual(row["actionUponOwnerApproval"], item["actionUponOwnerApproval"])
        self.assertEqual(row["upstreamProject"], item["upstreamProject"])
        self.assertEqual(row["channelType"], item["channelType"])

    def test_04_no_private_master_leak_and_readme_sync(self):
        raw = JSON_PATH.read_text(encoding="utf-8") + "\n" + CSV_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in ("OWNER_PRIVATE_EVIDENCE_STORE", "bbcb6e440e", "9cad39bc0e"):
            self.assertNotIn(forbidden, raw)
        self.assertIn("24/79 → 25/79", self.readme)
        self.assertIn("CONTRIBUTION-04", self.readme)
        self.assertIn("PERMISSION-01", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
