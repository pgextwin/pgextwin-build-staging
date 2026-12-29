import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
MD_PATH = BASE / "APPROVED-16-DECOMMISSION-RETIREMENT-CARDS-EN-JA-V1.md"
JSON_PATH = BASE / "approved-16-decommission-retirement-cards-en-ja-v1.json"

EXPECTED_SLUGS = {
    "hll", "icu_ext", "odbc_fdw", "pg_graphql", "pg_hashids", "pg_jieba",
    "pg_jsonschema", "pg_parquet", "pg_similarity", "pg_stat_kcache",
    "pg_statsinfo", "pg_tokenizer", "pg_uuidv7", "sqlite_fdw",
    "vectorscale", "zhparser",
}


class TestApproved16DecommissionRetirementCardsV1(unittest.TestCase):
    def setUp(self):
        self.md = MD_PATH.read_text(encoding="utf-8")
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_counts_and_slugs(self):
        self.assertEqual(self.data["entityCount"], 16)
        self.assertEqual(self.data["unitCounts"], {"en": 16, "ja": 16, "total": 32})
        self.assertEqual({i["slug"] for i in self.data["items"]}, EXPECTED_SLUGS)
        for item in self.data["items"]:
            for loc in ("en", "ja"):
                entry = item["locales"][loc]
                self.assertTrue(entry["ready"])
                self.assertEqual(entry["placeholders"], [])
                self.assertNotIn("{{", entry["card"])
                self.assertIn(item["slug"], self.md)

    def test_zero_placeholders(self):
        self.assertEqual(self.data["placeholderSummary"]["types"], [])
        self.assertEqual(self.data["placeholderSummary"]["totalOccurrences"], 0)

    def test_guards_all_false(self):
        for k, v in self.data["guards"].items():
            self.assertIs(v, False, f"guard {k} must be False")

    def test_public_safety(self):
        combined = self.md + "\n" + JSON_PATH.read_text(encoding="utf-8")
        self.assertNotIn("http://", combined)
        self.assertNotIn("https://", combined)
        self.assertNotIn("PERMISSION-", combined)
        self.assertNotIn("HOLD-", combined)
        self.assertNotIn("PRIVATE_WATCH", combined)
        self.assertNotIn("wrappers", combined)
        self.assertNotIn("pgsodium", combined)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", combined))
        self.assertIsNone(re.search(r"(ghp_|github_pat_|AKIA|BEGIN PRIVATE KEY)", combined))


if __name__ == "__main__":
    unittest.main()
