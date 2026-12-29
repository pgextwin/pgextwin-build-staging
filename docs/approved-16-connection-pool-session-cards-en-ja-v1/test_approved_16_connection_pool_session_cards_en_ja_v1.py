import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "approved-16-connection-pool-session-cards-en-ja-v1.json"
MD_PATH = BASE_DIR / "APPROVED-16-CONNECTION-POOL-SESSION-CARDS-EN-JA-V1.md"

EXPECTED_IDS = [
    "hll",
    "icu_ext",
    "odbc_fdw",
    "pg_graphql",
    "pg_hashids",
    "pg_jieba",
    "pg_jsonschema",
    "pg_parquet",
    "pg_similarity",
    "pg_stat_kcache",
    "pg_statsinfo",
    "pg_tokenizer",
    "pg_uuidv7",
    "sqlite_fdw",
    "vectorscale",
    "zhparser",
]

FORBIDDEN_SUBSTRINGS = [
    "PRIVATE_WATCH",
    "pgsodium",
    "wrappers",
    "hold 48",
    "HOLD-",
    "PERMISSION-",
    "http://",
    "https://",
    "@",
    "{{",
    "}}",
]

REQUIRED_FIELDS = [
    "poolingCompatibility",
    "sessionStateChecks",
    "connectionLifecycle",
    "poolingRiskSignals",
    "consultationEvidence",
]


class TestApproved16ConnectionPoolSessionCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")

    def test_metadata_and_counts(self):
        self.assertEqual(self.data["status"], "pre-publication-staging-draft")
        self.assertEqual(self.data["authorRole"], "Gemini App Task")
        self.assertEqual(self.data["authorNotationJa"], "GeminiアプリTask担当")
        counts = self.data["counts"]
        self.assertEqual(counts["extensions"], 16)
        self.assertEqual(counts["languages"], 2)
        self.assertEqual(counts["totalUnits"], 32)
        self.assertEqual(counts["readyEn"], 16)
        self.assertEqual(counts["readyJa"], 16)
        self.assertEqual(counts["placeholders"], 0)
        for guard_name, guard_value in self.data["guards"].items():
            self.assertFalse(guard_value, f"Guard {guard_name} must be False")

    def test_extension_coverage_and_structure(self):
        ids = [ext["id"] for ext in self.data["extensions"]]
        self.assertEqual(ids, EXPECTED_IDS)
        for ext in self.data["extensions"]:
            self.assertTrue(ext["version"])
            self.assertTrue(ext["pgMajors"])
            for lang in ("en", "ja"):
                card = ext[lang]
                for field in REQUIRED_FIELDS:
                    self.assertIn(field, card)
                    self.assertTrue(card[field])
                self.assertEqual(len(card["sessionStateChecks"]), 3)
            self.assertIn(f"`{ext['id']}`", self.md_text)

    def test_pivot_evidence_recorded(self):
        pivots = {p["overlappingPr"]: p["headSha"] for p in self.data["pivotedFrom"]}
        self.assertEqual(
            pivots.get(2020), "19bf67861b97f6ecb2382ce7418483fc00bd27d0"
        )
        self.assertEqual(
            pivots.get(1979), "21573c71a7e9c2fc5dc5ad990af2b8d55aeb9d41"
        )
        self.assertEqual(
            pivots.get(1947), "5cf69a549a2b5aa5b684840b6ac47af4b26f0222"
        )

    def test_public_safety_and_no_placeholders(self):
        raw_json = JSON_PATH.read_text(encoding="utf-8")
        for token in FORBIDDEN_SUBSTRINGS:
            self.assertNotIn(token, raw_json, f"Forbidden token in JSON: {token}")
            self.assertNotIn(token, self.md_text, f"Forbidden token in MD: {token}")


if __name__ == "__main__":
    unittest.main()
