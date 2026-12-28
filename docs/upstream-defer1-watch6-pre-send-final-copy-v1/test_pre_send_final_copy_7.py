#!/usr/bin/env python3
"""Self-check test suite for upstream-defer1-watch6-pre-send-final-copy-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pre-send-final-copy-7.json"
MD_PATH = BASE_DIR / "PRE-SEND-FINAL-COPY-7.md"

EXPECTED_ORDER = [
    ("defer", "CONTRIBUTION-04"),
    ("watch_public_pool", "PUBLIC-WATCH-01"),
    ("watch_public_pool", "PUBLIC-WATCH-02"),
    ("watch_public_pool", "PUBLIC-WATCH-03"),
    ("watch_public_pool", "PUBLIC-WATCH-04"),
    ("watch_non_public", "PERMISSION-20"),
    ("watch_non_public", "PERMISSION-24"),
]

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "TBD", "TODO", "FIXME")


class TestUpstreamDefer1Watch6PreSendFinalCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_counts(self) -> None:
        self.assertEqual(
            self.data["bundleId"], "upstream-defer1-watch6-pre-send-final-copy-v1"
        )
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertEqual(
            self.data["counts"],
            {"total": 7, "defer": 1, "watch_public_pool": 4, "watch_non_public": 2},
        )

    def test_exact_7_items_and_copy_readiness(self) -> None:
        items = self.data["items"]
        self.assertEqual(len(items), 7)
        actual_order = [(it["category"], it["canonicalId"]) for it in items]
        self.assertEqual(actual_order, EXPECTED_ORDER)

        for it in items:
            cid = it["canonicalId"]
            self.assertTrue(it["doNotSendByDefault"])
            self.assertFalse(it["approved"])
            self.assertFalse(it["sent"])
            self.assertTrue(it["subjectEn"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["subjectEn"]), f"{cid} subjectEn has JA")
            self.assertTrue(it["bodyEn"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["bodyEn"]), f"{cid} bodyEn has JA")
            self.assertTrue(it["ownerApprovalGuidanceJa"].strip())
            self.assertGreaterEqual(len(it["referenceLinks"]), 3)
            self.assertIn(cid, self.md_text)
            for ph in it["requiredPlaceholders"]:
                self.assertIn(ph, it["destinationUrl"] + "\n" + it["subjectEn"] + "\n" + it["bodyEn"])

        # Non-public watch items must stay masked
        for it in items[5:]:
            self.assertEqual(it["upstreamProject"], "PRIVATE_MASTER_MASKED")
            self.assertEqual(len(it["requiredPlaceholders"]), 5)

    def test_unverified_items_checklist_and_hygiene(self) -> None:
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 5)
        self.assertGreaterEqual(len(self.data["preSendChecklist"]), 6)

        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(
                    token.lower(),
                    lowered,
                    f"{label} contains forbidden token {token}",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
