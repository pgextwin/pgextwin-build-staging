import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "public-apply-final-package-en-ja-v4.json"
MD_PATH = BASE_DIR / "PUBLIC-APPLY-FINAL-PACKAGE-EN-JA-V4.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
]


class TestPublicApplyFinalPackageEnJaV4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_and_538_numerator(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        self.assertTrue(d["mergeVerification"]["zeroDuplicatesAndConflicts"])
        for k, v in d["mergeVerification"]["checks"].items():
            self.assertEqual(v, 0, f"conflict check {k} must be 0")
        c = d["counts"]
        self.assertEqual(c["appliedDirectInputUnitsTotal"], 538)
        self.assertEqual(c["appliedEnUnits"], 255)
        self.assertEqual(c["appliedJaUnits"], 255)
        self.assertEqual(c["appliedSharedFieldUnits"], 28)
        self.assertEqual(len(d["entries"]), 137)
        self.assertEqual(c["distinctBRemainingPlaceholderTypes"], 12)
        self.assertEqual(
            sum(v["total"] for v in c["breakdownBySource"].values()),
            538,
        )

    def test_remaining_b_12_types_consistency(self):
        d = self.data
        rbi = d["remainingBInventory"]
        counts = rbi["countsByPlaceholder"]
        self.assertEqual(len(counts), 12)
        actual = Counter()
        for e in d["entries"]:
            for p in e["remainingPlaceholdersB"]:
                actual[p] += 1
        self.assertEqual(dict(actual), counts)
        self.assertEqual(counts["{{CONFIRMED_PG_MAJORS}}"], 63)
        self.assertEqual(counts["{{PG_MAJOR}}"], 11)
        self.assertEqual(counts["{{UPSTREAM_VERSION}}"], 2)
        self.assertIn("remaining 9 extensions", rbi["confirmationConditions"]["{{CONFIRMED_PG_MAJORS}}"])
        self.assertNotIn("remaining 10 extensions", self.md)

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
