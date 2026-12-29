import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "search-seo-meta-41-en-ja-v1.json"
MD_PATH = BASE_DIR / "SEARCH-SEO-META-41-EN-JA-V1.md"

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
]

REQUIRED_FIELDS = ("title", "metaDescription", "ogTitle", "ogDescription", "searchKeywords")


class TestSearchSeoMeta41EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_and_counts_41_82(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        entries = d["entries"]
        self.assertEqual(len(entries), 41)
        unit_ids = [e["unitId"] for e in entries]
        self.assertEqual(len(unit_ids), len(set(unit_ids)), "duplicate unitId found")
        groups = Counter(e["group"] for e in entries)
        self.assertEqual(groups["approved_16"], 16)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        c = d["counts"]
        self.assertEqual(c["readyUnitsTotal"], 82)
        self.assertEqual(c["readyUnitsEn"], 41)
        self.assertEqual(c["readyUnitsJa"], 41)

    def test_all_82_units_complete_and_deferred_not_included(self):
        ph_units = Counter()
        ph_entries = Counter()
        seen_ids = set()
        for e in self.data["entries"]:
            seen_ids.add(e["entityId"])
            entry_phs = set()
            for lang in ("en", "ja"):
                block = e[lang]
                for f in REQUIRED_FIELDS:
                    self.assertIn(f, block, f"missing {f} in {e['unitId']}.{lang}")
                    if f == "searchKeywords":
                        self.assertIsInstance(block[f], list)
                        self.assertGreaterEqual(len(block[f]), 4)
                    else:
                        self.assertIsInstance(block[f], str)
                        self.assertGreater(len(block[f].strip()), 10)
                found = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(block, ensure_ascii=False)))
                for p in found:
                    ph_units[p] += 1
                    entry_phs.add(p)
            for p in entry_phs:
                ph_entries[p] += 1
            if e["group"] == "not_included_23":
                self.assertIn("not included", e["en"]["metaDescription"].lower())
                self.assertIn("非収録", e["ja"]["metaDescription"])
            if e["group"] == "in_progress_2":
                self.assertIn("in progress", e["en"]["metaDescription"].lower())
                self.assertIn("対応中", e["ja"]["metaDescription"])
        self.assertNotIn("parquet_fdw", seen_ids)
        self.assertNotIn("parquet_s3_fdw", seen_ids)
        self.assertEqual(dict(ph_entries), {"{{CONFIRMED_PG_MAJORS}}": 9})
        self.assertEqual(dict(ph_units), {"{{CONFIRMED_PG_MAJORS}}": 18})

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
