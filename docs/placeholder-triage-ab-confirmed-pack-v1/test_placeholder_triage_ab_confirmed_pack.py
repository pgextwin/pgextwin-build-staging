import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "placeholder-triage-ab-confirmed-pack.json"
MD_PATH = BASE_DIR / "PLACEHOLDER-TRIAGE-AB-CONFIRMED-PACK.md"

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


class TestPlaceholderTriageAbConfirmedPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_triage_22(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")

        self.assertEqual(len(self.data["triage22"]), 22)
        self.assertEqual(self.data["counts"]["totalEntryLevelPlaceholderTypes"], 22)
        self.assertEqual(self.data["counts"]["prior1954UnitsNotDuplicated"], 96)

    def test_confirmed_replacements_no_1954_overlap(self):
        reps = self.data["confirmedReplacementsA"]
        counts = self.data["counts"]
        self.assertEqual(len(reps), 57)
        self.assertEqual(counts["newConfirmedReplacementPairsA"], 57)
        self.assertEqual(counts["newConfirmedReplacementEnUnits"], 57)
        self.assertEqual(counts["newConfirmedReplacementJaUnits"], 57)
        self.assertEqual(counts["newConfirmedReplacementTotalLocalizedUnits"], 114)
        self.assertEqual(counts["newConfirmedSharedFieldUnits"], 0)
        self.assertEqual(counts["upstreamRepoUrlsVerified"], 9)
        self.assertEqual(counts["upstreamRepoUrlsPending"], 7)

        for r in reps:
            self.assertNotEqual(r["placeholder"], "{{CONFIRMED_PG_MAJORS}}", "Must not duplicate #1954")
            self.assertTrue(r["enValue"].startswith("https://"), r["unitId"])
            self.assertTrue(r["jaValue"].startswith("https://"), r["unitId"])
            self.assertNotIn("{{", r["enValue"], r["unitId"])
            self.assertNotIn("{{", r["jaValue"], r["unitId"])
            self.assertTrue(r["verificationSource"], r["unitId"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
