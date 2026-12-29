import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "comparison-selection-guide-41-en-ja-v1.json")
MD_PATH = os.path.join(BASE_DIR, "COMPARISON-SELECTION-GUIDE-41-EN-JA-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestComparisonSelectionGuide41EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_guards_counts_and_placeholders(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        self.assertFalse(self.data["published"])
        for k, v in self.data["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")

        counts = self.data["counts"]
        self.assertEqual(counts["totalEntities"], 41)
        self.assertEqual(counts["readyUnitsTotal"], 82)
        self.assertEqual(counts["readyUnitsEn"], 41)
        self.assertEqual(counts["readyUnitsJa"], 41)
        self.assertEqual(counts["byGroupEntities"], {"approved_16": 16, "not_included_23": 23, "in_progress_2": 2})
        self.assertEqual(counts["byGroupUnits"], {"approved_16": 32, "not_included_23": 46, "in_progress_2": 4})
        self.assertEqual(counts["remainingPlaceholderTypes"], 1)
        self.assertEqual(counts["remainingPlaceholderUnits"], 18)

    def test_all_82_units_complete_and_alternatives_grounded(self):
        entries = self.data["entries"]
        self.assertEqual(len(entries), 41)
        valid_ids = {e["entityId"] for e in entries}
        unit_ids = [e["unitId"] for e in entries]
        self.assertEqual(len(set(unit_ids)), 41)

        ph_units = 0
        for e in entries:
            for lang in ("en", "ja"):
                block = e[lang]
                self.assertTrue(block["displayName"].strip())
                self.assertGreaterEqual(len(block["goodFor"]), 2)
                self.assertGreaterEqual(len(block["notGoodFor"]), 2)
                self.assertTrue(block["selectionNotes"].strip())
                self.assertIsInstance(block["alternatives"], list)
                for alt in block["alternatives"]:
                    self.assertIn(alt["entityId"], valid_ids)
                    self.assertTrue(alt["reason"].strip())
            if e["remainingPlaceholders"]:
                ph_units += 2
                for p in e["remainingPlaceholders"]:
                    self.assertIn(p, e["en"]["selectionNotes"])
                    self.assertIn(p, e["ja"]["selectionNotes"])
        self.assertEqual(ph_units, 18)

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
