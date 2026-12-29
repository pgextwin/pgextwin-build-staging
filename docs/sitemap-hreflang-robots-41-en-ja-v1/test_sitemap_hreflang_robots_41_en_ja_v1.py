import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "sitemap-hreflang-robots-41-en-ja-v1.json"
MD_PATH = BASE_DIR / "SITEMAP-HREFLANG-ROBOTS-41-EN-JA-V1.md"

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


class TestSitemapHreflangRobots41EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_and_counts_82_plus_4(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        self.assertEqual(len(d["entries"]), 41)
        self.assertEqual(len(d["commonPages"]), 2)
        uids = [e["unitId"] for e in d["entries"]]
        self.assertEqual(len(uids), len(set(uids)))
        groups = Counter(e["group"] for e in d["entries"])
        self.assertEqual(groups["approved_16"], 16)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        c = d["counts"]
        self.assertEqual(c["readyEntityUnitsTotal"], 82)
        self.assertEqual(c["readyEntityUnitsEn"], 41)
        self.assertEqual(c["readyEntityUnitsJa"], 41)
        self.assertEqual(c["allUnitsIncludingCommon"], 86)

    def test_hreflang_reciprocity_robots_and_placeholders(self):
        d = self.data
        self.assertIn(
            "Sitemap: https://pgextwin.github.io/catalog/sitemap.xml",
            d["robotsTxt"]["lines"],
        )
        ph_entity_units = Counter()
        ph_all_units = Counter()
        for e in d["entries"]:
            en = e["en"]
            ja = e["ja"]
            # Reciprocal hreflang check
            self.assertEqual(en["hreflang"], ja["hreflang"])
            self.assertEqual(en["hreflang"]["en"], en["loc"])
            self.assertEqual(en["hreflang"]["ja"], ja["loc"])
            self.assertEqual(en["hreflang"]["x-default"], en["loc"])
            for unit in (en, ja):
                found = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(unit, ensure_ascii=False)))
                for p in found:
                    ph_entity_units[p] += 1
                    ph_all_units[p] += 1
        for cp in d["commonPages"]:
            en = cp["en"]
            ja = cp["ja"]
            self.assertEqual(en["hreflang"], ja["hreflang"])
            self.assertEqual(en["hreflang"]["en"], en["loc"])
            self.assertEqual(en["hreflang"]["ja"], ja["loc"])
            self.assertEqual(en["hreflang"]["x-default"], en["loc"])
            for unit in (en, ja):
                found = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(unit, ensure_ascii=False)))
                for p in found:
                    ph_all_units[p] += 1
        self.assertEqual(
            dict(ph_entity_units),
            d["counts"]["remainingPlaceholderEntityUnitsByType"],
        )
        self.assertEqual(
            dict(ph_all_units),
            d["counts"]["remainingPlaceholderAllUnitsIncludingCommonByType"],
        )

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
