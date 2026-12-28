"""Tests of the new exact owner-input -> runtime-observation -> mock bridge."""
import copy
import subprocess
import sys
import unittest
import phase_b_owner_fixture_e2e as d

class OwnerFixtureE2eTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=d.actual_input()
        cls.evidence=d.rehearse(d.FIXTURE)

    def test_prior_source_plan_and_pending_keys_are_exact(self):
        bound,partition,owner,*_=self.inputs
        e=self.evidence
        self.assertEqual(e["actualSourcePlanSha256"],bound["existingPlanSha256"])
        self.assertEqual(e["actualExistingUnsuppliedKeys"],partition["existingUnsuppliedKeys"])
        self.assertEqual(len(e["actualExistingUnsuppliedKeys"]),17)
        self.assertEqual(e["actualExistingCategoryCounts"],{"owner_batch_approval":16,"pre_approval_measurable":0,"phase_b_execution_time_observed":1})
        self.assertEqual(e["actualOwnerValuesDecided"],0)
        self.assertTrue(all(v=={"supplied":False,"value":None} for v in owner["ownerValueInputTemplate"].values()))

    def test_same_sixteen_fixture_values_resolve_only_corresponding_actions(self):
        e=self.evidence;stage=e["fixtureAfterOwner"]
        self.assertEqual(e["mode"],d.FIXTURE)
        self.assertEqual(set(e["fixtureOwnerValues"]),set(e["actualExistingUnsuppliedKeys"])-{d.C2})
        self.assertEqual(e["fixtureOwnerValueCount"],16)
        self.assertTrue(all(x["supplied"] for x in e["fixtureOwnerValues"].values()))
        self.assertEqual(stage["unsupplied"],[d.C2])
        self.assertEqual(stage["resolvedOriginalPendingActions"],13)
        self.assertEqual(len(stage["pendingActionTransitions"]),14)
        self.assertEqual([x["kind"] for x in stage["pendingActionTransitions"] if not x["fixtureActionReady"]],["require_pages_stopped"])
        self.assertTrue(all(x["actualPayloadWasNull"] for x in stage["pendingActionTransitions"]))
        self.assertFalse(stage["settingsReady"])
        self.assertEqual(stage["transportRequests"],0)

    def test_only_synthetic_runtime_observation_resolves_last_action(self):
        e=self.evidence
        runtime=e["fixtureRuntimeObservation"]
        self.assertEqual(runtime["marker"],d.FIXTURE)
        self.assertEqual(runtime["key"],d.C2)
        self.assertTrue(runtime["fixtureObservedStopped"])
        self.assertIsNone(runtime["actualObservedStopped"])
        self.assertFalse(runtime["actualOperation"])
        self.assertIsNone(e["actualRuntimeObservation"]["value"])
        self.assertTrue(e["actualRuntimeObservation"]["currentPagesEnabled"])
        self.assertFalse(e["actualRuntimeObservation"]["executed"])
        self.assertEqual(e["fixtureAfterRuntime"]["unsupplied"],[])
        self.assertEqual(e["fixtureAfterRuntime"]["resolvedOriginalPendingActions"],14)
        self.assertTrue(e["fixtureAfterRuntime"]["settingsReadyInFixtureOnly"])
        self.assertTrue(all(x["fixtureActionReady"] and x["fixturePayloadPresent"] for x in e["fixtureAfterRuntime"]["pendingActionTransitions"]))

    def test_owner_stage_cannot_pass_existing_apply_guard_even_in_mock(self):
        _,_,_,expected,*_=self.inputs
        _,settings,owner_plan,_=d.owner_stage(self.inputs,d.FIXTURE)
        mock=d.dryrun.MemoryAPI(settings,expected);adapter=d.dryrun.MemoryAdapter(mock)
        approval,token=d.dryrun.fixture.approved_fixture(owner_plan)
        with self.assertRaises(PermissionError):
            d.engine.run(owner_plan,adapter,True,approval,token)
        self.assertEqual(mock.requests,[])
        self.assertEqual(mock.mutations,[])

    def test_same_resolved_plan_reaches_ordered_build_catalog_mock_readbacks(self):
        e=self.evidence;trace=e["mockCompletedTrace"]
        self.assertEqual(e["mockCompletedActions"],23)
        self.assertEqual(len(trace),23)
        self.assertEqual([x["step"] for x in trace if x["kind"]=="verify_line_identity"],["B-7","C-8"])
        self.assertEqual([x["step"] for x in trace if x["kind"]=="rename_visibility"],["B-2","B-3","C-2","C-3"])
        self.assertEqual(e["manualRunbookStepsNotExecuted"],["B-1","B-6","C-1","C-7"])
        self.assertEqual({x["repositoryId"]:(x["fullName"],x["visibility"]) for x in e["mockFinalIdentityReadbacks"]},
            {1405931353:("pgextwin/build-dev","private"),1512723678:("pgextwin/build","public"),
             1405939279:("pgextwin/catalog-dev","private"),1512723737:("pgextwin/catalog","public")})
        self.assertTrue(all(x["fixtureOnly"] for x in e["mockFinalIdentityReadbacks"]))
        self.assertEqual(e["archiveIdsExcluded"],27)

    def test_fixture_marker_required_no_real_apply_cli_path(self):
        with self.assertRaises(ValueError):d.rehearse("real-approval")
        for argv in ([],["--apply"],["--fixture-only","--apply"]):
            p=subprocess.run([sys.executable,"-B",str(d.HERE/"phase_b_owner_fixture_e2e.py"),*argv],capture_output=True,text=True)
            self.assertEqual(p.returncode,2)
            self.assertEqual(p.stdout,"")

    def test_actual_states_preserved_after_mock_success(self):
        e=self.evidence
        self.assertEqual((e["actualG1"],e["actualPhaseB"]),("0/1","0/2"))
        self.assertFalse(e["actualSettingsReady"])
        self.assertFalse(e["actualExecutionAuthorized"])
        self.assertFalse(e["actualOperationsExecuted"])
        self.assertFalse(e["nativeOrRealOperationsClaimed"])
        self.assertEqual(e["newFormalConditionsOrDenominatorsAdded"],0)

    def test_fixture_values_are_generated_without_mutating_owner_template(self):
        owner=self.inputs[2]
        before=copy.deepcopy(owner)
        values=d.fixture_owner_values(owner["ownerValueInputTemplate"])
        self.assertEqual(values,self.evidence["fixtureOwnerValues"])
        self.assertEqual(owner,before)
        self.assertEqual(values["clean_build.homepage"]["value"],"https://fixture.invalid/g1-rehearsal/clean_build")
        self.assertEqual(values["clean_catalog.topics"]["value"],["fixture-only-g1-rehearsal"])

if __name__=="__main__":unittest.main()
