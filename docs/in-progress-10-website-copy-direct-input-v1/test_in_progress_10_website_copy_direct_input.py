#!/usr/bin/env python3
"""Self-check test suite for in-progress website copy direct input (synced to 9 items + wrappers retention)."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "in-progress-10-website-copy-direct-input.json"
MD_PATH = BASE_DIR / "IN-PROGRESS-10-WEBSITE-COPY-DIRECT-INPUT.md"

EXPECTED_IN_PROGRESS_IDS = [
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
FORBIDDEN_TOKENS = (
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working_dir/",
    "TBD",
    "TODO",
    "FIXME",
)


class TestInProgressWebsiteCopyDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_references_and_owner_decisions(self) -> None:
        self.assertEqual(self.data["bundleId"], "in-progress-10-website-copy-direct-input-v1")
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertIn("PR #1833", self.data["nonDuplicationReference"]["full30NotIncludedPackPr"])
        self.assertIn("a6f5ca18043701b0e00a12f34acb783f52a830f2", self.data["sourceAnchor"]["stagingPr1833Head"])
        self.assertEqual(self.data["sourceAnchor"]["catalogPr"], 33)
        self.assertEqual(
            self.data["sourceAnchor"]["catalogHead"],
            "5343284d8fe2379ce7a172a24da6fd3e92e2069f",
        )

        decisions = self.data["ownerDecisions"]
        self.assertTrue(decisions["catalogPr32Merged"])
        self.assertEqual(decisions["catalogPr32MergeCommit"], "146be91bf9c7f8f3546b58daefffd40d85f5ee90")

        progress = self.data["progressTracking"]
        self.assertEqual(progress["internalDirectInputReady"], "1/1")
        self.assertEqual(progress["parentInProgressList"], "0/1")
        self.assertEqual(progress["parentNonIncludedClassification"], "0/1")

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
            "countDisplay",
            "footer",
        ):
            self.assertTrue(en[key].strip(), f"en.{key} empty")
            self.assertIsNone(JA_CHAR_RE.search(en[key]), f"en.{key} has Japanese chars")
            self.assertTrue(ja[key].strip(), f"ja.{key} empty")
            self.assertIsNotNone(JA_CHAR_RE.search(ja[key]), f"ja.{key} missing Japanese chars")

        self.assertIn("9", en["countDisplay"])
        self.assertIn("9 件", ja["countDisplay"])
        self.assertEqual(en["navLabels"]["langSwitch"], "日本語")
        self.assertEqual(ja["navLabels"]["langSwitch"], "English")

    def test_exact_9_in_progress_items_pgagent_absent_and_wrappers_retained(self) -> None:
        self.assertEqual(self.data["expectedCount"], 9)
        self.assertEqual(self.data["actualCount"], 9)
        items = self.data["items"]
        self.assertEqual(len(items), 9)
        ids = [it["id"] for it in items]
        self.assertEqual(ids, EXPECTED_IN_PROGRESS_IDS)
        self.assertEqual(len(set(ids)), 9)
        self.assertNotIn("pgagent", ids)

        wrappers = self.data["wrappersRetentionStatus"]
        self.assertEqual(wrappers["id"], "wrappers")
        self.assertTrue(wrappers["retainedInProgressStatus"])
        self.assertTrue(wrappers["deferredThisCycle"])
        self.assertFalse(wrappers["inCatalogNotIncluded30"])
        self.assertIn("`wrappers`", self.md_text)
        self.assertTrue(wrappers["publicCopyDraftIfAdded"]["ja"].strip())
        self.assertTrue(wrappers["publicCopyDraftIfAdded"]["en"].strip())
        self.assertIsNone(JA_CHAR_RE.search(wrappers["publicCopyDraftIfAdded"]["en"]))

        for it in items:
            ext_id = it["id"]
            self.assertTrue(it["displayName"]["en"].strip())
            self.assertIsNone(
                JA_CHAR_RE.search(it["displayName"]["en"]),
                f"{ext_id} displayName.en has Japanese chars",
            )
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

    def test_apply_spec_unconfirmed_items_and_hygiene(self) -> None:
        spec = self.data["catalogPr33ApplySpec"]
        self.assertEqual(spec["targetRepo"], "pgextwin/catalog")
        self.assertEqual(spec["targetPr"], 33)
        self.assertTrue(spec["prerequisitePr32Merged"])
        paths = {f["path"] for f in spec["targetFiles"]}
        for required in (
            "site/data/not-included.json",
            "site/data/in-progress-candidate.json",
            "docs/website/in-progress-candidate/en/in-progress.html",
            "docs/website/in-progress-candidate/ja/in-progress.html",
        ):
            self.assertIn(required, paths)
        self.assertGreaterEqual(len(spec["syncSteps"]), 5)

        self.assertGreaterEqual(len(self.data["unconfirmedItems"]), 5)
        self.assertTrue(all(u.startswith("未確認:") for u in self.data["unconfirmedItems"]))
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
