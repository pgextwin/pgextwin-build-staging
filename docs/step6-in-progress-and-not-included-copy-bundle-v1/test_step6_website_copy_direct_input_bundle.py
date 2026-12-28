#!/usr/bin/env python3
"""Self-check test suite for step6-in-progress-and-not-included-copy-bundle-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "step6-website-copy-direct-input-bundle.json"
MD_PATH = BASE_DIR / "STEP6-WEBSITE-COPY-DIRECT-INPUT-BUNDLE.md"

ALLOWED_PUBLIC_ITEM_KEYS = {
    "id",
    "category",
    "displayName",
    "reason",
    "lastReviewedOn",
    "officialUrl",
}
EXPECTED_COUNTS = {
    "in-progress": 10,
    "planned": 7,
    "ineligible-by-terms": 5,
    "out-of-scope": 8,
}
EXPECTED_IN_PROGRESS_IDS = [
    "pgagent",
    "pg_uuidv7",
    "hll",
    "pg_jsonschema",
    "sqlite_fdw",
    "icu_ext",
    "pg_hashids",
    "pg_statsinfo",
    "pg_similarity",
    "pgsodium",
]

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "TBD", "TODO", "FIXME", "PRIVATE_MASTER")


class TestStep6WebsiteCopyDirectInputBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_structure(self) -> None:
        self.assertEqual(
            self.data["bundleId"], "step6-in-progress-and-not-included-copy-bundle-v1"
        )
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertEqual(len(self.data["coversStep6DirectInputs"]), 2)

    def test_not_included_30_and_in_progress_10_consistency(self) -> None:
        ni = self.data["notIncludedSection"]
        ip = self.data["inProgressSection"]

        self.assertEqual(ni["totalCount"], 30)
        self.assertEqual(ni["categoryCounts"], EXPECTED_COUNTS)
        self.assertEqual([c["id"] for c in ni["categories"]], list(EXPECTED_COUNTS.keys()))

        all_ni_ids = []
        ni_in_progress_ids = set()
        for cat in ni["categories"]:
            self.assertEqual(cat["count"], EXPECTED_COUNTS[cat["id"]])
            self.assertEqual(len(cat["items"]), EXPECTED_COUNTS[cat["id"]])
            for it in cat["items"]:
                self.assertEqual(set(it.keys()), ALLOWED_PUBLIC_ITEM_KEYS)
                self.assertEqual(it["category"], cat["id"])
                self.assertIsNone(JA_CHAR_RE.search(it["displayName"]["en"]))
                self.assertIsNone(JA_CHAR_RE.search(it["reason"]["en"]))
                self.assertIsNotNone(JA_CHAR_RE.search(it["reason"]["ja"]))
                self.assertNotIn("要再確認", it["reason"]["ja"])
                self.assertNotIn("正式収録見送り", it["reason"]["ja"])
                self.assertTrue(it["officialUrl"].startswith("https://"))
                self.assertRegex(it["lastReviewedOn"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertIn(f"`{it['id']}`", self.md_text)
                all_ni_ids.append(it["id"])
                if cat["id"] == "in-progress":
                    ni_in_progress_ids.add(it["id"])

        self.assertEqual(len(all_ni_ids), 30)
        self.assertEqual(len(set(all_ni_ids)), 30)

        self.assertEqual(ip["count"], 10)
        self.assertEqual([it["id"] for it in ip["items"]], EXPECTED_IN_PROGRESS_IDS)
        self.assertEqual({it["id"] for it in ip["items"]}, ni_in_progress_ids)
        for it in ip["items"]:
            self.assertEqual(set(it.keys()), ALLOWED_PUBLIC_ITEM_KEYS)

    def test_unverified_items_and_hygiene(self) -> None:
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 6)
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
