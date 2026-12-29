import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "public-apply-en-ja-manifest.json"
MD_PATH = BASE_DIR / "PUBLIC-APPLY-EN-JA-MANIFEST.md"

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


class TestPublicApplyEnJaManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_and_source_prs(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")
        self.assertEqual(len(self.data["sourcePrs"]), 12)
        for pr in ("#1935", "#1937", "#1938", "#1942", "#1943", "#1944", "#1946", "#1947", "#1948", "#1949", "#1951", "#1952"):
            self.assertIn(pr, self.data["sourcePrs"])

    def test_counts_and_en_ja_parity(self):
        counts = self.data["counts"]
        entries = self.data["entries"]
        self.assertEqual(counts["enJaPairsTotal"], 137)
        self.assertEqual(counts["enUnitsTotal"], 137)
        self.assertEqual(counts["jaUnitsTotal"], 137)
        self.assertEqual(counts["totalLocalizedUnits"], 274)
        self.assertEqual(len(entries), 137)

        for e in entries:
            self.assertIs(e["enJaPair"]["en"], True)
            self.assertIs(e["enJaPair"]["ja"], True)
            self.assertTrue(e["targetApplyPath"])
            self.assertTrue(e["hasRemainingPlaceholders"])
            self.assertEqual(set(e["placeholdersRemaining"]), set(e["pendingReasons"].keys()))

        self.assertEqual(sum(1 for e in entries if e["scope"] == "approved_16_extension"), 112)
        self.assertEqual(sum(1 for e in entries if e["scope"] == "non_included_23"), 23)
        self.assertEqual(sum(1 for e in entries if e["scope"] == "in_progress_2"), 2)

    def test_constraints_and_wrappers_preserved(self):
        entries = self.data["entries"]
        pc = self.data["policyChecks"]
        for k, v in pc.items():
            if isinstance(v, bool):
                self.assertIs(v, True, k)
        self.assertEqual(pc["newExtensionsWindows1Count"], 15)
        self.assertEqual(pc["odbcFdwWindows2Count"], 1)

        # Spot-check constraint flags on release_notes layer for special extensions
        by_id = {e["unitId"]: e for e in entries}
        self.assertIs(by_id["release_notes:vectorscale"]["constraintsPreserved"]["vectorscaleWindows2And3ExcludedAsInitial"], True)
        self.assertIs(by_id["release_notes:vectorscale"]["constraintsPreserved"]["vectorscalePermanentAggregateNotice"], True)
        self.assertIs(by_id["release_notes:odbc_fdw"]["constraintsPreserved"]["odbcFdwWindows2ForkSwitch"], True)
        self.assertIs(by_id["release_notes:odbc_fdw"]["constraintsPreserved"]["newExtensionWindows1"], False)
        self.assertIs(by_id["release_notes:pg_statsinfo"]["constraintsPreserved"]["pgStatsinfoPg18SingleSlotLeadNoCreateExtension"], True)
        self.assertIs(by_id["release_notes:pg_tokenizer"]["constraintsPreserved"]["pgTokenizerPg15To18Only"], True)
        self.assertIs(by_id["release_notes:pg_parquet"]["constraintsPreserved"]["pgParquetRedistributionNotice"], True)
        self.assertIs(by_id["release_notes:pg_uuidv7"]["constraintsPreserved"]["pgUuidv7Mpl2CorrespondingSourceZipRequired"], True)

        self.assertIs(by_id["not_included_page:wrappers"]["wrappersMaintainedInProgress"], True)
        self.assertIs(by_id["in_progress_list:wrappers"]["wrappersMaintainedInProgress"], True)

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
