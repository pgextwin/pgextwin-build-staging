import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pg-statsinfo-formal-inclusion-dispatch-input.json"
MD_PATH = BASE_DIR / "PG-STATSINFO-FORMAL-INCLUSION-DISPATCH-INPUT.md"

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
]


class TestPgStatsinfoFormalInclusionDispatchInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")

    def test_safety_guards_and_progress(self):
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for key in (
            "dispatched",
            "merged",
            "published",
            "formallyIncluded",
            "signed",
            "upstreamSent",
            "billed",
            "repoMutated",
        ):
            self.assertFalse(guards[key], f"safetyGuards.{key} must be False")

        progress = self.data["progress"]
        self.assertEqual(progress["directInputBefore"], "0/1")
        self.assertEqual(progress["directInputAfter"], "1/1")
        self.assertEqual(progress["formalPortUnchanged"], "0/1")
        self.assertEqual(progress["formalIncludedUnchanged"], "0/1")

        refs = self.data["nonDuplicationReferences"]
        self.assertEqual(refs["crossPgProbePr"]["number"], 1790)
        self.assertEqual(refs["releaseCopyPr"]["number"], 1832)
        self.assertEqual(refs["catalogCliInstallContractPr"]["number"], 1857)
        self.assertEqual(refs["centralBuildContractPr"]["number"], 1858)
        self.assertEqual(refs["summaryDispatchReadyPr"]["number"], 1879)

    def test_monitoring_components_and_unconfirmed_items(self):
        self.assertEqual(self.data["targetId"], "pg_statsinfo")
        self.assertEqual(self.data["officialUrl"], "https://github.com/ossc-db/pg_statsinfo")

        cs = self.data["catalogStatus"]
        self.assertFalse(cs["inRegistryCurrent"])
        self.assertTrue(cs["inNotIncludedMain"])
        self.assertTrue(cs["inNotIncludedPr33"])
        self.assertEqual(cs["notIncludedPr33Category"], "in-progress")
        self.assertEqual(cs["notIncludedActionOnInclusion"], "remove-entry-atomically")

        comps = self.data["components"]
        self.assertEqual(len(comps), 3)
        self.assertEqual(len(comps[0]["pinnedCommit"]), 40)
        self.assertIn(52392486265, comps[0]["verifiedSuccessRuns"])
        self.assertEqual(len(comps[0]["sourceHeadSha"]), 40)
        self.assertEqual(len(comps[2]["catalogBaseSha"]), 40)

        for key in ("notIncludedSyncEn", "notIncludedSyncJa", "handoffSummaryEn", "handoffSummaryJa"):
            self.assertTrue(self.data["applyReadyCopy"][key].strip())

        unconfirmed = self.data["unconfirmedItems"]
        self.assertEqual(len(unconfirmed), 6)
        for item in unconfirmed:
            self.assertTrue(item["item"].strip())
            self.assertTrue(item["resolutionCondition"].strip())
            self.assertTrue(item["verificationSource"].strip())
            self.assertIsInstance(item["ownerDecisionRequired"], bool)


    def test_dispatch_specs_and_polished_copy(self):
        specs = {s["trackId"]: s for s in self.data["dispatchSpecs"]}
        self.assertEqual(
            set(specs),
            {
                "pg18_central_build_probe_already_passed",
                "catalog_cli_windows_native_verification_pending",
            },
        )
        pg18 = specs["pg18_central_build_probe_already_passed"]
        self.assertFalse(pg18["dispatchNeededNow"])
        self.assertEqual(pg18["workflowPath"], ".github/workflows/statsinfo-win32-probe.yml")
        self.assertEqual(pg18["workflowId"], 471537055)
        self.assertEqual(pg18["requiredInputs"]["pg_major"], "18")
        self.assertEqual(len(pg18["requiredInputs"]["expected_commit"]), 40)
        self.assertFalse(pg18["failureLogAndRetryPolicy"]["rerunAllowed"])

        cli = specs["catalog_cli_windows_native_verification_pending"]
        self.assertTrue(cli["dispatchNeededNow"])
        self.assertEqual(cli["repository"], "pgextwin/catalog")
        self.assertEqual(cli["workflowPath"], ".github/workflows/cli-contract-fixtures.yml")
        self.assertIn("未確認", cli["ref"])
        self.assertIn("未確認", cli["requiredInputs"]["expected_commit"])
        self.assertFalse(cli["failureLogAndRetryPolicy"]["rerunAllowed"])
        self.assertGreaterEqual(len(cli["successCriteria"]), 3)

        cp = self.data["applyReadyCopy"]
        for k in ("catalogDescriptionJa", "catalogDescriptionEn", "releaseNoteJa", "releaseNoteEn"):
            self.assertTrue(cp[k].strip(), f"missing copy {k}")
            self.assertNotIn("PG19", cp[k], f"unconfirmed PG19 claim in {k}")

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
