import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "website-non-included-25-classification-copy-en-ja-v1.json")
MD_PATH = os.path.join(BASE_DIR, "WEBSITE-NON-INCLUDED-25-CLASSIFICATION-COPY-EN-JA-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestWebsiteNonIncluded25ClassificationCopyEnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_guards_and_counts(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        self.assertFalse(self.data["published"])
        for k, v in self.data["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        c = self.data["counts"]
        self.assertEqual(c["totalEntries"], 25)
        self.assertEqual(c["readyUnitsTotal"], 50)
        self.assertEqual(c["readyUnitsEn"], 25)
        self.assertEqual(c["readyUnitsJa"], 25)
        self.assertEqual(c["byGroupEntries"], {"not_included_23": 23, "in_progress_2": 2})
        self.assertEqual(c["byGroupUnits"], {"not_included_23": 46, "in_progress_2": 4})
        self.assertEqual(c["categoryDefinitionCount"], 4)

    def test_all_50_units_and_4_categories_complete(self):
        entries = self.data["entries"]
        self.assertEqual(len(entries), 25)
        self.assertEqual(len({e["unitId"] for e in entries}), 25)
        for cat, cdef in self.data["categoryDefinitions"].items():
            for lang in ("en", "ja"):
                for f in ("label", "misreadPrevention", "reasonExplanation", "swapOnTransition"):
                    self.assertTrue(cdef[lang][f].strip())
        for e in entries:
            for lang in ("en", "ja"):
                b = e[lang]
                for f in ("displayName", "classificationDisplay", "reasonSummary", "transitionSwapFields"):
                    self.assertTrue(b[f].strip(), f"{e['unitId']} {lang}.{f} empty")

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
