#!/usr/bin/env python3
"""Self-check test suite for catalog-pr32-pr33-step6-apply-order-direct-input-v1."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "catalog-pr32-pr33-step6-apply-order-direct-input.json"
MD_PATH = BASE_DIR / "CATALOG-PR32-PR33-STEP6-APPLY-ORDER-DIRECT-INPUT.md"

FORBIDDEN_TOKENS = ("hold48", "private-prep", "private_master", "hold-group-", "TBD", "TODO", "FIXME")


class TestCatalogPr32Pr33Step6ApplyOrderDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_guards_and_progress_delta(self) -> None:
        self.assertEqual(self.data["progressDelta"], {"before": "0/1", "after": "1/1"})
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])

    def test_overlap_and_recommended_order(self) -> None:
        pr32_files = set(self.data["targetPrs"]["catalogPr32"]["files"])
        pr33_files = set(self.data["targetPrs"]["catalogPr33"]["files"])
        self.assertEqual(len(pr32_files), 8)
        self.assertEqual(len(pr33_files), 10)
        overlap = sorted(pr32_files & pr33_files)
        self.assertEqual(overlap, ["tools/site/build_site.py"])
        self.assertEqual(self.data["conflictAnalysis"]["overlappingFilesBetweenPr32AndPr33"], overlap)
        self.assertEqual(self.data["conflictAnalysis"]["overlapCount"], 1)

        order = self.data["recommendedApplyOrder"]
        self.assertEqual(len(order), 2)
        self.assertEqual(order[0]["step"], 1)
        self.assertIn("#32", order[0]["target"])
        self.assertEqual(order[1]["step"], 2)
        self.assertIn("#33", order[1]["target"])
        self.assertIn("#1853", order[1]["target"])
        self.assertEqual(self.data["targetPrs"]["stagingPr1853"]["mutuallyExclusiveWith"], "pgextwin/catalog#33")

        orders = self.data["conflictAnalysis"]["dryRunOrders"]
        self.assertEqual(orders["orderA_32_then_33"]["conflictCount"], 0)
        self.assertEqual(orders["orderB_33_then_32"]["conflictCount"], 0)

    def test_markdown_coverage_and_no_forbidden_tokens(self) -> None:
        for required in (
            "catalog#32",
            "catalog#33",
            "staging#1853",
            "75b7d405f459c2a9afac62feb8b08974f950b27c",
            "cbfd729ddde26f28519a395092b076c4dea29903",
            "5343284d8fe2379ce7a172a24da6fd3e92e2069f",
            "70baddd62a743b2fa87ab5fdc8f738eeae898a07",
            "593b77a2ee2baf2d79144206224bc64ac955638c74816de4ca031844cade5bd1",
            "tools/site/build_site.py",
            "二重適用禁止",
            "推奨適用順序",
            "競合が発生した場合の解消手順",
            "未確認事項",
        ):
            self.assertIn(required, self.md_text, f"Missing required text: {required}")

        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 5)
        self.assertGreaterEqual(len(self.data["postApplyChecklist"]), 6)

        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
