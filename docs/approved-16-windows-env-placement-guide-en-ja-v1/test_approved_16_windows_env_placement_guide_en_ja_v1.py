import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
MD_PATH = BASE / "APPROVED-16-WINDOWS-ENV-PLACEMENT-GUIDE-EN-JA-V1.md"
JSON_PATH = BASE / "approved-16-windows-env-placement-guide-en-ja-v1.json"

EXPECTED_SLUGS = {
    "hll", "icu_ext", "odbc_fdw", "pg_graphql", "pg_hashids", "pg_jieba",
    "pg_jsonschema", "pg_parquet", "pg_similarity", "pg_stat_kcache",
    "pg_statsinfo", "pg_tokenizer", "pg_uuidv7", "sqlite_fdw",
    "vectorscale", "zhparser",
}


class TestApproved16WindowsEnvPlacementGuideV1(unittest.TestCase):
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
                self.assertIn("{{PG_INSTALL_ROOT}}", entry["guide"])
                self.assertIn(item["slug"], self.md)

    def test_placeholder_count(self):
        occ = sum(
            item["locales"][loc]["guide"].count("{{PG_INSTALL_ROOT}}")
            for item in self.data["items"]
            for loc in ("en", "ja")
        )
        self.assertEqual(occ, 32)
        self.assertEqual(self.data["placeholderSummary"]["occurrences"]["{{PG_INSTALL_ROOT}}"], 32)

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
