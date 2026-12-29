#!/usr/bin/env python3
"""Self-check test suite for not-included 4-category (31 items) public-apply direct input."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "not-included-4cat-30-direct-input.json"
MD_PATH = BASE_DIR / "NOT-INCLUDED-4CAT-30-DIRECT-INPUT.md"

EXPECTED_CATEGORIES = [
    (
        "in-progress",
        10,
        {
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
        },
    ),
    (
        "planned",
        7,
        {
            "pgroonga",
            "pg_lockout",
            "pg_prohibit_commands",
            "semver",
            "sslutils",
            "file_textarray_fdw",
            "pldotnet",
        },
    ),
    (
        "ineligible-by-terms",
        5,
        {
            "edb_language_pack",
            "asp_bluefin",
            "timescaledb_toolkit",
            "plpgsql_sec",
            "citus",
        },
    ),
    (
        "out-of-scope",
        9,
        {
            "postgresql_minor_updates",
            "edb_commercial_tools",
            "periods",
            "documentdb",
            "pg_mooncake",
            "vectors",
            "pg_net",
            "zombodb",
            "pgagent",
        },
    ),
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
PUBLIC_COPY_FORBIDDEN = ("hold", "項目5", "2A", "私的", "要再確認")


class TestNotIncluded4Cat31PublicApplyDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_source_anchor_and_progress(self) -> None:
        self.assertEqual(self.data["bundleId"], "not-included-4cat-30-direct-input-v1")
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])

        anchor = self.data["sourceAnchor"]
        self.assertEqual(anchor["catalogPr"], 33)
        self.assertEqual(anchor["catalogHead"], "030f20ae684f092b06c08577edd87559c50dc949")
        self.assertEqual(anchor["catalogHeadTotalCount"], 31)
        self.assertTrue(anchor["catalogPr33Synced"])

        progress = self.data["progressTracking"]
        self.assertEqual(progress["internalPublicApplyDirectInput"], "1/1")
        self.assertEqual(progress["parentNonIncludedClassification"], "0/1")
        self.assertEqual(progress["parentInProgressList"], "0/1")

    def test_four_categories_order_counts_and_exact_31_ids(self) -> None:
        self.assertEqual(self.data["totalCount"], 31)
        self.assertEqual(
            self.data["categoryCounts"],
            {
                "in-progress": 10,
                "planned": 7,
                "ineligible-by-terms": 5,
                "out-of-scope": 9,
            },
        )
        self.assertEqual(sum(self.data["categoryCounts"].values()), 31)

        categories = self.data["categories"]
        self.assertEqual(len(categories), 4)

        all_ids: list[str] = []
        for cat, (exp_id, exp_count, exp_items) in zip(categories, EXPECTED_CATEGORIES):
            self.assertEqual(cat["id"], exp_id)
            self.assertEqual(cat["count"], exp_count)
            self.assertEqual(len(cat["items"]), exp_count)

            self.assertTrue(cat["label"]["en"].strip())
            self.assertIsNone(JA_CHAR_RE.search(cat["label"]["en"]))
            self.assertTrue(cat["label"]["ja"].strip())
            self.assertIsNotNone(JA_CHAR_RE.search(cat["label"]["ja"]))

            self.assertIn(str(exp_count), cat["countDisplay"]["en"])
            self.assertIsNone(JA_CHAR_RE.search(cat["countDisplay"]["en"]))
            self.assertIn(f"{exp_count}件", cat["countDisplay"]["ja"])
            self.assertIsNotNone(JA_CHAR_RE.search(cat["countDisplay"]["ja"]))

            actual_ids = {item["id"] for item in cat["items"]}
            self.assertEqual(actual_ids, exp_items)
            all_ids.extend(item["id"] for item in cat["items"])

        self.assertEqual(len(all_ids), 31)
        self.assertEqual(len(set(all_ids)), 31)

    def test_page_intro_item_copy_and_public_apply_spec(self) -> None:
        intro = self.data["pageIntro"]
        for lang in ("en", "ja"):
            self.assertIn("31", intro[lang]["lead"])
            self.assertIn("31", intro[lang]["countSummary"])
        self.assertIsNone(JA_CHAR_RE.search(intro["en"]["countSummary"]))
        self.assertIsNotNone(JA_CHAR_RE.search(intro["ja"]["countSummary"]))

        for cat in self.data["categories"]:
            for item in cat["items"]:
                item_id = item["id"]
                self.assertEqual(item["category"], cat["id"])
                self.assertTrue(item["displayName"]["en"].strip())
                self.assertIsNone(JA_CHAR_RE.search(item["displayName"]["en"]))
                self.assertTrue(item["displayName"]["ja"].strip())
                self.assertTrue(item["reason"]["en"].strip())
                self.assertIsNone(JA_CHAR_RE.search(item["reason"]["en"]))
                self.assertTrue(item["reason"]["ja"].strip())
                self.assertIsNotNone(JA_CHAR_RE.search(item["reason"]["ja"]))
                for lang in ("ja", "en"):
                    lowered = item["reason"][lang].lower()
                    self.assertIsNone(re.search(r"\bhold\b", lowered), f"{item_id}.{lang} leaked 'hold'")
                    for bad in PUBLIC_COPY_FORBIDDEN:
                        if bad.lower() == "hold":
                            continue
                        self.assertNotIn(bad.lower(), lowered, f"{item_id}.{lang} leaked {bad!r}")
                self.assertTrue(item["officialUrl"].startswith("https://"))
                self.assertRegex(item["lastReviewedOn"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertIn(f"`{item_id}`", self.md_text)

        spec = self.data["publicApplySpec"]
        self.assertEqual(spec["sourceHead"], "030f20ae684f092b06c08577edd87559c50dc949")
        self.assertTrue(spec["prerequisitePr32Merged"])
        paths = {f["path"] for f in spec["targetFiles"]}
        for req in (
            "site/data/not-included.json",
            "tools/site/build_site.py",
            "site/en/not-included.html & site/ja/not-included.html",
            "site/en/index.html & site/ja/index.html",
            "tools/site/test_not_included_classification.py",
        ):
            self.assertIn(req, paths)

    def test_unverified_items_and_public_safety(self) -> None:
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 5)
        self.assertTrue(all(u.startswith("未確認:") for u in self.data["unverifiedItems"]))
        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
