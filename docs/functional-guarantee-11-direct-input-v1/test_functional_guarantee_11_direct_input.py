import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "functional-guarantee-11-direct-input.json"
MD_PATH = BASE_DIR / "FUNCTIONAL-GUARANTEE-11-DIRECT-INPUT.md"

EXPECTED_IDS = [
    "parquet_fdw",
    "parquet_s3_fdw",
    "pg_parquet",
    "pg_graphql",
    "pg_jsonschema",
    "vectorscale",
    "wrappers",
    "pg_jieba",
    "pg_tokenizer",
    "zhparser",
    "pg_statsinfo",
]

EXCLUDED_IDS = [
    "pg_mooncake",
    "zombodb",
    "citus",
    "documentdb",
    "pg_net",
    "pg_stat_kcache",
    "pg_uuidv7",
    "pg_similarity",
    "odbc_fdw",
]

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
]


class TestFunctionalGuarantee11DirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")

    def test_safety_guards_and_progress(self):
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["noNewDenominatorsOrGates"])
        self.assertTrue(guards["publicSafeOnly"])
        for key in ("merged", "published", "formallyIncluded", "signed", "upstreamSent", "billed"):
            self.assertFalse(guards[key], f"safetyGuards.{key} must be False")

        p = self.data["progress"]
        self.assertEqual(p["functionalGuaranteeDirectInputBefore"], "0/11")
        self.assertEqual(p["functionalGuaranteeDirectInputAfter"], "11/11")
        self.assertEqual(p["decisionTableTotalItems"], 16)
        self.assertEqual(p["excludedNonIncludedItemsCount"], 5)
        self.assertEqual(p["formalInclusionCountUnchanged"], 0)
        self.assertEqual(self.data["sourceDecisionTablePr"]["number"], 1866)

    def test_eleven_target_items_and_exclusions(self):
        items = self.data["items"]
        ids = [i["id"] for i in items]
        self.assertEqual(ids, EXPECTED_IDS)
        for ex in EXCLUDED_IDS:
            self.assertNotIn(ex, ids)

        for item in items:
            self.assertIn("@", item["upstreamPin"])
            self.assertGreaterEqual(len(item["uncoveredUpstreamTests"]), 1)
            self.assertGreaterEqual(len(item["windowsSpecificChecks"]), 2)
            self.assertGreaterEqual(len(item["licenseAndNoticeFiles"]), 2)
            self.assertIn(item["id"], self.md_text)

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
