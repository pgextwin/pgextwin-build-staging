import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "approved-16-announcement-uncovered-elements-en-ja-v1.json")
MD_PATH = os.path.join(BASE_DIR, "APPROVED-16-ANNOUNCEMENT-UNCOVERED-ELEMENTS-EN-JA-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestApproved16AnnouncementUncoveredElementsEnJaV1(unittest.TestCase):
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
        self.assertEqual(c["targetExtensions"], 16)
        self.assertEqual(c["readyUnitsTotal"], 8)
        self.assertEqual(c["readyUnitsEn"], 4)
        self.assertEqual(c["readyUnitsJa"], 4)

    def test_all_4_elements_en_ja_present(self):
        elems = self.data["elements"]
        self.assertEqual(len(elems), 4)
        for name, item in elems.items():
            for lang in ("en", "ja"):
                self.assertTrue(item[lang]["body"].strip(), f"{name}.{lang}.body empty")

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
