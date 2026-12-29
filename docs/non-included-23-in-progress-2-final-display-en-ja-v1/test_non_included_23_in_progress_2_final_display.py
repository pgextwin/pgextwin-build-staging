import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "non-included-23-in-progress-2-final-display-en-ja.json"
MD_PATH = BASE_DIR / "NON-INCLUDED-23-IN-PROGRESS-2-FINAL-DISPLAY-EN-JA.md"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")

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


class TestNonIncluded23InProgress2FinalDisplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_derivation_counts(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")

        self.assertEqual(self.data["derivation"]["unconfirmedCount"], 0)
        self.assertEqual(len(self.data["derivation"]["removedFromInProgress8"]), 8)

        counts = self.data["counts"]
        self.assertEqual(counts["notIncludedProvisionalTotal"], 23)
        self.assertEqual(counts["inProgressListProvisionalTotal"], 2)
        self.assertEqual(counts["displayEntriesTotal"], 25)
        self.assertEqual(counts["enJaCopyUnitsTotal"], 50)
        self.assertEqual(
            counts["categoryProvisionalBreakdown"],
            {"in-progress": 2, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9},
        )

    def test_23_plus_2_items_and_en_ja_placeholder_parity(self):
        ni_items = self.data["notIncludedItems23"]
        ip_items = self.data["inProgressItems2"]
        self.assertEqual(len(ni_items), 23)
        self.assertEqual(len(ip_items), 2)
        self.assertEqual([x["id"] for x in ip_items], ["wrappers", "pgsodium"])

        cat_counts = {}
        for item in ni_items:
            cat_counts[item["category"]] = cat_counts.get(item["category"], 0) + 1
            self.assertTrue(item["officialUrl"].startswith("https://"), item["id"])
            self.assertTrue(item["lastReviewedOn"], item["id"])
            en_ph = set(PLACEHOLDER_RE.findall(item["en"]["displayCopy"]))
            ja_ph = set(PLACEHOLDER_RE.findall(item["ja"]["displayCopy"]))
            self.assertEqual(en_ph, ja_ph, f"Placeholder mismatch in {item['id']}")

        self.assertEqual(
            cat_counts,
            {"in-progress": 2, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9},
        )

        for item in ip_items:
            en_ph = set(PLACEHOLDER_RE.findall(item["en"]["displayCopy"]))
            ja_ph = set(PLACEHOLDER_RE.findall(item["ja"]["displayCopy"]))
            self.assertEqual(en_ph, ja_ph, f"Placeholder mismatch in inProgress:{item['id']}")

        # All declared placeholders must appear in both JSON and MD
        for ph in self.data["placeholders"]:
            self.assertIn(ph, self.json_raw, ph)
            self.assertIn(ph, self.md_text, ph)

    def test_deferred_7_handling(self):
        d7 = self.data["derivation"]["deferred7Handling"]
        self.assertEqual(
            sorted(d7["insideNotIncluded23"]),
            ["citus", "documentdb", "pg_mooncake", "pg_net", "zombodb"],
        )
        self.assertEqual(
            sorted(d7["outsideCatalog33"]),
            ["parquet_fdw", "parquet_s3_fdw"],
        )
        deferred_items = [x for x in self.data["notIncludedItems23"] if x["isDeferred"]]
        self.assertEqual(len(deferred_items), 5)

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
