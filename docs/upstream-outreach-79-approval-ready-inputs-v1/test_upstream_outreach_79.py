#!/usr/bin/env python3
"""Offline integrity test suite for upstream outreach 79 approval-ready inputs pack."""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "upstream-outreach-79-direct-inputs.json"
CSV_PATH = PACK_DIR / "upstream-outreach-79-direct-inputs.csv"
DRAFTS_PATH = PACK_DIR / "contribution-23-english-drafts.md"
README_PATH = PACK_DIR / "README.md"


class TestUpstreamOutreach79(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))

    def test_governance_and_zero_external_action(self) -> None:
        gov = self.data["governance"]
        self.assertEqual(gov["approvedCount"], 0)
        self.assertEqual(gov["sentCount"], 0)
        self.assertEqual(gov["externalCommunications"], 0)
        self.assertEqual(gov["formalBindingCount"], 0)
        self.assertFalse(gov["privateMasterCopied"])
        self.assertTrue(gov["zeroFabricationEnforced"])

    def test_exact_79_items_and_category_counts(self) -> None:
        items = self.data["items"]
        self.assertEqual(len(items), 79)
        self.assertEqual(len(self.csv_rows), 79)

        contrib = [i for i in items if i["category"] == "CONTRIBUTION_OR_REPORT"]
        perm = [i for i in items if i["category"] == "PERMISSION_REQUEST"]
        self.assertEqual(len(contrib), 25)
        self.assertEqual(len(perm), 54)

        ready_contrib = [i for i in contrib if i["readyStatus"] == "READY"]
        ready_perm = [i for i in perm if i["readyStatus"] == "READY"]
        self.assertEqual(len(ready_contrib), 23)
        self.assertEqual(len(ready_perm), 0)

        p = self.data["progress"]
        self.assertEqual(p["totalItems"], 79)
        self.assertEqual(p["readyBefore"], 0)
        self.assertEqual(p["readyAfter"], 23)
        self.assertEqual(p["increment"], 23)
        self.assertEqual(p["needsReviewCount"], 56)

    def test_all_23_ready_items_complete_and_not_archived(self) -> None:
        ready_items = [i for i in self.data["items"] if i["readyStatus"] == "READY"]
        self.assertEqual(len(ready_items), 23)
        seen_dests = set()
        for item in ready_items:
            self.assertTrue(item["countedInReadyNumerator"])
            self.assertFalse(item["approved"])
            self.assertFalse(item["sent"])
            self.assertEqual(item["ownerDecision"], "PENDING")
            self.assertFalse(item["archived"])
            self.assertTrue(item["destinationUrl"].startswith("https://github.com/"))
            self.assertNotIn(item["destinationUrl"], seen_dests)
            seen_dests.add(item["destinationUrl"])
            self.assertTrue(item["subject"].strip())
            self.assertTrue(item["bodyEn"].strip())
            self.assertGreaterEqual(len(item["evidenceLinks"]), 3)
            self.assertGreaterEqual(len(item["preSendChecklist"]), 4)
            self.assertEqual(item["needsReviewReason"], "")

    def test_needs_review_items_excluded_from_numerator_and_explain_reason(self) -> None:
        nr = [i for i in self.data["items"] if i["readyStatus"] == "NEEDS_REVIEW"]
        self.assertEqual(len(nr), 56)
        by_id = {i["rowId"]: i for i in nr}
        self.assertIn("CONTRIBUTION-04", by_id)
        self.assertIn("CONTRIBUTION-25", by_id)
        for item in nr:
            self.assertFalse(item["countedInReadyNumerator"])
            self.assertFalse(item["approved"])
            self.assertFalse(item["sent"])
            self.assertTrue(item["needsReviewReason"].strip())

    def test_json_csv_row_id_and_status_parity(self) -> None:
        for j, c in zip(self.data["items"], self.csv_rows):
            self.assertEqual(j["rowId"], c["rowId"])
            self.assertEqual(j["category"], c["category"])
            self.assertEqual(j["readyStatus"], c["readyStatus"])
            self.assertEqual(j["destinationUrl"], c["destinationUrl"])
            self.assertEqual(j["subject"], c["subject"])

    def test_drafts_md_contains_all_23_ready_rows(self) -> None:
        text = DRAFTS_PATH.read_text(encoding="utf-8")
        for item in self.data["items"]:
            if item["readyStatus"] == "READY":
                self.assertIn(item["rowId"], text)
                self.assertIn(item["destinationUrl"], text)
        self.assertNotIn("CONTRIBUTION-04", text)
        self.assertNotIn("CONTRIBUTION-25", text)

    def test_readme_summarizes_counts(self) -> None:
        readme = README_PATH.read_text(encoding="utf-8")
        self.assertIn("0/79 → 23/79", readme)
        self.assertIn("23/25", readme)
        self.assertIn("0/54", readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
