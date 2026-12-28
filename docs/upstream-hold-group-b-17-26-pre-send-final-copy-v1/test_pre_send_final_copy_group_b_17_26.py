#!/usr/bin/env python3
"""Self-check test suite for upstream-hold-group-b-17-26-pre-send-final-copy-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pre-send-final-copy-group-b-17-26.json"
MD_PATH = BASE_DIR / "PRE-SEND-FINAL-COPY-GROUP-B-17-26.md"

EXPECTED_IDS = [f"HOLD-GROUP-B-{i:02d}" for i in range(17, 27)]
PREV_BATCH_IDS = {f"HOLD-GROUP-B-{i:02d}" for i in range(1, 17)}
JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "TBD", "TODO", "FIXME")
URL_RE = re.compile(r"https?://[^\s)`>\"']+")
ALLOWED_URLS = {
    "https://pgextwin.github.io/catalog/en/",
    "https://github.com/pgextwin/catalog",
    "https://github.com/pgextwin/build",
}


class TestUpstreamHoldGroupB1726PreSendFinalCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_counts(self) -> None:
        self.assertEqual(
            self.data["bundleId"], "upstream-hold-group-b-17-26-pre-send-final-copy-v1"
        )
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertEqual(
            self.data["counts"],
            {
                "groupBTotal": 26,
                "previousCoveredCount": 16,
                "thisBundleCount": 10,
                "cumulativeGroupBCovered": 26,
                "remainingGroupBCount": 0,
                "publicVerified": 0,
                "privateMasterMasked": 10,
            },
        )

    def test_exact_10_masked_items_and_no_overlap_with_previous_batches(self) -> None:
        items = self.data["items"]
        self.assertEqual(len(items), 10)
        actual_ids = [it["canonicalId"] for it in items]
        self.assertEqual(actual_ids, EXPECTED_IDS)
        self.assertTrue(set(actual_ids).isdisjoint(PREV_BATCH_IDS))

        for it in items:
            cid = it["canonicalId"]
            self.assertEqual(it["visibility"], "private_master_masked")
            self.assertEqual(it["upstreamProject"], "PRIVATE_MASTER_MASKED")
            self.assertEqual(it["sqlExtensionName"], "{{PRIVATE_MASTER_SQL_EXTENSION}}")
            self.assertEqual(it["destinationUrl"], "{{PRIVATE_MASTER_DESTINATION_URL}}")
            self.assertTrue(it["doNotSendByDefault"])
            self.assertFalse(it["approved"])
            self.assertFalse(it["sent"])
            self.assertEqual(len(it["requiredPlaceholders"]), 5)
            self.assertTrue(it["subjectEn"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["subjectEn"]), f"{cid} subjectEn has JA")
            self.assertTrue(it["bodyEn"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["bodyEn"]), f"{cid} bodyEn has JA")
            self.assertIn(cid, self.md_text)
            combined = it["destinationUrl"] + "\n" + it["subjectEn"] + "\n" + it["bodyEn"]
            for ph in it["requiredPlaceholders"]:
                self.assertIn(ph, combined)

    def test_strict_mask_integrity_and_hygiene(self) -> None:
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 4)
        self.assertGreaterEqual(len(self.data["preSendChecklist"]), 5)

        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            urls = {u.rstrip(".,") for u in URL_RE.findall(text)}
            self.assertTrue(
                urls.issubset(ALLOWED_URLS),
                f"{label} contains unexpected external URLs: {urls - ALLOWED_URLS}",
            )
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(
                    token.lower(),
                    lowered,
                    f"{label} contains forbidden token {token}",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
