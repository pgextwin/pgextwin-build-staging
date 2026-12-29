import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "approved-16-release-notes-final-input-table-en-ja-v1.json")
MD_PATH = os.path.join(BASE_DIR, "APPROVED-16-RELEASE-NOTES-FINAL-INPUT-TABLE-EN-JA-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestApproved16ReleaseNotesFinalInputTableEnJaV1(unittest.TestCase):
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
        self.assertEqual(c["totalExtensions"], 16)
        self.assertEqual(c["readyUnitsTotal"], 32)
        self.assertEqual(c["readyUnitsEn"], 16)
        self.assertEqual(c["readyUnitsJa"], 16)
        self.assertEqual(c["licenseVerifiedCount"], 5)
        self.assertEqual(c["licensePlaceholderCount"], 11)
        self.assertEqual(c["noticeConfirmedRequiredCount"], 4)
        self.assertEqual(c["noticePlaceholderCount"], 12)

    def test_all_16_entries_complete(self):
        entries = self.data["entries"]
        self.assertEqual(len(entries), 16)
        self.assertEqual(len({e["entityId"] for e in entries}), 16)
        for e in entries:
            self.assertTrue(e["version"].strip())
            self.assertGreaterEqual(len(e["pgMajors"]), 1)
            for lang in ("en", "ja"):
                b = e[lang]
                for f in ("heading", "pgMajorsLabel", "licenseText", "noticeText", "statusNote"):
                    self.assertTrue(b[f].strip(), f"{e['entityId']} {lang}.{f} empty")

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
