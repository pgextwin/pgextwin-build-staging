import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "en-ja-confirmed-facts-correction-pack.json"
MD_PATH = BASE_DIR / "EN-JA-CONFIRMED-FACTS-CORRECTION-PACK.md"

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


class TestEnJaConfirmedFactsCorrectionPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_audit_scope(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")

        scope = self.data["auditScope"]
        self.assertEqual(scope["auditedPrCount"], 23)
        self.assertEqual(scope["vectorscaleWindows2Or3ContradictionsFound"], 0)
        self.assertEqual(scope["prsRequiringCorrectionCount"], 9)
        self.assertEqual(scope["verifiedCleanNoCorrectionNeededCount"], 14)
        self.assertEqual(scope["prsRequiringCorrectionCount"] + scope["verifiedCleanNoCorrectionNeededCount"], 23)

    def test_correction_counts_and_replacement_integrity(self):
        corrs = self.data["corrections"]
        counts = self.data["counts"]
        self.assertEqual(len(corrs), 96)
        self.assertEqual(counts["correctionPackTotalUnits"], 96)
        self.assertEqual(counts["enUnits"], 36)
        self.assertEqual(counts["jaUnits"], 36)
        self.assertEqual(counts["sharedFieldUnits"], 24)

        pg18_only_4 = {"icu_ext", "hll", "pg_hashids", "sqlite_fdw"}
        for c in corrs:
            self.assertIn("{{CONFIRMED_PG_MAJORS}}", c["before"], c["correctionId"])
            self.assertNotIn("{{CONFIRMED_PG_MAJORS}}", c["after"], c["correctionId"])
            self.assertNotEqual(c["before"], c["after"], c["correctionId"])
            if c["extension"] in pg18_only_4:
                self.assertIn("PG18", c["after"], c["correctionId"])
            elif c["extension"] == "pg_statsinfo":
                self.assertIn("PG18", c["after"], c["correctionId"])
            elif c["extension"] == "pg_tokenizer":
                self.assertTrue("PG15-18" in c["after"] or "PG15–18" in c["after"], c["correctionId"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
