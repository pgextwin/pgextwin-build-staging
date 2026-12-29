import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "verifiable-subset-part2-en-ja-v1.json"
MD_PATH = BASE_DIR / "VERIFIABLE-SUBSET-PART2-EN-JA-V1.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
]


class TestVerifiableSubsetPart2EnJaV1(unittest.TestCase):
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
        self.assertEqual(c["baseV3ReplacedUnitsTotal"], 304)
        self.assertEqual(c["part2DeltaEnUnits"], 117)
        self.assertEqual(c["part2DeltaJaUnits"], 117)
        self.assertEqual(c["part2DeltaSharedUnits"], 0)
        self.assertEqual(c["part2DeltaUnitsTotal"], 234)
        self.assertEqual(c["cumulativeEnUnits"], 255)
        self.assertEqual(c["cumulativeJaUnits"], 255)
        self.assertEqual(c["cumulativeSharedUnits"], 28)
        self.assertEqual(c["cumulativeReplacedUnitsTotal"], 538)

    def test_remaining_b_12_types_and_reason_fix(self):
        rbi = self.data["remainingBInventory"]
        counts = rbi["countsByPlaceholder"]
        self.assertEqual(len(counts), 12)
        self.assertEqual(counts["{{CONFIRMED_PG_MAJORS}}"], 63)
        self.assertEqual(counts["{{PG_MAJOR}}"], 11)
        self.assertEqual(counts["{{UPSTREAM_VERSION}}"], 2)
        for eliminated in [
            "{{CATALOG_DETAIL_URL_EN}}",
            "{{CATALOG_DETAIL_URL_JA}}",
            "{{CATALOG_PAGE_URL_EN}}",
            "{{CATALOG_PAGE_URL_JA}}",
            "{{MIGRATION_NOTES_URL}}",
            "{{CLI_VERSION}}",
        ]:
            self.assertNotIn(eliminated, counts)
        self.assertIn("remaining 9 extensions", rbi["confirmationConditions"]["{{CONFIRMED_PG_MAJORS}}"])
        self.assertNotIn("remaining 10 extensions", self.md)

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
