import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "public-apply-final-package-en-ja.json"
MD_PATH = BASE_DIR / "PUBLIC-APPLY-FINAL-PACKAGE-EN-JA.md"

FORBIDDEN_PUBLIC_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY",
    r"/working_dir/",
    r"/tmp/wt_",
    r"Hidenori",
    r"大石秀典",
    r"\bMuse\b",
    r"Geminiアプリ",
    r"HOLD-LIVE",
]


class TestPublicApplyFinalPackageEnJa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_210_numerator(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")

        c = self.data["counts"]
        self.assertEqual(c["baseManifestPairs"], 137)
        self.assertEqual(c["baseManifestLocalizedUnits"], 274)
        self.assertEqual(c["appliedDirectInputUnitsTotal"], 210)
        self.assertEqual(c["appliedEnUnits"], 93)
        self.assertEqual(c["appliedJaUnits"], 93)
        self.assertEqual(c["appliedSharedFieldUnits"], 24)
        self.assertEqual(c["distinctBRemainingPlaceholderTypes"], 20)

        br = c["breakdownBySource"]
        self.assertEqual(br["#1954_CONFIRMED_PG_MAJORS"], {"total": 96, "en": 36, "ja": 36, "shared": 24})
        self.assertEqual(br["#1955_A_confirmed"], {"total": 114, "en": 57, "ja": 57, "shared": 0})

    def test_only_b_placeholders_remain(self):
        rem = self.data["remainingBInventory"]["countsByPlaceholder"]
        self.assertNotIn("{{CLI_GUIDE_URL}}", rem)
        self.assertNotIn("{{SUPPORT_DISCUSSIONS_URL}}", rem)
        self.assertEqual(rem["{{UPSTREAM_REPO_URL}}"], 7)
        self.assertEqual(len(self.data["remainingBInventory"]["partialRemainders"]["{{UPSTREAM_REPO_URL}}_pending_7"]), 7)
        self.assertEqual(len(self.data["remainingBInventory"]["partialRemainders"]["{{CONFIRMED_PG_MAJORS}}_pending_10"]), 10)
        self.assertEqual(len(rem), 20)

        for e in self.data["entries"]:
            for ph in e["remainingPlaceholdersB"]:
                self.assertNotIn(ph, ("{{CLI_GUIDE_URL}}", "{{SUPPORT_DISCUSSIONS_URL}}"))
                self.assertIn(ph, e["remainingConfirmationConditions"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
