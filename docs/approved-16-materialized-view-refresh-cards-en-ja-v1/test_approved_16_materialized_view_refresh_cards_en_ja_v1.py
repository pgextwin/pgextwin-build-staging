import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
JSON_PATH = BASE / "approved-16-materialized-view-refresh-cards-en-ja-v1.json"
MD_PATH = BASE / "APPROVED-16-MATERIALIZED-VIEW-REFRESH-CARDS-EN-JA-V1.md"

EXPECTED_EXTENSIONS = {
    "hll": "2.21",
    "icu_ext": "1.11.0",
    "odbc_fdw": "0.5.2.3 (rev 2)",
    "pg_graphql": "1.6.3",
    "pg_hashids": "1.2.1",
    "pg_jieba": "2.0.1",
    "pg_jsonschema": "0.3.4",
    "pg_parquet": "0.6.2",
    "pg_similarity": "1.0",
    "pg_stat_kcache": "2.3.2",
    "pg_statsinfo": "18.0",
    "pg_tokenizer": "0.1.1",
    "pg_uuidv7": "1.8.0",
    "sqlite_fdw": "2.5.0",
    "vectorscale": "0.9.1",
    "zhparser": "2.3",
}

FORBIDDEN_RE = re.compile(
    r"PRIVATE_WATCH|pgsodium|wrappers|hold 48|HOLD-|PERMISSION-|https?://|@[A-Za-z0-9.-]+|\{\{|\}\}|password|secret|ghp_|github_pat_"
)


class TestApproved16MaterializedViewRefreshCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_metadata_and_counts(self):
        meta = self.data["meta"]
        self.assertEqual(meta["readyEn"], 16)
        self.assertEqual(meta["readyJa"], 16)
        self.assertEqual(meta["totalUnits"], 32)
        self.assertEqual(meta["placeholderCount"], 0)
        self.assertEqual(meta["authorNotationJa"], "GeminiアプリTask担当")
        self.assertFalse(meta["overlapFound"])
        self.assertEqual(meta["pivotedFrom"]["overlappingPr"], 2049)
        units = self.data["units"]
        self.assertEqual(len(units), 32)
        self.assertEqual(sum(1 for u in units if u["lang"] == "en" and u["status"] == "ready"), 16)
        self.assertEqual(sum(1 for u in units if u["lang"] == "ja" and u["status"] == "ready"), 16)

    def test_extension_coverage_and_structure(self):
        units = self.data["units"]
        seen = {}
        for u in units:
            ext = u["extension"]
            self.assertIn(ext, EXPECTED_EXTENSIONS)
            self.assertEqual(u["version"], EXPECTED_EXTENSIONS[ext])
            self.assertEqual(len(u["mviewChecks"]), 3)
            for key in ("role", "preChangeVerification", "troubleshootingSteps"):
                self.assertTrue(u[key].strip())
            seen.setdefault(ext, set()).add(u["lang"])
            self.assertIn(u["id"], self.md)
        self.assertEqual(set(seen.keys()), set(EXPECTED_EXTENSIONS.keys()))
        for ext, langs in seen.items():
            self.assertEqual(langs, {"en", "ja"}, f"Missing language for {ext}")

    def test_public_safety_and_no_placeholders(self):
        json_text = JSON_PATH.read_text(encoding="utf-8")
        for label, text in (("JSON", json_text), ("MD", self.md)):
            m = FORBIDDEN_RE.search(text)
            self.assertIsNone(m, f"Forbidden token found in {label}: {m.group(0) if m else ''}")
            for marker in ("TBD", "TODO", "FIXME", "XXX", "[Insert", "[insert"):
                self.assertNotIn(marker, text, f"Placeholder {marker} found in {label}")


if __name__ == "__main__":
    unittest.main()
