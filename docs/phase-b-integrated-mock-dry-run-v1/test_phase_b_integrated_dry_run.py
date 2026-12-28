"""New integration cases only: complete fail-stop and rollback reference reachability."""
import copy
import unittest
from unittest.mock import patch
import phase_b_integrated_dry_run as d

class IntegratedDryRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle,cls.baseline,cls.api,cls.plan=d.synthetic_case()
        cls.start_state=d.state_snapshot(cls.api)
        cls.adapter=d.MemoryAdapter(cls.api)
        # Original #1595 test-only approval fixture; no live approval is accepted.
        approval,token=d.fixture.approved_fixture(cls.plan)
        with patch("urllib.request.OpenerDirector.open",side_effect=AssertionError("network prohibited in fixture")):
            cls.success=d.engine.run(cls.plan,cls.adapter,True,approval,token)
        cls.write_steps=list(cls.api.write_action_indices)
        cls.trace=cls.adapter.state_after_action

    def run_fault(self,write_fault=None,read_fault=None):
        bundle,baseline,api,plan=d.synthetic_case(write_fault=write_fault,read_fault=read_fault)
        self.assertEqual(plan,self.plan)
        a=d.MemoryAdapter(api);approval,token=d.fixture.approved_fixture(plan)
        with patch("urllib.request.OpenerDirector.open",side_effect=AssertionError("network prohibited in fixture")):
            result=d.engine.run(plan,a,True,approval,token)
        idx=self.write_steps[write_fault[0]-1] if write_fault else read_fault
        expected=plan["steps"][idx-1]
        self.assertEqual((result["stopped_at"],result["failed_kind"]),(expected["step"],expected["kind"]))
        self.assertEqual(result["completed"],
            [{k:step[k] for k in ("step","kind","repository_id")} for step in plan["steps"][:idx-1]])
        self.assertTrue(result["requires_existing_rollback_review"])
        self.assertTrue(result["failedOperationMayHaveChangedState"])
        self.assertFalse(result["automaticRollbackExecuted"])
        self.assertFalse(result["public_completion_claim"])
        self.assertEqual(max(api.request_action_indices),idx)
        self.assertFalse(a._authorized)
        with self.assertRaises(PermissionError):a.perform(expected)
        # The partial state is exactly the successful-prefix state. Lost API
        # responses are checked as potentially committed, never assumed undone.
        expected_state=(self.start_state if idx==1 else self.trace[idx-2]) if write_fault and write_fault[1]=="before" else self.trace[idx-1]
        self.assertEqual(d.state_snapshot(api),expected_state)
        self.assertEqual(len(api.write_action_indices),write_fault[0] if write_fault else sum(i<=idx for i in self.write_steps))
        review=d.rollback_review(bundle,baseline,api)
        self.assertFalse(review["automaticRollbackExecuted"])
        self.assertFalse(review["actualRollbackPerformed"])
        self.assertIsNone(review["physicalRollbackVerdict"])
        for line in review["lines"].values():
            self.assertTrue(line["identityRestoreNameOrderReachableInFixture"])
            self.assertEqual(line["unmappedDifferenceReferences"],[])
            self.assertIsNone(line["ownerRestorationDecision"])
        for rid in plan["archive_ids"]:
            self.assertEqual(api.repos[rid],self.start_state[0][rid])
        for rid in d.engine.IDS:
            self.assertEqual(api.repos[rid]["default_branch_head"],self.start_state[0][rid]["default_branch_head"])
        return review

    def test_actual_owner_input_and_runtime_observation_not_synthetic_approval(self):
        b,_=d.exact_inputs()
        self.assertEqual(b["ownerValuesDecided"],0)
        self.assertEqual(b["ownerValueSlotCount"],16)
        self.assertEqual(b["existingMissingItems"],17)
        self.assertEqual(b["runtimeObservation"]["key"],"legacy_catalog.existing_pages_stop_observed")
        self.assertTrue(b["runtimeObservation"]["currentPagesEnabled"])
        self.assertIsNone(b["runtimeObservation"]["value"])
        self.assertFalse(b["runtimeObservation"]["executed"])
        self.assertIsNone(b["actualApproval"])
        self.assertFalse(b["settingsReady"])

    def test_current_c2_active_blocks_even_synthetic_approval_without_changes(self):
        _,_,api,plan=d.synthetic_case(pages_stopped=False)
        self.assertTrue(api.repos[d.LEGACY_CATALOG]["has_pages"])
        state=d.state_snapshot(api)
        approval,token=d.fixture.approved_fixture(plan)
        with patch("urllib.request.OpenerDirector.open",side_effect=AssertionError("network prohibited in fixture")):
            with self.assertRaisesRegex(RuntimeError,"existing legacy Pages stop not observed"):
                d.engine.run(plan,d.MemoryAdapter(api),True,approval,token)
        self.assertEqual(api.mutations,[])
        self.assertEqual(d.state_snapshot(api),state)

    def test_all_action_order_and_line_identity_scope(self):
        self.assertEqual(len(self.plan["steps"]),23)
        self.assertEqual(len(self.success["completed"]),23)
        self.assertEqual(len(self.trace),23)
        self.assertNotIn("stopped_at",self.success)
        self.assertFalse(self.success["public_completion_claim"])
        self.assertEqual(self.plan["archive_ids"],[r["id"] for r in self.plan["archive_expectations"]])
        steps=[s["step"] for s in self.plan["steps"]]
        ordered=[s["step"] for line in self.bundle["existingOrderedCutoverAndRollbackSteps"] for s in line["cutoverSteps"]]
        self.assertEqual(steps,sorted(steps,key=ordered.index))
        self.assertEqual(set(ordered)-set(steps),{"B-1","B-6","C-1","C-7"})
        # The four manual/external runbook steps are not new automation work
        # and are not counted as mock-executed. Each identity is renamed once.
        identities=[(s["step"],s["repository_id"]) for s in self.plan["steps"] if s["kind"]=="rename_visibility"]
        self.assertEqual(identities,[("B-2",1405931353),("B-3",1512723678),("C-2",1405939279),("C-3",1512723737)])
        for state in self.trace:
            repos=state[0];names=[repos[r]["full_name"] for r in d.engine.IDS]
            self.assertEqual(len(set(names)),4)
            for r in self.plan["archive_ids"]:self.assertEqual(repos[r],self.start_state[0][r])

    def test_every_mock_api_mutation_failure_before_effect(self):
        self.assertGreater(len(self.write_steps),0)
        for ordinal,idx in enumerate(self.write_steps,1):
            with self.subTest(write=ordinal,action=idx):
                self.run_fault(write_fault=(ordinal,"before"))

    def test_every_mock_api_mutation_failure_lost_response_after_effect(self):
        for ordinal,idx in enumerate(self.write_steps,1):
            with self.subTest(write=ordinal,action=idx):
                self.run_fault(write_fault=(ordinal,"after"))

    def test_every_mock_action_readback_failure(self):
        for idx in range(1,len(self.plan["steps"])+1):
            with self.subTest(action=idx):
                self.run_fault(read_fault=idx)

    def test_identity_release_required_after_new_name_claimed_in_mock(self):
        for family,repo,expected in (("BUILD_LINE",1512723678,("BR-2","BR-3")),
                                      ("CATALOG_LINE",1512723737,("CR-2","CR-3"))):
            idx=next(i for i,s in enumerate(self.plan["steps"],1) if s["kind"]=="rename_visibility" and s["repository_id"]==repo)
            review=self.run_fault(write_fault=(self.write_steps.index(idx)+1,"after"))
            line=review["lines"][family]
            self.assertTrue(line["canonicalNameReleaseNeededInFixture"])
            self.assertTrue(line["identityRestoreNameOrderReachableInFixture"])
            self.assertTrue(all(s in line["differenceStepReferences"] for s in expected))

    def test_baseline_and_missing_projection_not_promoted_to_full_rollback_verdict(self):
        review=d.rollback_review(self.bundle,self.baseline,self.api)
        report=review["comparison"]
        self.assertGreater(report["counts"]["different"],0)
        self.assertGreater(report["counts"]["unknown_baseline"],0)
        self.assertTrue(report["unknownsAreNotMatches"])
        self.assertIsNone(report["actualFinalRollbackVerdict"])
        self.assertIsNone(review["physicalRollbackVerdict"])
        for line in review["lines"].values():self.assertEqual(line["unmappedDifferenceReferences"],[])
        self.assertEqual(self.baseline,d.synthetic_case()[1])

if __name__=="__main__":unittest.main()
