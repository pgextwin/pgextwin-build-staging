import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "public-apply-final-package-en-ja-v2.json"
MD_PATH = BASE_DIR / "PUBLIC-APPLY-FINAL-PACKAGE-EN-JA-V2.md"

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


class TestPublicApplyFinalPackageEnJaV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_244_numerator(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")

        c = self.data["counts"]
        self.assertEqual(c["baseManifestPairs"], 137)
        self.assertEqual(c["baseManifestLocalizedUnits"], 274)
        self.assertEqual(c["appliedDirectInputUnitsTotal"], 244)
        self.assertEqual(c["appliedEnUnits"], 108)
        self.assertEqual(c["appliedJaUnits"], 108)
        self.assertEqual(c["appliedSharedFieldUnits"], 28)
        self.assertEqual(c["distinctBRemainingPlaceholderTypes"], 18)

        br = c["breakdownBySource"]
        self.assertEqual(br["#1954_CONFIRMED_PG_MAJORS_6ext"], {"total": 96, "en": 36, "ja": 36, "shared": 24})
        self.assertEqual(br["#1955_A_confirmed"], {"total": 114, "en": 57, "ja": 57, "shared": 0})
        self.assertEqual(br["#1957_verifiable_B"], {"total": 18, "en": 9, "ja": 9, "shared": 0})
        self.assertEqual(br["#1958_pg_uuidv7_PG15_19"], {"total": 16, "en": 6, "ja": 6, "shared": 4})

    def test_remaining_b_18_types_only(self):
        rem = self.data["remainingBInventory"]["countsByPlaceholder"]
        self.assertEqual(len(rem), 18)
        for eliminated in ("{{CLI_GUIDE_URL}}", "{{SUPPORT_DISCUSSIONS_URL}}", "{{UPSTREAM_REPO_URL}}", "{{CONFIRMED_IN_PROGRESS_COUNT}}"):
            self.assertNotIn(eliminated, rem)
        self.assertEqual(rem["{{CONFIRMED_PG_MAJORS}}"], 63)
        self.assertEqual(len(self.data["remainingBInventory"]["remainingPgMajorsExtensions9"]), 9)

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
