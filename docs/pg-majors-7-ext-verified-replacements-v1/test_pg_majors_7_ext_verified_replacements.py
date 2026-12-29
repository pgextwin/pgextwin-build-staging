import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pg-majors-7-ext-verified-replacements.json"
MD_PATH = BASE_DIR / "PG-MAJORS-7-EXT-VERIFIED-REPLACEMENTS.md"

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
    r"Geminiアプリ",
    r"HOLD-LIVE",
]


class TestPgMajors7ExtVerifiedReplacements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_scope(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")
        self.assertEqual(len(self.data["scope"]["targeted7Extensions"]), 7)
        for ex in ("pg_jsonschema", "pg_graphql", "pg_parquet", "pg_statsinfo", "pg_tokenizer"):
            self.assertNotIn(ex, self.data["scope"]["targeted7Extensions"])

    def test_counts_and_replacements(self):
        c = self.data["counts"]
        self.assertEqual(c["targetedManifestEntriesIn1956"], 49)
        self.assertEqual(c["confirmedExtensionsCount"], 1)
        self.assertEqual(c["confirmedManifestEntriesCount"], 7)
        self.assertEqual(c["replacedDirectInputUnitsTotal"], 16)
        self.assertEqual(c["replacedEnUnits"], 6)
        self.assertEqual(c["replacedJaUnits"], 6)
        self.assertEqual(c["replacedSharedFieldUnits"], 4)
        self.assertEqual(c["unreplacedExtensionsCount"], 6)
        self.assertEqual(c["unreplacedManifestEntriesCount"], 42)
        self.assertEqual(c["remainingBTypesAfterThisPack"], 18)
        self.assertEqual(c["remainingConfirmedPgMajorsEntriesBefore"], 70)
        self.assertEqual(c["remainingConfirmedPgMajorsEntriesAfter"], 63)

        reps = self.data["replacements"]
        self.assertEqual(len(reps), 16)
        for r in reps:
            self.assertEqual(r["extension"], "pg_uuidv7")
            self.assertIn("{{CONFIRMED_PG_MAJORS}}", r["before"])
            self.assertNotIn("{{CONFIRMED_PG_MAJORS}}", r["after"])
            self.assertIn("15", r["after"])
            self.assertIn("19", r["after"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
