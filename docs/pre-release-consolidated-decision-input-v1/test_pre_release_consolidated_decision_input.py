import json
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "docs" / "pre-release-consolidated-decision-input-v1"
MD_PATH = DOC_DIR / "PRE-RELEASE-CONSOLIDATED-DECISION-INPUT.md"
JSON_PATH = DOC_DIR / "pre-release-consolidated-decision-input.json"
OWNER_SUMMARY_PATH = DOC_DIR / "OWNER-DECISION-SUMMARY.md"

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
        cls.owner_summary_text = OWNER_SUMMARY_PATH.read_text(encoding="utf-8")

    def test_final_completeness_audit_all_seven_categories(self):
        audit = self.data["finalCompletenessAudit"]
        self.assertEqual(audit["status"], "complete-no-gaps")
        self.assertFalse(audit["newDenominatorsOrGatesAdded"])
        self.assertTrue(audit["pgParquetReceiptAccepted"])
        cats = audit["categories"]
        self.assertEqual(len(cats), 7)
        self.assertEqual(
            {c["category"] for c in cats},
            {
                "pg_statsinfo",
                "group_c1_3",
                "group_b4_target_4",
                "group_b3_pg_parquet",
                "deferred_five",
                "group_a_3",
                "odbc_fdw_1",
            },
        )
        for c in cats:
            self.assertTrue(c["present"], f"Category missing: {c['category']}")
        self.assertIn("全7区分漏れなし", self.md_text)
        self.assertIn("#1857", self.md_text)

    def test_decision_timing_and_zero_remaining_technical_incomplete(self):
        self.assertEqual(self.data["refreshStatus"], "1/1")
        dt = self.data["decisionTimingPolicy"]
        self.assertEqual(dt["formalInclusionDecisionMode"], "pre-release-consolidated-single-decision")
        self.assertIn("公開直前一括", dt["summary"])
        self.assertEqual(dt["remainingTechnicalIncomplete"], [])
        self.assertIn("正式収録判断は公開直前一括", self.md_text)
        self.assertIn("18104311785", self.md_text)

        bd = dt["remainingTechnicalIncompleteBreakdown"]
        self.assertEqual(bd["inFlightOrPendingReceiptRuns"], [])
        self.assertFalse(bd["isDeferralDecisionOnly"])
        self.assertFalse(bd["newDenominatorsOrGatesAdded"])
        self.assertEqual(
            {item["id"] for item in bd["deferralDecisionOnlyItems"]["b3ParquetDeferred"]},
            {"parquet_fdw", "parquet_s3_fdw"},
        )
        self.assertEqual(
            set(bd["deferralDecisionOnlyItems"]["deferredFive"]),
            {"zombodb", "pg_mooncake", "citus", "documentdb", "pg_net"},
        )
        cond = {item["id"]: item for item in bd["conditionalPreDecisionTechnicalItems"]}
        self.assertEqual(set(cond.keys()), {"pg_statsinfo", "wrappers"})
        self.assertEqual(cond["pg_statsinfo"]["pr"], 1879)
        self.assertEqual(cond["pg_statsinfo"]["runsFound"], 0)
        self.assertEqual(cond["wrappers"]["pr"], 1876)
        self.assertEqual(cond["wrappers"]["runId"], 52418443528)
        self.assertIn("据え置き判断のみではない", self.md_text)
        self.assertIn("7d592bdbb0c44a96b8d8c19f7fc7add241ae567c", self.md_text)

    def test_functional_receipt_acceptance_c1_3of3_b4_4of4_b3_2of3(self):
        acc = self.data["functionalReceiptAcceptance"]
        self.assertEqual(acc["c1FunctionalGuarantee"], "3/3")
        self.assertEqual(acc["b4Target4FunctionalGuarantee"], "4/4")
        self.assertEqual(acc["b3FunctionalGuarantee"], "2/3")
        self.assertEqual(acc["b3FunctionalGuaranteeDelta"], "1/3->2/3")
        self.assertEqual(acc["excludedSeparateLanes"], [])

        accepted = acc["acceptedReceipts"]
        self.assertEqual(len(accepted), 8)
        expected_runs = {
            "pg_jieba": (52416175467, "caf8c4fd74eab55f657698fd409f054481f4509e", 18099364830),
            "pg_tokenizer": (52416187266, "6ddcbc8da13beda8de0b9125cd1762f547f58a81", 18100058862),
            "zhparser": (52420854177, "8c8cbc2a0dc98a5d8ca6d02bbdf7b6ad2de9aed0", 18103420013),
            "pg_jsonschema": (52409062714, "0f08fe2d0eb53c721ebd6886013c759e4732708f", 18098257124),
            "vectorscale": (52412324972, "61434d066acbeab7c199f752b81fe90bb6925040", 18100405552),
            "pg_graphql": (52412980044, "00b6c5d257740bdcedadae74474edb1315127cbe", 18100068492),
            "wrappers": (52418443528, "8c9463fdeb5c6f165be70eb6365743c5d099ffe8", 18101929663),
            "pg_parquet": (52419530924, "a4f3872f4d6723936f8a16aadb85acd92b4b93f9", 18104311785),
        }
        for row in accepted:
            self.assertIn(row["id"], expected_runs)
            run_id, head, art_id = expected_runs[row["id"]]
            self.assertEqual(row["runId"], run_id)
            self.assertEqual(row["head"], head)
            self.assertEqual(row["artifactId"], art_id)
            self.assertTrue(row["headMatchedPr"])
            self.assertFalse(row["binaryUploaded"])
            self.assertTrue(row["candidateOnly"])
            self.assertTrue(row["accepted"])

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
        self.assertEqual(b3["status"], "2/3")
        self.assertEqual(b3["statusDelta"], "1/3->2/3")
        pg_parquet = b3["items"]["pg_parquet"]
        self.assertEqual(pg_parquet["centralPr"], 1886)
        self.assertEqual(pg_parquet["centralHead"], "a4f3872f4d6723936f8a16aadb85acd92b4b93f9")
        self.assertEqual(pg_parquet["centralRunAccepted"], 52419530924)
        self.assertEqual(pg_parquet["centralReceiptArtifactId"], 18104311785)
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

    def test_owner_decision_summary_ready_and_consistent(self):
        summary_meta = self.data["ownerDecisionSummary"]
        self.assertEqual(summary_meta["status"], "1/1")
        self.assertEqual(summary_meta["statusDelta"], "0/1->1/1")
        self.assertEqual(summary_meta["file"], "OWNER-DECISION-SUMMARY.md")
        self.assertEqual(summary_meta["decisionIds"], ["D1", "D2", "D3", "D4", "D5", "D6", "D7"])
        self.assertFalse(summary_meta["newDenominatorsOrGatesAdded"])

        text = self.owner_summary_text
        for did in ("## D1.", "## D2.", "## D3.", "## D4.", "## D5.", "## D6.", "## D7."):
            self.assertIn(did, text)

        # Each of the 7 sections must explicitly cover all 5 required elements
        for label in (
            "**何を決めるのか**",
            "**選択肢**",
            "**根拠となる実測・証跡**",
            "**推奨とその理由**",
            "**判断を保留した場合の影響**",
        ):
            self.assertEqual(text.count(label), 7, f"Expected 7 occurrences of {label}")

        # Cross-consistency with integrated delta reconciliation and key measured evidence
        for required_token in (
            "据え置き判断のみではない",
            "#1879",
            "db353003fd45e8a15b736cf6a04c9e7aa1cc768a",
            "52392486265",
            "52352963762",
            "dot 実測待ち",
            "52429655004",
            "52429660963",
            "52429666400",
            "#1876",
            "52418443528",
            "formalFeatureScopeSelected: false",
            "52419530924",
            "18104311785",
            "parquet_fdw",
            "parquet_s3_fdw",
            "zombodb",
            "pg_mooncake",
            "citus",
            "documentdb",
            "pg_net",
            "pg_stat_kcache",
            "pg_uuidv7",
            "pg_similarity",
            "odbc_fdw",
            "52308418807",
        ):
            self.assertIn(required_token, text, f"Missing token in OWNER-DECISION-SUMMARY.md: {required_token}")

    def test_public_safety_and_no_mojibake(self):
        for path in (MD_PATH, JSON_PATH, OWNER_SUMMARY_PATH):
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {path}")


if __name__ == "__main__":
    unittest.main()
