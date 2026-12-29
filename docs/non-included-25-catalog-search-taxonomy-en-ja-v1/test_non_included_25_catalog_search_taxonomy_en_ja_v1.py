import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "non-included-25-catalog-search-taxonomy-en-ja-v1.json"
MD_PATH = BASE_DIR / "NON-INCLUDED-25-CATALOG-SEARCH-TAXONOMY-EN-JA-V1.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
    r"private-prep",
    r"私的マスタ",
    r"HOLD-LIVE",
]

APPROVED_16 = {
    "pg_stat_kcache", "pg_uuidv7", "pg_similarity", "pg_jieba",
    "zhparser", "vectorscale", "icu_ext", "hll",
    "pg_hashids", "sqlite_fdw", "pg_graphql", "pg_jsonschema",
    "pg_statsinfo", "pg_tokenizer", "pg_parquet", "odbc_fdw",
}


class TestNonIncluded25CatalogSearchTaxonomyEnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_counts_and_no_approved_16_overlap(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        entries = d["entries"]
        self.assertEqual(len(entries), 25)
        uids = [e["unitId"] for e in entries]
        self.assertEqual(len(uids), len(set(uids)))
        groups = Counter(e["group"] for e in entries)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        for e in entries:
            self.assertNotIn(e["entityId"], APPROVED_16)
            for lang in ("en", "ja"):
                block = e[lang]
                self.assertFalse(block["filterFacet"]["included"])
                self.assertGreaterEqual(len(block["keywords"]), 4)
                self.assertGreaterEqual(len(block["tags"]), 2)
        c = d["counts"]
        self.assertEqual(c["readyUnitsTotal"], 50)
        self.assertEqual(c["readyUnitsEn"], 25)
        self.assertEqual(c["readyUnitsJa"], 25)
        self.assertEqual(c["remainingPlaceholderEntriesByType"], {"{{SEARCH_INDEX_UPDATED_UTC}}": 25})
        self.assertEqual(c["remainingPlaceholderUnitsByType"], {"{{SEARCH_INDEX_UPDATED_UTC}}": 50})

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
