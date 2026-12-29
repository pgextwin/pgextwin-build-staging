import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "ogp-twitter-card-delta-41-en-ja-v1.json"
MD_PATH = BASE_DIR / "OGP-TWITTER-CARD-DELTA-41-EN-JA-V1.md"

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

REQUIRED_DELTA_KEYS = (
    "og:type",
    "og:site_name",
    "og:url",
    "og:locale",
    "og:locale:alternate",
    "og:image",
    "og:image:alt",
    "twitter:card",
    "twitter:image",
    "twitter:image:alt",
    "inheritedFrom1967",
)

FORBIDDEN_DUPLICATE_KEYS = ("og:title", "og:description", "twitter:title", "twitter:description", "ogTitle", "ogDescription")


class TestOgpTwitterCardDelta41EnJaV1(unittest.TestCase):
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
        self.assertEqual(len(d["entries"]), 41)
        uids = [e["unitId"] for e in d["entries"]]
        self.assertEqual(len(uids), len(set(uids)))
        groups = Counter(e["group"] for e in d["entries"])
        self.assertEqual(groups["approved_16"], 16)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        c = d["counts"]
        self.assertEqual(c["readyUnitsTotal"], 82)
        self.assertEqual(c["readyUnitsEn"], 41)
        self.assertEqual(c["readyUnitsJa"], 41)

    def test_delta_fields_no_1967_duplication_and_placeholders(self):
        ph_entries = Counter()
        ph_units = Counter()
        for e in self.data["entries"]:
            e_phs = set()
            for lang, exp_loc, exp_alt in (("en", "en_US", "ja_JP"), ("ja", "ja_JP", "en_US")):
                block = e[lang]
                for fk in FORBIDDEN_DUPLICATE_KEYS:
                    self.assertNotIn(fk, block, f"duplicate key {fk} must not be recreated in {e['unitId']}.{lang}")
                for rk in REQUIRED_DELTA_KEYS:
                    self.assertIn(rk, block, f"missing {rk} in {e['unitId']}.{lang}")
                self.assertEqual(block["og:type"], "website")
                self.assertEqual(block["og:site_name"], "pgextwin")
                self.assertEqual(block["og:locale"], exp_loc)
                self.assertEqual(block["og:locale:alternate"], exp_alt)
                self.assertEqual(block["twitter:card"], "summary")
                self.assertTrue(block["og:url"].startswith("https://pgextwin.github.io/catalog/"))
                found = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(block, ensure_ascii=False)))
                for p in found:
                    ph_units[p] += 1
                    e_phs.add(p)
            for p in e_phs:
                ph_entries[p] += 1
        self.assertEqual(dict(ph_entries), {"{{OG_IMAGE_URL}}": 41})
        self.assertEqual(dict(ph_units), {"{{OG_IMAGE_URL}}": 82})

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
