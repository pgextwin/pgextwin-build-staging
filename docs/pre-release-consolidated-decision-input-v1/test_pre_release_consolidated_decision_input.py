import json
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "docs" / "pre-release-consolidated-decision-input-v1"
MD_PATH = DOC_DIR / "PRE-RELEASE-CONSOLIDATED-DECISION-INPUT.md"
JSON_PATH = DOC_DIR / "pre-release-consolidated-decision-input.json"

FORBIDDEN_TOKENS = [
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working" + "_dir/",
    "T" + "BD",
    "[In" + "sert",
    "\ufffd",
]


class TestPreReleaseConsolidatedDecisionInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_b4_and_b3_central_ready_and_safety_guards(self):
        b4 = self.data["b4CentralReadyConfirmed"]
        self.assertEqual(b4["status"], "4/4")
        self.assertEqual(
            set(b4["items"].keys()),
            {"wrappers", "pg_jsonschema", "vectorscale", "pg_graphql"},
        )
        self.assertTrue(b4["items"]["pg_graphql"]["duplicatePrAvoided"])
        self.assertTrue(b4["items"]["pg_graphql"]["testContractSchemaValidated"])
        self.assertEqual(b4["items"]["pg_graphql"]["centralPr"], 1872)
        self.assertEqual(b4["items"]["pg_graphql"]["staticLicensePr"], 1888)

        b3 = self.data["b3CentralReadyConfirmed"]
        self.assertEqual(b3["status"], "1/3")
        pg_parquet = b3["items"]["pg_parquet"]
        self.assertEqual(pg_parquet["centralPr"], 1886)
        self.assertEqual(pg_parquet["centralHead"], "a4f3872f4d6723936f8a16aadb85acd92b4b93f9")
        self.assertTrue(pg_parquet["testContractSchemaValidated"])
        self.assertEqual(pg_parquet["testContractScenarios"], 10)
        self.assertEqual(pg_parquet["httpFixtureUnitTestsPassed"], "4/4")
        self.assertTrue(pg_parquet["duplicatePrAvoided"])

        policy = b3["parquetDecoupledDeferralPolicy"]
        self.assertEqual(policy["adoptedAtJst"], "2026-12-29 09:23 JST")
        self.assertFalse(policy["newDenominatorOrGateAdded"])
        deferred_parquet = {d["id"]: d["failedRunId"] for d in policy["deferredWithinDecisionInput"]}
        self.assertEqual(
            deferred_parquet,
            {"parquet_fdw": 52408785312, "parquet_s3_fdw": 52412060440},
        )

        nums = self.data["formalNumeratorsUnchanged"]
        self.assertEqual(nums["groupBCandidates"], "14/26")
        self.assertEqual(nums["groupB4"], "0/5")
        self.assertEqual(nums["groupC1"], "0/3")
        self.assertEqual(nums["pgStatsinfo"], "0/1")
        self.assertEqual(nums["upstreamApproved"], "24/79")
        self.assertEqual(nums["upstreamSent"], "24/79")
        self.assertFalse(nums["newDenominatorsOrGatesAdded"])

        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for false_key in (
            "dispatched",
            "merged",
            "published",
            "formallyIncluded",
            "signed",
            "upstreamSent",
            "sharedScriptsModified",
            "formalExtensionsDirModified",
        ):
            self.assertFalse(guards[false_key], f"safetyGuards.{false_key} must be False")

    def test_all_step5_tracks_and_deferred_five_present(self):
        step5 = self.data["step5DecisionInputs"]
        tracks = {item["track"] for item in step5}
        self.assertEqual(
            tracks,
            {
                "step5-1-pg_statsinfo",
                "step5-2-group-c1",
                "step5-3-group-b",
                "step5-4-group-a",
                "step5-5-odbc_fdw",
            },
        )
        ids = {item["id"] for item in step5}
        for required_id in (
            "pg_statsinfo",
            "pg_jieba",
            "pg_tokenizer",
            "zhparser",
            "group_b_completed_14",
            "pg_graphql",
            "pg_jsonschema",
            "vectorscale",
            "wrappers",
            "pg_parquet",
            "parquet_fdw",
            "parquet_s3_fdw",
            "pg_stat_kcache",
            "pg_uuidv7",
            "pg_similarity",
            "odbc_fdw",
        ):
            self.assertIn(required_id, ids, f"Missing Step 5 decision input: {required_id}")

        for item in step5:
            self.assertTrue(item["evidencePrs"], f"Missing evidencePrs for {item['id']}")
            self.assertTrue(item["functionalGuaranteeMeasured"])
            self.assertTrue(item["unconfirmedItems"])
            self.assertTrue(item["recommendation"])

        deferred = self.data["deferredFive"]
        self.assertEqual(
            {item["id"] for item in deferred},
            {"zombodb", "pg_mooncake", "citus", "documentdb", "pg_net"},
        )

    def test_public_safety_and_no_mojibake(self):
        for path in (MD_PATH, JSON_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {path}")


if __name__ == "__main__":
    unittest.main()
