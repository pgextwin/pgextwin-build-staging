import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "b18-inventory-dual-verified-replacements.json"
MD_PATH = BASE_DIR / "B18-INVENTORY-DUAL-VERIFIED-REPLACEMENTS.md"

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


class TestB18InventoryDualVerifiedReplacements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_counts(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")

        c = self.data["counts"]
        self.assertEqual(c["bTypesBefore"], 18)
        self.assertEqual(c["bTypesAfter"], 18)
        self.assertEqual(c["resolvedUpstreamVersionPairs"], 30)
        self.assertEqual(c["resolvedEnUnits"], 30)
        self.assertEqual(c["resolvedJaUnits"], 30)
        self.assertEqual(c["resolvedSharedFieldUnits"], 0)
        self.assertEqual(c["resolvedTotalLocalizedUnits"], 60)
        self.assertEqual(c["upstreamVersionEntriesBefore"], 32)
        self.assertEqual(c["upstreamVersionEntriesAfter"], 2)
        self.assertEqual(c["unreplacedUpstreamVersionExtensions"], ["odbc_fdw"])
        self.assertEqual(len(self.data["inventory18"]), 18)

    def test_replacements_no_odbc_fdw(self):
        reps = self.data["replacements"]
        self.assertEqual(len(reps), 30)
        for r in reps:
            self.assertNotEqual(r["extension"], "odbc_fdw")
            self.assertEqual(r["placeholder"], "{{UPSTREAM_VERSION}}")
            self.assertEqual(r["enValue"], r["jaValue"])
            self.assertNotIn("{{", r["enValue"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
