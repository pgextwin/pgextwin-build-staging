import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "b-remaining-verifiable-replacements.json"
MD_PATH = BASE_DIR / "B-REMAINING-VERIFIABLE-REPLACEMENTS.md"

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


class TestBRemainingVerifiableReplacements(unittest.TestCase):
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
        self.assertEqual(c["resolvedPairsTotal"], 9)
        self.assertEqual(c["resolvedUpstreamRepoUrlPairs"], 7)
        self.assertEqual(c["resolvedInProgressCountPairs"], 2)
        self.assertEqual(c["resolvedEnUnits"], 9)
        self.assertEqual(c["resolvedJaUnits"], 9)
        self.assertEqual(c["resolvedSharedFieldUnits"], 0)
        self.assertEqual(c["resolvedTotalLocalizedUnits"], 18)
        self.assertEqual(c["unreplacedFromTargetedScope"], 0)
        self.assertEqual(c["remainingBTypesBefore"], 20)
        self.assertEqual(c["remainingBTypesAfter"], 18)
        self.assertEqual(len(self.data["remainingBPlaceholderTypesAfter"]), 18)
        self.assertNotIn("{{UPSTREAM_REPO_URL}}", self.data["remainingBPlaceholderTypesAfter"])
        self.assertNotIn("{{CONFIRMED_IN_PROGRESS_COUNT}}", self.data["remainingBPlaceholderTypesAfter"])

    def test_replacement_entries_dual_verified(self):
        reps = self.data["replacements"]
        self.assertEqual(len(reps), 9)
        urls = [r for r in reps if r["placeholder"] == "{{UPSTREAM_REPO_URL}}"]
        cnts = [r for r in reps if r["placeholder"] == "{{CONFIRMED_IN_PROGRESS_COUNT}}"]
        self.assertEqual(len(urls), 7)
        self.assertEqual(len(cnts), 2)
        for u in urls:
            self.assertTrue(u["enValue"].startswith("https://github.com/"))
            self.assertEqual(u["enValue"], u["jaValue"])
            self.assertIn("gh api repos/", u["liveRepoVerification"])
        for k in cnts:
            self.assertEqual(k["enValue"], "2")
            self.assertEqual(k["jaValue"], "2")

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
