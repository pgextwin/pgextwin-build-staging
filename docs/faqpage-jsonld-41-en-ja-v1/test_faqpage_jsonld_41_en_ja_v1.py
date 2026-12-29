import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "faqpage-jsonld-41-en-ja-v1.json"
MD_PATH = BASE_DIR / "FAQPAGE-JSONLD-41-EN-JA-V1.md"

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


class TestFaqPageJsonLd41EnJaV1(unittest.TestCase):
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
        groups = Counter(e["group"] for e in entries)
        self.assertEqual(groups["approved_16"], 16)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        c = d["counts"]
        self.assertEqual(c["readyUnitsTotal"], 82)
        self.assertEqual(c["approved16Units"], 32)
        self.assertEqual(c["notIncluded23Units"], 46)
        self.assertEqual(c["inProgress2Units"], 4)

    def test_faqpage_schema_and_placeholders(self):
        ph_e = Counter()
        ph_u = Counter()
        for e in self.data["entries"]:
            ep = set()
            for lang in ("en", "ja"):
                obj = e[lang]
                self.assertEqual(obj["@context"], "https://schema.org")
                self.assertEqual(obj["@type"], "FAQPage")
                self.assertEqual(obj["inLanguage"], lang)
                self.assertEqual(len(obj["mainEntity"]), 2)
                for q in obj["mainEntity"]:
                    self.assertEqual(q["@type"], "Question")
                    self.assertEqual(q["acceptedAnswer"]["@type"], "Answer")
                found = set(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(obj, ensure_ascii=False)))
                for p in found:
                    ph_u[p] += 1
                    ep.add(p)
            for p in ep:
                ph_e[p] += 1
        self.assertEqual(dict(ph_e), self.data["counts"]["remainingPlaceholderEntriesByType"])
        self.assertEqual(dict(ph_u), self.data["counts"]["remainingPlaceholderUnitsByType"])

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
