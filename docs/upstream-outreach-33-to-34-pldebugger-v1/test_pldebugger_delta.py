#!/usr/bin/env python3
"""Offline verification for HEAD-independent upstream outreach prep (EnterpriseDB/pldebugger)."""
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "pldebugger-direct-input.json"
CSV_PATH = ROOT / "pldebugger-direct-input.csv"
README_PATH = ROOT / "README.md"


class TestPldebuggerOutreachDelta(unittest.TestCase):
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
        self.assertEqual(p["readyBeforeIncludingPr960ToPr968"], 33)
        self.assertEqual(p["readyAfterIncludingPr960ToPr968"], 34)
        self.assertEqual(p["increment"], 1)
        self.assertEqual(p["remainingNeedsReview"], 45)
        self.assertEqual(p["byCategory"]["CONTRIBUTION_OR_REPORT"]["readyAfter"], 25)
        self.assertEqual(p["byCategory"]["PERMISSION_OR_PUBLIC_LICENSE_OUTREACH"]["readyAfterIncludingPr960ToPr968"], 9)

        g = self.data["governance"]
        self.assertEqual(g["approvedCount"], 0)
        self.assertEqual(g["sentCount"], 0)
        self.assertEqual(g["externalCommunications"], 0)
        self.assertEqual(g["formalBindingCount"], 0)
        self.assertFalse(g["privateMasterCopied"])
        self.assertTrue(g["zeroFabricationEnforced"])
        self.assertTrue(g["noPersonalEmailPublished"])
        self.assertTrue(g["noCandidateHeadDependency"])

    def test_02_item_validity_and_disjoint_from_pr960_to_pr968(self):
        items = self.data["newlyReadyItems"]
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["rowId"], "UPSTREAM-PUBLIC-ISSUE-PLDEBUGGER-44")
        self.assertEqual(item["upstreamProject"], "EnterpriseDB/pldebugger")
        self.assertEqual(item["extensionName"], "pldebugger")
        self.assertEqual(item["version"], "1.11")
        self.assertEqual(item["controlExtensionName"], "pldbgapi")
        self.assertEqual(item["controlDefaultVersion"], "1.2")
        self.assertEqual(item["destinationUrl"], "https://github.com/EnterpriseDB/pldebugger/issues/44")
        self.assertEqual(item["candidatePrivateMasterRowIds"], [])
        self.assertEqual(item["exactRowIdStatus"], "UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED")
        self.assertFalse(item["approved"])
        self.assertFalse(item["sent"])
        self.assertFalse(item["rootLicenseFilePresent"])
        self.assertIsNone(item["githubDetectedLicenseSpdx"])
        self.assertEqual(item["existingThreadCommentsCount"], 0)
        self.assertGreaterEqual(len(item["evidenceLinks"]), 7)
        self.assertGreaterEqual(len(item["unconfirmedItems"]), 4)
        self.assertTrue(len(item["bodyEn"].strip()) > 100)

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
        self.assertEqual(row["existingThreadCommentsCount"], "0")

    def test_04_no_private_master_leak_no_email_and_head_independent(self):
        raw = JSON_PATH.read_text(encoding="utf-8") + "\n" + CSV_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in (
            "OWNER_PRIVATE_EVIDENCE_STORE",
            "bbcb6e440e",
            "9cad39bc0e",
            "andrew@dunslane.net",
            "david@justatheory.com",
            "candidate/final-296-v1",
            "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
            "1717da22",
        ):
            self.assertNotIn(forbidden, raw)
        self.assertIn("33/79 → 34/79", self.readme)
        self.assertIn("EnterpriseDB/pldebugger", self.readme)
        self.assertIn("UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
