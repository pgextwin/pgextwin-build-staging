"""Offline tests of the orchestration and fixed evidence joins."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
import g1_preapproval_offline_runner as r

class G1RunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Real fixed public source bytes, not self-created stand-in files.
        cls.bundle=Path(os.environ["PGEXTWIN_G1_OFFLINE_BUNDLE"])
        cls.manifest=r.load_manifest()
        cls.bound=json.loads((cls.bundle/r.PHASE_HEAD/r.JOIN_DIR/"g1-settings-action-input.json").read_bytes())
        cls.result=r.run(cls.bundle)

    def test_real_offline_integration_all_existing_fixtures_pass_once(self):
        x=self.result
        self.assertEqual((x["sourceGroupsMatched"],x["sourceFilesMatched"]),(6,44))
        self.assertEqual((x["phaseBFixtureActions"],x["phaseBMockFailureCases"],x["archivePushedAtMatched"]),(23,53,27))
        self.assertEqual({k:(v["tests"],v["passed"]) for k,v in x["localFixtureTestResults"].items()},
                         {"phaseBMock1638":(8,8),"archive1650":(10,10),"fullRoster1640":(6,6),"nativeBridge1644Additional":(1,1)})
        self.assertEqual((x["cli"]["finalPostimagesMatched"],x["cli"]["syntheticRosterSlots"],x["cli"]["syntheticBridgeRows"]),(8,296,6))

    def test_existing_partition_exact_no_new_preapproval_measurable_key(self):
        p=self.result["existingPlanner"]
        self.assertEqual(p["existingUnsuppliedKeys"],self.bound["existingPlannerUnsupplied"])
        self.assertEqual(len(p["existingUnsuppliedKeys"]),17)
        self.assertEqual(p["existingCategoryCounts"],{"owner_batch_approval":16,"pre_approval_measurable":0,"phase_b_execution_time_observed":1})
        self.assertEqual(p["existingPendingActionCount"],14)
        self.assertIsNone(p["actualC2StopObserved"])
        self.assertTrue(p["currentC2PagesEnabled"])
        self.assertEqual(p["preApprovalMeasurableAmongExistingInputs"],0)

    def test_false_resolution_or_extra_key_rejected(self):
        for change in ("extra","missing","resolved","runtime"):
            with self.subTest(change=change):
                x=copy.deepcopy(self.bound)
                if change=="extra":x["existingPlannerUnsupplied"].append("fake.new_key")
                elif change=="missing":x["existingPlannerTriageBinding"]["mappedRows"].pop()
                elif change=="resolved":x["ownerBatchDirectInput"]["ownerValueInputTemplate"]["clean_build.has_wiki"]={"supplied":True,"value":True}
                else:x["ownerBatchDirectInput"]["runtimeObservation"]["value"]=True
                with self.assertRaises(ValueError):r.verify_partition(x,self.manifest)

    def test_pending_actual_planner_action_not_promoted(self):
        x=copy.deepcopy(self.bound)
        action=next(a for l in x["lines"] for a in l["actionInputs"] if a["existingPlannerComparison"]=="pending")
        action["existingPlannerConditionalPayload"]={"test":"not_owner_approval"}
        action["existingPlannerActionReady"]=True
        with self.assertRaises(ValueError):r.verify_partition(x,self.manifest)

    def test_windows_receipt_is_not_native_rerun_or_production_approval(self):
        w=self.result["windows"]
        self.assertEqual(w["runMetadataMatches"],3)
        self.assertTrue(w["fixtureArtifactMetadataMatches"])
        self.assertFalse(w["artifactOriginalDownloadedByDot"])
        self.assertFalse(w["nativeWindowsReexecutedByRunner"])
        self.assertEqual(w["nativeFixtureModes"],[{"pgMajor":15,"checks":52,"status":"pass"},{"pgMajor":16,"checks":52,"status":"pass"}])
        self.assertFalse(any(w[k] for k in ("genuineRegistryCredited","genuineSignatureCredited","actualPgApplyCredited","formalReleaseCredited")))

    def test_windows_wrong_run_artifact_or_receipt_rejected(self):
        for key in ("head","run","artifact","native"):
            with self.subTest(key=key):
                m=copy.deepcopy(self.manifest);w=m["windowsEvidence"]
                if key=="head":w["head"]="a"*40
                elif key=="run":w["runs"][0]["conclusion"]="failure"
                elif key=="artifact":w["artifact"]["workflow_run"]["id"]=1
                else:w["nativeReceipt"]["pgModes"][0]["checks"]=51
                with self.assertRaises(ValueError):r.verify_windows(m)

    def test_bound_manifest_and_file_tampering_rejected(self):
        row=self.manifest["sources"][0]["files"][0]
        raw=(self.bundle/r.PHASE_HEAD/row["path"]).read_bytes()
        r.verify_bytes(raw,row)
        with self.assertRaises(ValueError):r.verify_bytes(raw+b"x",row)
        with tempfile.TemporaryDirectory() as tmp:
            bad=Path(tmp)/"fixed.json";bad.write_bytes(r.MANIFEST.read_bytes()+b"x")
            with self.assertRaises(ValueError):r.load_manifest(bad)

    def test_actual_execution_and_formal_counters_unchanged(self):
        x=self.result;p=x["existingPlanner"]
        self.assertEqual((p["G1Actual"],p["phaseBActual"],p["existingG1InputConvergence"]),("0/1","0/2","1/1"))
        self.assertEqual(p["ownerApprovedValues"],0)
        self.assertFalse(p["settingsReady"])
        self.assertFalse(p["historicalFreshnessReceipt"]["reexecutedByRunner"])
        self.assertFalse(x["actualExecutionAuthorized"])
        self.assertFalse(x["actualSettingsChanged"])
        self.assertFalse(x["actualPublication"])
        self.assertEqual(x["newFormalConditionsOrDenominatorsAdded"],0)

if __name__=="__main__":unittest.main()
