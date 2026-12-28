import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_PATH = PACK_DIR / "not-included-21-final-polish.json"

EXPECTED_IDS = [
    "semver",
    "pg_uuidv7",
    "hll",
    "pg_jsonschema",
    "periods",
    "sqlite_fdw",
    "icu_ext",
    "pg_hashids",
    "sslutils",
    "file_textarray_fdw",
    "pldotnet",
    "timescaledb_toolkit",
    "plpgsql_sec",
    "pg_statsinfo",
    "documentdb",
    "citus",
    "pg_similarity",
    "pg_mooncake",
    "pgsodium",
    "vectors",
    "pg_net",
]

ALLOWED_ITEM_KEYS = {"id", "displayName", "reason", "lastReviewedOn", "officialUrl"}


class TestNotIncluded21FinalPolish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    def test_exact_21_items_and_publishable_keys_only(self):
        items = self.data["items"]
        self.assertEqual(len(items), 21)
        self.assertEqual([it["id"] for it in items], EXPECTED_IDS)
        for it in items:
            self.assertEqual(set(it.keys()), ALLOWED_ITEM_KEYS)
            self.assertEqual(set(it["displayName"].keys()), {"en", "ja"})
            self.assertEqual(set(it["reason"].keys()), {"en", "ja"})
            self.assertTrue(it["displayName"]["en"].strip())
            self.assertTrue(it["displayName"]["ja"].strip())
            self.assertTrue(it["reason"]["en"].strip())
            self.assertTrue(it["reason"]["ja"].strip())
            self.assertEqual(it["lastReviewedOn"], "2026-12-21")
            self.assertTrue(it["officialUrl"].startswith("https://"))

    def test_typo_fixed_and_no_private_or_placeholder_leaks(self):
        placeholder_re = re.compile(r"\{\{[A-Z0-9_]+\}\}")
        for it in self.data["items"]:
            for lang in ("en", "ja"):
                text = it["reason"][lang]
                self.assertIsNone(placeholder_re.search(text))
                self.assertNotIn("対象バイト", text)
                self.assertNotIn("clean-candidate", text)
                self.assertNotIn("pgextwin-build-staging", text)
                self.assertNotIn("CONTRIBUTION-", text)

        plpgsql_sec = next(it for it in self.data["items"] if it["id"] == "plpgsql_sec")
        self.assertIn("対象バイナリ", plpgsql_sec["reason"]["ja"])

    def test_preview_markdown_contains_all_21_ids(self):
        preview = (PACK_DIR / "not-included-21-display-preview.md").read_text(encoding="utf-8")
        for item_id in EXPECTED_IDS:
            self.assertIn(f"`{item_id}`", preview)

    def test_numerator_metadata(self):
        num = self.data["numeratorImpact"]
        self.assertEqual(num["liveDisplayedBefore"], "8/29")
        self.assertEqual(num["liveDisplayedAfterMuseApply"], "29/29")
        self.assertEqual(num["livePageCutoverMaintained"], "0/21")
        self.assertEqual(num["polishedItemsCount"], 21)
        self.assertEqual(num["polishedDisplaysCount"], 42)


if __name__ == "__main__":
    unittest.main()
