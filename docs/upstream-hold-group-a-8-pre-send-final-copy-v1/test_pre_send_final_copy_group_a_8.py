#!/usr/bin/env python3
"""Self-check test suite for upstream-hold-group-a-8-pre-send-final-copy-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pre-send-final-copy-group-a-8.json"
MD_PATH = BASE_DIR / "PRE-SEND-FINAL-COPY-GROUP-A-8.md"

EXPECTED_IDS = [f"HOLD-GROUP-A-{i:02d}" for i in range(1, 9)]
EXPECTED_PUBLIC_EXTS = ["pg_stat_kcache", "pg_uuidv7", "pg_similarity", "pldotnet"]

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "TBD", "TODO", "FIXME")


class TestUpstreamHoldGroupA8PreSendFinalCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_counts(self) -> None:
        self.assertEqual(
            self.data["bundleId"], "upstream-hold-group-a-8-pre-send-final-copy-v1"
        )
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertEqual(
            self.data["counts"],
            {"total": 8, "publicVerified": 4, "privateMasterMasked": 4},
        )

    def test_exact_8_items_public_and_masked(self) -> None:
        items = self.data["items"]
        self.assertEqual(len(items), 8)
        self.assertEqual([it["canonicalId"] for it in items], EXPECTED_IDS)

        self.assertEqual(
            [it["sqlExtensionName"] for it in items[:4]], EXPECTED_PUBLIC_EXTS
        )
        for it in items[:4]:
            self.assertEqual(it["visibility"], "public_verified")

        for it in items[4:]:
            self.assertEqual(it["visibility"], "private_master_masked")
            self.assertEqual(it["upstreamProject"], "PRIVATE_MASTER_MASKED")
            self.assertEqual(len(it["requiredPlaceholders"]), 5)

        for it in items:
            cid = it["canonicalId"]
            self.assertTrue(it["doNotSendByDefault"])
            self.assertFalse(it["approved"])
            self.assertFalse(it["sent"])
            self.assertTrue(it["subjectEn"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["subjectEn"]), f"{cid} subjectEn has JA")
            self.assertTrue(it["bodyEn"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["bodyEn"]), f"{cid} bodyEn has JA")
            self.assertGreaterEqual(len(it["referenceLinks"]), 3)
            self.assertIn(cid, self.md_text)
            combined = it["destinationUrl"] + "\n" + it["subjectEn"] + "\n" + it["bodyEn"]
            for ph in it["requiredPlaceholders"]:
                self.assertIn(ph, combined)

    def test_unverified_items_checklist_and_hygiene(self) -> None:
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 4)
        self.assertGreaterEqual(len(self.data["preSendChecklist"]), 5)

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
