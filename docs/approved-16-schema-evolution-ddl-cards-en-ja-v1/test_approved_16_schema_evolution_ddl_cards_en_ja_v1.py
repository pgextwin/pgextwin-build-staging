import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "approved-16-schema-evolution-ddl-cards-en-ja-v1.json"
MD_PATH = BASE_DIR / "APPROVED-16-SCHEMA-EVOLUTION-DDL-CARDS-EN-JA-V1.md"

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
    "ddlChangePattern",
    "lockAndSafetyChecks",
    "transitionAndRollback",
    "postChangeVerification",
]


class TestApproved16SchemaEvolutionDdlCards(unittest.TestCase):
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
                self.assertEqual(len(card["lockAndSafetyChecks"]), 3)
            self.assertIn(f"`{ext['id']}`", self.md_text)

    def test_pivot_evidence_recorded(self):
        pivots = {p["overlappingPr"]: p["headSha"] for p in self.data["pivotedFrom"]}
        self.assertEqual(
            pivots.get(2021), "1c235adc5144342dccf94950c36e5ab095f5093c"
        )
        self.assertEqual(
            pivots.get(1993), "93fc854b2713166e65bcb2e8d6233f23626c5fc6"
        )
        self.assertEqual(
            pivots.get(1981), "9fdd3cf5fb48485e67c8f679797ac3f8814f330f"
        )

    def test_public_safety_and_no_placeholders(self):
        raw_json = JSON_PATH.read_text(encoding="utf-8")
        for token in FORBIDDEN_SUBSTRINGS:
            self.assertNotIn(token, raw_json, f"Forbidden token in JSON: {token}")
            self.assertNotIn(token, self.md_text, f"Forbidden token in MD: {token}")


if __name__ == "__main__":
    unittest.main()
