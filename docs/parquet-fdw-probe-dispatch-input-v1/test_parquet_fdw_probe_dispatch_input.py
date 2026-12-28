import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "parquet-fdw-probe-dispatch-input.json"
MD_PATH = BASE_DIR / "PARQUET-FDW-PROBE-DISPATCH-INPUT.md"

EXPECTED_IDS = ["parquet_fdw", "parquet_s3_fdw"]
EXCLUDED_IDS = ["pg_stat_kcache", "pg_uuidv7", "pg_similarity", "odbc_fdw"]
FORBIDDEN_TOKENS = ["hold48", "private-prep", "/working_dir/", "TBD", "[Insert", "\ufffd"]


class TestParquetFdwProbeDispatchInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")

    def test_safety_guards_and_progress(self):
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for key in ("dispatched", "merged", "published", "formallyIncluded", "signed", "upstreamSent", "billed"):
            self.assertFalse(guards[key], f"safetyGuards.{key} must be False")

        p = self.data["progress"]
        self.assertEqual(p["probeDispatchDirectInputBefore"], "0/2")
        self.assertEqual(p["probeDispatchDirectInputAfter"], "2/2")
        self.assertEqual(p["formalInclusionCountUnchanged"], 0)

        refs = self.data["sourceReferences"]
        self.assertEqual(refs["b3UnconfirmedPr"]["number"], 1861)
        self.assertEqual(refs["decisionTablePr"]["number"], 1866)
        self.assertEqual(refs["functionalGuaranteePr"]["number"], 1867)

    def test_two_parquet_targets(self):
        targets = self.data["targets"]
        ids = [t["id"] for t in targets]
        self.assertEqual(ids, EXPECTED_IDS)
        for ex in EXCLUDED_IDS:
            self.assertNotIn(ex, ids)

        for t in targets:
            self.assertTrue(t["officialUrl"].startswith("https://github.com/"))
            self.assertEqual(len(t["pinnedCommit"]), 40)
            self.assertFalse(t["workflowRegisteredOnMain"])
            self.assertEqual(t["firstPgMajor"], 17)
            self.assertEqual(t["followOnPgMajors"], [18, 16, 15, 19])
            self.assertGreaterEqual(len(t["passCriteria"]), 4)
            self.assertGreaterEqual(len(t["unconfirmedResolutionConditions"]), 2)
            self.assertIn(t["id"], self.md_text)

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
