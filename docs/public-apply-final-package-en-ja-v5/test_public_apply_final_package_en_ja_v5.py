import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "public-apply-final-package-en-ja-v5.json"
MD_PATH = BASE_DIR / "PUBLIC-APPLY-FINAL-PACKAGE-EN-JA-V5.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
]


class TestPublicApplyFinalPackageEnJaV5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_and_546_numerator(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        self.assertEqual(d["humanFacingCopyOwner"], "Gemini app Task")
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        self.assertTrue(d["mergeVerification"]["zeroDuplicatesAndConflicts"])
        for k, v in d["mergeVerification"]["checks"].items():
            self.assertEqual(v, 0, f"conflict check {k} must be 0")
        c = d["counts"]
        self.assertEqual(c["appliedDirectInputUnitsTotal"], 546)
        self.assertEqual(c["appliedEnUnits"], 259)
        self.assertEqual(c["appliedJaUnits"], 259)
        self.assertEqual(c["appliedSharedFieldUnits"], 28)
        self.assertEqual(c["entriesWithAppliedReplacements"], 114)
        self.assertEqual(c["entriesWithNonApplicableResolutions1965"], 30)
        self.assertEqual(len(d["entries"]), 137)
        self.assertEqual(c["distinctBRemainingPlaceholderTypes"], 10)
        self.assertEqual(
            sum(v["total"] for v in c["breakdownBySource"].values()),
            546,
        )

    def test_remaining_b_10_types_consistency(self):
        d = self.data
        counts = d["remainingBInventory"]["countsByPlaceholder"]
        self.assertEqual(len(counts), 10)
        actual = Counter()
        for e in d["entries"]:
            for p in e["remainingPlaceholdersB"]:
                actual[p] += 1
        self.assertEqual(dict(actual), counts)
        self.assertNotIn("{{UPSTREAM_VERSION}}", counts)
        self.assertNotIn("{{PREVIOUS_PACKAGE_TAG}}", counts)
        self.assertEqual(counts["{{CONFIRMED_PG_MAJORS}}"], 63)
        self.assertEqual(counts["{{PG_MAJOR}}"], 11)

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
