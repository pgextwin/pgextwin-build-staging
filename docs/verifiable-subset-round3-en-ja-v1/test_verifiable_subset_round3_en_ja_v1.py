import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "verifiable-subset-round3-en-ja-v1.json"
MD_PATH = BASE_DIR / "VERIFIABLE-SUBSET-ROUND3-EN-JA-V1.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
]


class TestVerifiableSubsetRound3EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_and_numerators(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        c = d["counts"]
        self.assertEqual(c["baseV4ReplacedUnitsTotal"], 538)
        self.assertEqual(c["round3DeltaEnUnits"], 4)
        self.assertEqual(c["round3DeltaJaUnits"], 4)
        self.assertEqual(c["round3DeltaSharedUnits"], 0)
        self.assertEqual(c["round3DeltaUnitsTotal"], 8)
        self.assertEqual(c["cumulativeEnUnits"], 259)
        self.assertEqual(c["cumulativeJaUnits"], 259)
        self.assertEqual(c["cumulativeSharedUnits"], 28)
        self.assertEqual(c["cumulativeReplacedUnitsTotal"], 546)
        self.assertEqual(c["round3ValueReplacedEntries"], 2)
        self.assertEqual(c["round3NonApplicableResolvedEntries"], 30)
        self.assertEqual(c["cumulativeEntriesWithAppliedReplacements"], 114)

    def test_remaining_b_10_types(self):
        counts = self.data["remainingBInventory"]["countsByPlaceholder"]
        self.assertEqual(len(counts), 10)
        self.assertNotIn("{{UPSTREAM_VERSION}}", counts)
        self.assertNotIn("{{PREVIOUS_PACKAGE_TAG}}", counts)
        self.assertEqual(counts["{{CONFIRMED_PG_MAJORS}}"], 63)
        self.assertEqual(counts["{{PG_MAJOR}}"], 11)
        self.assertEqual(len(self.data["round3Audit12Types"]), 12)

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
