"""Actual offline rehearsal and all eight injected failure boundaries."""
import os
from pathlib import Path
import unittest
import approval_day_synthetic_e2e as d

class ApprovalDaySyntheticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cm=d.prepared(Path(os.environ["PGEXTWIN_APPROVAL_DAY_FIXTURE_BUNDLE"]))
        cls.src=cls.cm.__enter__()
        cls.addClassCleanup(cls.cm.__exit__,None,None,None)
        cls.result=d.run_sequence(cls.src)
        cls.by={r["stage"]:r["result"] for r in cls.result["stages"]}

    def test_all_existing_stages_in_order_and_every_output_input_link(self):
        x=self.result
        self.assertEqual(x["mode"],d.MARKER)
        self.assertEqual(x["status"],"all_synthetic_stages_passed")
        self.assertEqual([r["stage"] for r in x["stages"]],list(d.STAGES))
        self.assertEqual(len(x["stages"]),8)
        self.assertTrue(x["chainMatches"])
        for a,b in zip(x["stages"],x["stages"][1:]):
            self.assertEqual(a["outputTreeSha256"],b["inputTreeSha256"])
        self.assertEqual(x["sourceFilesMatched"],58)
        self.assertEqual(x["sourceGroupsMatched"],16)

    def test_registry_feed_and_native_bridge_same_fixture_bytes(self):
        self.assertEqual(self.by["phase_b"]["mockCompletedActions"],23)
        self.assertEqual(self.by["registry"]["slots"],296)
        self.assertEqual(self.by["signed_feed_assets"]["slotsVerified"],296)
        self.assertTrue(self.by["signed_feed_assets"]["ephemeralTestSignatureVerified"])
        self.assertEqual(self.by["cli_six_fixture"]["fixtureCliStages"],6)
        self.assertEqual(self.by["cli_six_fixture"]["downloadVerifiedSlots"],2)
        self.assertEqual(self.by["cli_six_fixture"]["fixtureInstallRollbackSlots"],2)
        self.assertFalse(self.by["cli_six_fixture"]["realCliApplyExecuted"])

    def test_docs_two_wave_fixture_render_and_clean_tree(self):
        self.assertEqual((self.by["docs_candidate"]["docs"],self.by["docs_candidate"]["placements"]),(68,84))
        self.assertEqual(self.by["docs_candidate"]["waveA"],(6,8))
        self.assertEqual(self.by["docs_candidate"]["waveB"],(2,2))
        self.assertFalse(self.by["docs_candidate"]["genuineValuesInjected"])
        self.assertTrue(all(x["value"] is None for x in self.src["spec"]["pendingTokens"].values()))
        self.assertEqual((self.by["clean_docs"]["docs"],self.by["clean_docs"]["placements"]),(68,84))

    def test_nonincluded_bilingual_tree_and_external_fixture_only(self):
        page=self.by["nonincluded_display"]
        self.assertEqual((page["fixtureDisplayed"],page["newFixtureDisplayed"],page["surfaceRows"],page["fiveFieldMatches"]),(29,21,116,580))
        ext=self.by["external_fixture"]
        self.assertEqual(ext["fixtureTrackChecks"],3)
        self.assertFalse(ext["actualExternalVerification"])
        self.assertFalse(ext["nativeWindowsReexecuted"])
        self.assertEqual(ext["priorWindowsRunMetadataMatches"],3)

    def test_after_every_stage_side_effect_restore_entire_initial_fixture_tree(self):
        for i,name in enumerate(d.STAGES,1):
            with self.subTest(stage=name):
                x=d.run_sequence(self.src,fail_after=name)
                self.assertEqual(x["status"],"fixture_failure_restored")
                self.assertEqual(x["failedStage"],name)
                self.assertEqual(x["attemptedStages"],list(d.STAGES[:i]))
                self.assertTrue(x["rollbackExact"])
                self.assertEqual(x["initialTreeSha256"],x["restoredTreeSha256"])
                self.assertEqual(x["actual"],d.ACTUAL)

    def test_actual_execution_counters_never_credited(self):
        self.assertEqual(self.result["actual"],d.ACTUAL)
        self.assertFalse(self.result["actualOperationsExecuted"])
        self.assertFalse(self.result["nativeWindowsReexecuted"])
        self.assertEqual(self.result["newFormalConditionsOrDenominatorsAdded"],0)
        self.assertEqual(d.ACTUAL,{"G1":"0/1","PhaseB":"0/2","genuineRegistry":"0/1","genuineSignedFeed":"0/1",
                "productionCli":"0/6","docsCandidate":"60/68","docsCandidatePlacements":"74/84","cleanDocs":"0/68",
                "nonincludedDisplay":"8/29","SEO":"0/6","upstreamApprovals":"0/79","upstreamSends":"0/79"})

if __name__=="__main__":unittest.main()
