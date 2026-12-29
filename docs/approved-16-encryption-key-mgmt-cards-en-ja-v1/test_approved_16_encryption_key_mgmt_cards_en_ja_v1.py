import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "approved-16-encryption-key-mgmt-cards-en-ja-v1.json"
MD_PATH = BASE / "APPROVED-16-ENCRYPTION-KEY-MGMT-CARDS-EN-JA-V1.md"

EXPECTED_EXTS = {
    "hll", "icu_ext", "odbc_fdw", "pg_graphql",
    "pg_hashids", "pg_jieba", "pg_jsonschema", "pg_parquet",
    "pg_similarity", "pg_stat_kcache", "pg_statsinfo", "pg_tokenizer",
    "pg_uuidv7", "sqlite_fdw", "vectorscale", "zhparser",
}

BANNED_RE = re.compile(
    r"PRIVATE_WATCH|pgsodium|wrappers|hold 48|HOLD-|PERMISSION-|https?://|@[A-Za-z0-9.-]+|\{\{|\}\}|password|secret|ghp_|github_pat_"
)
PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b")


class TestApproved16EncryptionKeyMgmtCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_metadata_and_counts(self):
        meta = self.data["meta"]
        self.assertEqual(meta["status"], "PRE_PUBLICATION_DRAFT")
        self.assertEqual(meta["authorRole"], "Gemini App Task")
        self.assertEqual(meta["authorNotationJa"], "GeminiアプリTask担当")
        self.assertEqual(meta["readyEn"], 16)
        self.assertEqual(meta["readyJa"], 16)
        self.assertEqual(meta["totalUnits"], 32)
        self.assertEqual(meta["placeholderCount"], 0)
        self.assertEqual(meta["pivotedFrom"]["prNumber"], 2029)
        self.assertEqual(meta["overlapFound"], False)

    def test_extension_coverage_and_structure(self):
        units = self.data["units"]
        self.assertEqual(len(units), 32)
        seen_en = set()
        seen_ja = set()
        required = (
            "unitId", "extension", "version", "pgMajorRange", "lang", "status",
            "inTransitAndAtRest", "keyAndCredentialHandling",
            "rotationAndRenewal", "leakagePrevention", "verificationItems",
        )
        for u in units:
            for k in required:
                self.assertIn(k, u)
            self.assertEqual(u["status"], "ready")
            self.assertGreaterEqual(len(u["verificationItems"]), 3)
            if u["lang"] == "en":
                seen_en.add(u["extension"])
            elif u["lang"] == "ja":
                seen_ja.add(u["extension"])
            else:
                self.fail(f"Unexpected lang: {u['lang']}")
        self.assertEqual(seen_en, EXPECTED_EXTS)
        self.assertEqual(seen_ja, EXPECTED_EXTS)

    def test_public_safety_and_no_placeholders(self):
        for name, text in (("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)):
            self.assertIsNone(BANNED_RE.search(text), f"Banned pattern found in {name}")
            self.assertIsNone(PLACEHOLDER_RE.search(text), f"Placeholder found in {name}")


if __name__ == "__main__":
    unittest.main()
