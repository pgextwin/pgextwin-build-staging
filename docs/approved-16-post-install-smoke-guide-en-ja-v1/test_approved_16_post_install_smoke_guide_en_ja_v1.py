import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "approved-16-post-install-smoke-guide-en-ja-v1.json")
MD_PATH = os.path.join(BASE_DIR, "APPROVED-16-POST-INSTALL-SMOKE-GUIDE-EN-JA-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestApproved16PostInstallSmokeGuideEnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_guards_counts_and_zero_placeholders(self):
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
        self.assertEqual(c["remainingPlaceholderTypes"], 0)
        self.assertEqual(c["remainingPlaceholderUnits"], 0)

    def test_all_16_entries_complete(self):
        entries = self.data["entries"]
        self.assertEqual(len(entries), 16)
        self.assertEqual(len({e["entityId"] for e in entries}), 16)
        for e in entries:
            self.assertTrue(e["smokeSql"].strip().upper().startswith("SELECT"))
            for lang in ("en", "ja"):
                b = e[lang]
                for f in ("displayName", "purpose", "smokeSql", "expectedSignal", "caution"):
                    self.assertTrue(b[f].strip(), f"{e['entityId']} {lang}.{f} empty")

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
