#!/usr/bin/env python3
"""Self-check test suite for in-progress-10-website-copy-direct-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "in-progress-10-website-copy-direct-input.json"
MD_PATH = BASE_DIR / "IN-PROGRESS-10-WEBSITE-COPY-DIRECT-INPUT.md"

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
FORBIDDEN_TOKENS = ("hold48", "private-prep", "TBD", "TODO", "FIXME")


class TestInProgress10WebsiteCopyDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_references(self) -> None:
        self.assertEqual(self.data["bundleId"], "in-progress-10-website-copy-direct-input-v1")
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertIn("PR #1833", self.data["nonDuplicationReference"]["full30NotIncludedPackPr"])
        self.assertEqual(self.data["sourceAnchor"]["catalogPr"], 33)
        self.assertEqual(
            self.data["sourceAnchor"]["catalogHead"],
            "5343284d8fe2379ce7a172a24da6fd3e92e2069f",
        )

    def test_website_page_copy_en_and_ja(self) -> None:
        en = self.data["websitePageCopy"]["en"]
        ja = self.data["websitePageCopy"]["ja"]

        for key in (
            "pageTitle",
            "heading",
            "intro",
            "categoryLabel",
            "categoryDescription",
            "disclaimerNote",
            "countTemplate",
            "footer",
        ):
            self.assertTrue(en[key].strip(), f"en.{key} empty")
            self.assertIsNone(JA_CHAR_RE.search(en[key]), f"en.{key} has Japanese chars")
            self.assertTrue(ja[key].strip(), f"ja.{key} empty")
            self.assertIsNotNone(JA_CHAR_RE.search(ja[key]), f"ja.{key} missing Japanese chars")

        self.assertEqual(en["navLabels"]["langSwitch"], "日本語")
        self.assertEqual(ja["navLabels"]["langSwitch"], "English")

    def test_exact_10_in_progress_items(self) -> None:
        self.assertEqual(self.data["expectedCount"], 10)
        self.assertEqual(self.data["actualCount"], 10)
        items = self.data["items"]
        self.assertEqual(len(items), 10)
        self.assertEqual([it["id"] for it in items], EXPECTED_IN_PROGRESS_IDS)

        for it in items:
            ext_id = it["id"]
            self.assertTrue(it["displayName"]["en"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["displayName"]["en"]))
            self.assertTrue(it["displayName"]["ja"].strip())

            self.assertTrue(it["displayCopy"]["en"].strip())
            self.assertIsNone(
                JA_CHAR_RE.search(it["displayCopy"]["en"]),
                f"{ext_id} displayCopy.en has Japanese chars",
            )
            self.assertTrue(it["displayCopy"]["ja"].strip())
            self.assertIsNotNone(
                JA_CHAR_RE.search(it["displayCopy"]["ja"]),
                f"{ext_id} displayCopy.ja missing Japanese chars",
            )
            self.assertNotIn("要再確認", it["displayCopy"]["ja"])
            self.assertNotIn("正式収録見送り", it["displayCopy"]["ja"])
            self.assertTrue(it["officialUrl"].startswith("https://"))
            self.assertRegex(it["lastReviewedOn"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertIn(f"`{ext_id}`", self.md_text)

    def test_unconfirmed_items_checklist_and_hygiene(self) -> None:
        self.assertGreaterEqual(len(self.data["unconfirmedItems"]), 6)
        self.assertGreaterEqual(len(self.data["prePublishChecklist"]), 6)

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
