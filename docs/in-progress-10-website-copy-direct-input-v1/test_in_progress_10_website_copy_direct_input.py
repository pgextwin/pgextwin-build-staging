#!/usr/bin/env python3
"""Self-check test suite for in-progress 10 items Website publication direct input."""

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
    "wrappers",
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
PUBLIC_COPY_FORBIDDEN = ("hold", "項目5", "2A", "私的", "要再確認", "正式収録見送り")


class TestInProgressWebsiteCopyDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_anchors_and_progress(self) -> None:
        self.assertEqual(self.data["bundleId"], "in-progress-10-website-copy-direct-input-v1")
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])

        anchor = self.data["sourceAnchor"]
        self.assertEqual(anchor["catalogPr"], 33)
        self.assertEqual(anchor["catalogHead"], "030f20ae684f092b06c08577edd87559c50dc949")
        self.assertEqual(anchor["stagingPr1904Head"], "e25c8bca3910bdb5562b589853348bf31801e494")
        self.assertEqual(
            anchor["notIncludedCounts"],
            {"in-progress": 10, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9, "total": 31},
        )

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

        self.assertIn("10", en["countDisplay"])
        self.assertIn("10 件", ja["countDisplay"])

    def test_exact_10_in_progress_items_with_wrappers_and_without_pgagent(self) -> None:
        self.assertEqual(self.data["expectedCount"], 10)
        self.assertEqual(self.data["actualCount"], 10)
        items = self.data["items"]
        self.assertEqual(len(items), 10)
        ids = [it["id"] for it in items]
        self.assertEqual(ids, EXPECTED_IN_PROGRESS_IDS)
        self.assertEqual(len(set(ids)), 10)
        self.assertIn("wrappers", ids)
        self.assertNotIn("pgagent", ids)

        for it in items:
            ext_id = it["id"]
            self.assertEqual(it["status"]["ja"], "対応中")
            self.assertEqual(it["status"]["en"], "In progress")
            self.assertTrue(it["displayName"]["en"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["displayName"]["en"]))
            self.assertTrue(it["displayName"]["ja"].strip())
            self.assertTrue(it["displayCopy"]["en"].strip())
            self.assertIsNone(JA_CHAR_RE.search(it["displayCopy"]["en"]))
            self.assertTrue(it["displayCopy"]["ja"].strip())
            self.assertIsNotNone(JA_CHAR_RE.search(it["displayCopy"]["ja"]))
            for lang in ("ja", "en"):
                lowered = it["displayCopy"][lang].lower()
                for bad in PUBLIC_COPY_FORBIDDEN:
                    self.assertNotIn(bad.lower(), lowered, f"{ext_id}.{lang} leaked {bad!r}")
            self.assertTrue(it["officialUrl"].startswith("https://"))
            self.assertRegex(it["lastReviewedOn"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertIn(f"`{ext_id}`", self.md_text)

    def test_website_reflection_spec_and_public_safety(self) -> None:
        spec = self.data["websiteReflectionSpec"]
        self.assertEqual(spec["targetRepo"], "pgextwin/catalog")
        self.assertEqual(spec["sourceCandidatePr"], 33)
        self.assertEqual(spec["sourceCandidateHead"], "030f20ae684f092b06c08577edd87559c50dc949")
        self.assertTrue(spec["prerequisitePr32Merged"])
        paths = {f["path"] for f in spec["targetFiles"]}
        for required in (
            "site/data/not-included.json",
            "site/data/in-progress-candidate.json",
            "tools/site/build_site.py",
            "site/en/in-progress.html & site/ja/in-progress.html",
            "site/sitemap.xml",
        ):
            self.assertIn(required, paths)

        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
