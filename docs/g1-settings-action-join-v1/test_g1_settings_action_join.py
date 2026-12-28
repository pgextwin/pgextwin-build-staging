"""Actual pinned-source execution tests for the offline G1 settings join."""
import copy
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
import g1_settings_action_join as j
import archive27_presentation as ar
import g1_triage_binding as tr
import g1_owner_batch_input as batch

HERE=Path(__file__).resolve().parent
BASE=Path(os.environ["PGEXTWIN_1608_INPUT_DIR"])
MEASUREMENT=Path(os.environ["PGEXTWIN_1594_MEASUREMENT"])
TRIAGE=Path(os.environ["PGEXTWIN_1623_TRIAGE"])
TRIAGE_BASELINE=Path(os.environ["PGEXTWIN_1622_TRIAGE_BASELINE"])
RUNBOOK=Path(os.environ["PGEXTWIN_1499_RUNBOOK"])

class ConvergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=j.compose(BASE,MEASUREMENT,triage_path=TRIAGE,triage_baseline_path=TRIAGE_BASELINE,rollback_runbook_path=RUNBOOK)
        cls.targets={r["repositoryId"]:r for l in cls.result["lines"] for r in l["targets"]}
        cls.actions=[a for l in cls.result["lines"] for a in l["actionInputs"]]
        cls.readiness=json.loads((BASE/"phase-b-cutover-readiness.json").read_text(encoding="utf-8"))
        engine=j.existing("engine");cls.engine=engine;build=j.existing("build");cls.exact_targets,snapshot=engine.load_inputs();cls.snapshot=snapshot
        _,current=j.admin.load();_,current=j.admin.merge_additional(current);_,current=j.admin.merge_protection(current)
        _,current,availability=j.admin.merge_namespace(current)
        cls.settings=build.load(build.SETTINGS)
        cls.actual_plan,cls.input_delta=j.admin.target_inputs(cls.settings,current,availability,engine,cls.exact_targets,snapshot)
    def test_existing_scope_and_order(self):
        self.assertEqual([x["line"] for x in self.result["lines"]],["BUILD_LINE","CATALOG_LINE"])
        self.assertEqual(set(self.targets),{1405931353,1512723678,1405939279,1512723737})
        self.assertEqual(len(self.actions),23)
        self.assertEqual(len({(a["step"],a["kind"],a["repositoryId"]) for a in self.actions}),23)
        self.assertFalse(any(a["executed"] for a in self.actions))
    def test_archive_unchanged_and_excluded(self):
        archive=self.result["archive27"]
        self.assertEqual(archive["count"],27)
        self.assertEqual(len({r["repositoryId"] for r in archive["rows"]}),27)
        self.assertFalse({r["repositoryId"] for r in archive["rows"]}&{a["repositoryId"] for a in self.actions})
        self.assertTrue(all(r["visibility"]=="public" and r["archived"] and not r["actualOperation"] for r in archive["rows"]))
        self.assertIsNone(archive["laterDecision"])
    def test_archive_current_readback_and_existing_immutable_ids(self):
        a=self.result["archive27"];obs=a["ownerReadback"]
        self.assertEqual(obs["observedAtJst"],"2026-12-28T09:26+09:00")
        self.assertEqual((obs["observedNameStateMatches"],obs["boundExistingRepositoryIds"]),(27,27))
        self.assertFalse(obs["independentlyRetrieved"]);self.assertFalse(obs["repositoryIdsRemeasuredAt0926"])
        self.assertEqual(obs["repositoryIdSourcePR"],1587)
        by={r["fullName"]:r["repositoryId"] for r in a["rows"]}
        self.assertEqual(by["pgextwin/pg_bigm"],1405047175)
        self.assertEqual(by["pgextwin/odbc_fdw"],1463729372)
        self.assertEqual(set(by),{r["currentName"] for r in self.exact_targets["archiveProtection"]["rows"]})
        self.assertEqual(self.result["existingPlanSha256"],"d59ce63ded78fc271ae56348a3d82f2a59f742fc3ad3753c83c8164fe2b7af67")
        self.assertEqual(len(self.result["existingPlannerUnsupplied"]),17)
    def test_archive_policy_is_separate_conditional_not_approval(self):
        a=self.result["archive27"];p=a["conditionalLaterArchiveHandling"]
        self.assertTrue(p["phaseBMutationScopeExcluded"])
        self.assertEqual(p["conditionalSequence"],["separate_owner_authorized_private_stage","verify_after_private","separate_owner_deletion_decision"])
        self.assertIsNone(p["actualPrivateAuthorization"]);self.assertIsNone(p["separateDeletionDecision"])
        self.assertIsNone(p["verificationResult"]);self.assertFalse(p["actualPrivateExecuted"]);self.assertFalse(p["actualDeletionExecuted"])
        for r in a["rows"]:
            self.assertEqual(r["visibility"],"public")
            self.assertEqual(r["conditionalLaterPrivateVisibility"],"private")
            self.assertIsNone(r["laterPrivateAuthorized"]);self.assertIsNone(r["laterDeletionDecision"])
            self.assertFalse(r["laterPrivateExecuted"]);self.assertFalse(r["laterDeletionExecuted"])
    def test_existing_g1_options_are_source_scoped_and_unselected(self):
        p=self.result["archive27"]["g1Presentation"]
        self.assertEqual(p["choiceSourcePR"],1608);self.assertEqual(p["existingRecommendedOption"],1)
        self.assertEqual([(o["number"],o["sourceLabel"]) for o in p["choices"]],
                        [(o["number"],o["label"]) for o in self.readiness["ownerDecision"]["options"]])
        self.assertIsNone(p["currentOwnerSelection"])
        self.assertTrue(all(o["archivePrivateAuthorization"] is None and o["archiveDeletionAuthorization"] is None for o in p["choices"]))
        self.assertFalse(p["phaseBActualMutationAuthorized"])
    def test_mismatched_current_archive_readback_and_overlap_rejected(self):
        for edit in (lambda x:x["rows"].pop(),lambda x:x["rows"].append(copy.deepcopy(x["rows"][0])),
                     lambda x:x["rows"][0].update(visibility="private"),
                     lambda x:x["rows"][0].update(fullName="pgextwin/build"),
                     lambda x:x["archiveHandlingPolicy"].update(actualPrivateAuthorization=True)):
            bad=ar.load();edit(bad)
            with self.assertRaises(ValueError):ar.join_archive(bad,self.readiness,self.exact_targets,self.actual_plan)
        bad_plan=copy.deepcopy(self.actual_plan)
        bad_plan["steps"][0]["repository_id"]=self.actual_plan["archive_ids"][0]
        with self.assertRaises(ValueError):ar.join_archive(ar.load(),self.readiness,self.exact_targets,bad_plan)
    def test_actual_planner_to_triage_join_without_approval(self):
        b=self.result["existingPlannerTriageBinding"]
        self.assertEqual((b["existingUnsuppliedBefore"],b["existingUnsuppliedAfter"]),(17,17))
        self.assertEqual(b["existingCategoryCounts"],{"owner_batch_approval":16,"pre_approval_measurable":0,"phase_b_execution_time_observed":1})
        self.assertEqual({x["key"] for x in b["mappedRows"]},set(self.actual_plan["unsupplied"]))
        self.assertEqual(b["actualKeyMatches"],17)
        self.assertEqual(b["ownerApprovedTargetCount"],0)
        self.assertEqual(b["newlySuppliedKeys"],[])
        for row in b["mappedRows"]:
            self.assertTrue(row["currentObservationAvailable"])
            self.assertFalse(row["targetPayloadSupplied"])
            self.assertFalse(row["canResolveFromPreApprovalMeasurement"])
            self.assertIsNone(row["ownerApprovedValue"])
        runtime=next(x for x in b["mappedRows"] if x["category"]=="phase_b_execution_time_observed")
        self.assertEqual(runtime["key"],"legacy_catalog.existing_pages_stop_observed")
        self.assertEqual(runtime["existingPlannerStep"],"C-2")
        self.assertEqual(runtime["basis"],"existing_C2_Pages_currently_enabled_stop_not_observed")
        self.assertTrue(all(b["g1ExactTargetPresentationMaterials"].values()))
        self.assertEqual(b["existingG1InputConvergence"],"1/1")
        self.assertFalse(b["existingPlannerSettingsReady"])
        self.assertIsNone(b["ownerSelection"]);self.assertIsNone(b["phaseBExecutionApproval"])
        self.assertTrue(b["notAuthorizationOrFinalPrerequisiteClosure"])
    def test_triage_binding_rejects_stale_or_promoted_inputs(self):
        triage,source=tr.load(TRIAGE,TRIAGE_BASELINE)
        archive=self.result["archive27"]
        def evaluate(t,s,p,settings):
            return tr.connect(t,s,p,settings,archive,self.input_delta)
        bad=copy.deepcopy(triage);bad["categories"]["owner_batch_approval"][0]["ownerApprovedValue"]={"enabled":True}
        with self.assertRaises(ValueError):evaluate(bad,source,self.actual_plan,self.settings)
        bad=copy.deepcopy(triage);bad["categories"]["pre_approval_measurable"].append(bad["categories"]["owner_batch_approval"].pop())
        with self.assertRaises(ValueError):evaluate(bad,source,self.actual_plan,self.settings)
        bad=copy.deepcopy(self.actual_plan);bad["unsupplied"].pop()
        with self.assertRaises(ValueError):evaluate(triage,source,bad,self.settings)
        bad=copy.deepcopy(self.actual_plan)
        next(a for a in bad["steps"] if a["step"]=="C-2" and a["kind"]=="require_pages_stopped")["currentObserved"]["present"]=False
        with self.assertRaises(ValueError):evaluate(triage,source,bad,self.settings)
        with self.assertRaises(ValueError):tr.load(TRIAGE_BASELINE,TRIAGE_BASELINE)
    def test_owner_batch_current_exact_targets_and_rollback_inputs(self):
        b=self.result["ownerBatchDirectInput"]
        self.assertEqual(len(b["exactTargets"]),4)
        for x in b["exactTargets"]:
            self.assertEqual(x["current"],x["rollback"]["restoreIdentity"])
            self.assertEqual(x["current"],self.actual_plan["expected_before"][str(x["repositoryId"])])
            self.assertEqual(x["publicMainReadback"]["httpStatus"],200)
            self.assertEqual(x["rollback"]["exactCurrentAdminReadback"],self.actual_plan["existing_admin_observation"][str(x["repositoryId"])])
            self.assertFalse(x["rollback"]["actualRollbackPerformed"])
        steps={x["line"]:x for x in b["existingOrderedCutoverAndRollbackSteps"]}
        self.assertEqual([r["step"] for r in steps["BUILD_LINE"]["rollbackSteps"]],["BR-1","BR-2","BR-3","BR-4","BR-5"])
        self.assertEqual([r["step"] for r in steps["CATALOG_LINE"]["rollbackSteps"]],["CR-1","CR-2","CR-3","CR-4","CR-5","CR-6"])
        self.assertEqual(b["archiveScope"]["count"],27)
        self.assertTrue(b["archiveScope"]["excludedFromPhaseB"])
    def test_owner_batch_uses_existing_sixteen_slots_and_does_not_approve(self):
        b=self.result["ownerBatchDirectInput"];template=b["ownerValueInputTemplate"]
        self.assertEqual(set(template),{x["key"] for x in self.result["existingPlannerTriageBinding"]["mappedRows"] if x["category"]=="owner_batch_approval"})
        self.assertEqual(len(template),16)
        self.assertTrue(all(v=={"supplied":False,"value":None} for v in template.values()))
        self.assertEqual(b["ownerValuesDecided"],0)
        self.assertIsNone(b["actualApproval"]);self.assertFalse(b["actualOperation"])
        self.assertEqual(b["existingMissingItems"],17)
        self.assertEqual(b["runtimeObservation"]["key"],"legacy_catalog.existing_pages_stop_observed")
        self.assertTrue(b["runtimeObservation"]["notIncludedInOwnerValueTemplate"])
        self.assertIsNone(b["runtimeObservation"]["value"])
        self.assertEqual(b["g1ActualOwnerConfirmation"],"0/1")
        self.assertEqual(b["phaseBActualCutover"],"0/2")
    def test_latest_candidate_run_metadata_is_not_a_release(self):
        b=self.result["ownerBatchDirectInput"];e=b["latestCliCandidateRunMetadata"]
        self.assertEqual(e["actualHead"],"cb69dec71895e6d49288a3dcc39a8495f72a3394")
        self.assertEqual(e["metadataVerifiedCount"],3)
        self.assertEqual({x["id"] for x in e["metadataObservations"]},{52199960324,52199960358,52199992931})
        self.assertFalse(e["artifactOriginalsIndependentlyRechecked"])
        self.assertFalse(e["genuineSignedFeedVerified"]);self.assertFalse(e["actualReleaseVerified"])
    def test_synthetic_batch_values_evaluate_in_existing_planner_only(self):
        # Synthetic fixture values only: not a proposed or approved owner target.
        template=self.result["ownerBatchDirectInput"]["ownerValueInputTemplate"]
        values={}
        for key in template:
            role,field=key.split(".",1)
            if field=="actions_policy":v={"enabled":role.startswith("clean"),"allowed_actions":"all","sha_pinning_required":True}
            elif field=="workflow_permissions":v={"default_workflow_permissions":"read","can_approve_pull_request_reviews":False}
            elif field=="main_protection":
                context="resolver" if role=="clean_build" else "validate"
                v={"required_status_checks":{"strict":True,"checks":[{"context":context,"app_id":None}]},
                   "enforce_admins":True,"required_pull_request_reviews":{"required_approving_review_count":1},
                   "restrictions":None,"allow_force_pushes":False,"allow_deletions":False}
            elif field=="pages":v={"build_type":"workflow"}
            elif field=="topics":v=[]
            elif field=="homepage":v=None
            else:v=False
            values[key]={"supplied":True,"value":v}
        evaluated=batch.evaluate_owner_values(values,template,self.settings,self.actual_plan,self.input_delta,self.engine,self.exact_targets,self.snapshot)
        self.assertEqual(evaluated["unsupplied"],["legacy_catalog.existing_pages_stop_observed"])
        self.assertFalse(evaluated["settings_ready"]);self.assertIsNone(evaluated["g1_owner_selection"])
        self.assertIsNone(evaluated["phase_b_execution_approval"]);self.assertFalse(evaluated["actual_mutation_executed"])
        bad=copy.deepcopy(values);bad.pop(next(iter(bad)))
        with self.assertRaises(ValueError):batch.evaluate_owner_values(bad,template,self.settings,self.actual_plan,self.input_delta,self.engine,self.exact_targets,self.snapshot)
    def test_clean_specific_goals_from_existing_comparators(self):
        b={r["field"]:r for r in self.targets[1512723678]["goalComparisons"]}
        c={r["field"]:r for r in self.targets[1512723737]["goalComparisons"]}
        self.assertEqual(len(b),14)
        self.assertEqual(len(c),19)
        self.assertEqual(b["required_status_checks"]["baseline"]["value"],["resolver"])
        self.assertEqual(c["required_status_checks"]["baseline"]["value"],["validate"])
        self.assertEqual(b["private_vulnerability_reporting"]["comparison"],"different")
        self.assertEqual(b["has_discussions"]["comparison"],"unknown_baseline")
        self.assertEqual(c["pages_url"]["baseline"]["value"],"https://pgextwin.github.io/catalog/")
        self.assertEqual(c["has_discussions"]["comparison"],"different")
        self.assertEqual(c["private_vulnerability_reporting"]["comparison"],"different")
    def test_actual_observations_and_exact_plan_target_links(self):
        act=next(a for a in self.actions if a["kind"]=="pages_create")
        self.assertEqual(act["repositoryId"],1512723737)
        self.assertEqual(act["step"],"C-4")
        self.assertFalse(act["observedFrom1594"]["enabled"])
        self.assertIsNone(act["existingPlannerConditionalPayload"])
        self.assertIn("pages_build_type",act["goalComparisonFieldRefs"])
        self.assertEqual(self.result["legacyCatalogPagesStop"]["observedEnabled"],True)
        self.assertEqual(self.result["legacyCatalogPagesStop"]["actualStopObserved"],False)
        self.assertTrue(self.targets[1405939279]["mainProtected"])
        self.assertTrue(self.targets[1405939279]["priorBranchProtectionMain1594"]["protected"])
        self.assertEqual(act["observedFromMuseReadbacks"]["present"],False)
    def test_pending_owner_inputs_remain_pending(self):
        self.assertFalse(self.result["existingPlannerSettingsReady"])
        self.assertNotIn("existing_admin_readback",self.result["existingPlannerUnsupplied"])
        self.assertIn("clean_catalog.pages",self.result["existingPlannerUnsupplied"])
        self.assertNotIn("namespace.pgextwin/catalog-dev",self.result["existingPlannerUnsupplied"])
        for x in self.targets.values():
            for k in ("secretNames","variableNames","environmentNames"):
                self.assertTrue(x[k]["observed"])
                self.assertIsNone(x[k]["names"])
                self.assertEqual(x[k]["count"],x[k]["uniqueCount"])
        self.assertFalse(self.result["secretValuesRead"])
    def test_new_owner_readback_exact_and_safe(self):
        self.assertEqual(self.result["newOwnerReadback"]["observedAtJst"],"2026-12-28T08:32+09:00")
        self.assertFalse(self.result["newOwnerReadback"]["independentlyRetrieved"])
        expected={1405931353:(1,2,5),1405939279:(1,3,2),1512723678:(4,0,0),1512723737:(0,0,0)}
        for rid,target in self.targets.items():
            self.assertEqual(tuple(target[k]["count"] for k in ("secretNames","variableNames","environmentNames")),expected[rid])
            self.assertEqual(target["measuredActions"],{"enabled":True,"allowedActions":"all","shaPinningRequired":True})
            self.assertIs(target["measuredPvr"],False)
        self.assertTrue(self.targets[1405939279]["measuredPages"]["httpsEnforced"])
        for line in self.result["newOwnerReadback"]["nameComparisons"]:
            self.assertFalse(line["targetNamesApproved"])
            self.assertTrue(all(r["sharedCount"]==0 for r in line["byKind"].values()))
    def test_actual_existing_planner_input_reduction(self):
        d=self.result["existingPlannerInputDelta"]
        self.assertEqual((d["before"],d["after"]),(19,17))
        self.assertEqual(d["resolved"],["namespace.pgextwin/build-dev","namespace.pgextwin/catalog-dev"])
        self.assertEqual(d["previousResolved1620"],["existing_admin_readback"])
        self.assertEqual(d["previousResolved1617"],["clean_catalog.has_discussions"])
        self.assertEqual((d["completeCurrentAdminRowsBefore"],d["completeCurrentAdminRowsAfter"]),(4,4))
        self.assertEqual((d["namespaceAvailableBeforeCount"],d["namespaceAvailableAfterCount"]),(0,2))
        self.assertEqual(d["completeCurrentAdminRepositoryIds"],[1405931353,1405939279,1512723678,1512723737])
        self.assertEqual(d["added"],[])
        self.assertEqual(len(self.result["existingPlannerUnsupplied"]),17)
        self.assertNotIn("clean_catalog.has_discussions",self.result["existingPlannerUnsupplied"])
        self.assertTrue(d["approvedCompleteAdminReadback"])
        self.assertFalse(d["actualExecutionApproved"])
        for row in d["partialCurrentAdministratorReadback"].values():
            self.assertEqual(row["actions_policy"]["sha_pinning_required"],True)
            self.assertIs(row["private_vulnerability_reporting"],False)
            self.assertEqual(row["workflow_permissions"]["default_workflow_permissions"],"read")
        self.assertEqual(d["partialCurrentAdministratorReadback"]["1405931353"]["branch_protection_observed"]["required_approving_review_count"],0)
        self.assertEqual(d["partialCurrentAdministratorReadback"]["1512723678"]["branch_protection_observed"],{"protected":False})
        self.assertEqual(set(self.result["remainingExistingInputExplanations"]),set(self.result["existingPlannerUnsupplied"]))
    def test_new_observations_not_substituted_for_owner_goals(self):
        for rid in (1512723678,1512723737):
            by={r["field"]:r for r in self.targets[rid]["goalComparisons"]}
            self.assertTrue(by["actions_sha_pinning_required"]["observed"]["value"])
            self.assertEqual(by["actions_sha_pinning_required"]["comparison"],"unknown_baseline")
            self.assertEqual(by["default_workflow_token_permissions"]["observed"]["value"],"read")
            self.assertEqual(by["default_workflow_token_permissions"]["comparison"],"unknown_baseline")
            self.assertEqual(by["private_vulnerability_reporting"]["observed"]["value"],False)
            self.assertEqual(by["private_vulnerability_reporting"]["comparison"],"different")
        self.assertIn("clean_catalog.pages",self.result["existingPlannerUnsupplied"])
        self.assertFalse(self.result["existingPlannerSettingsReady"])
    def test_additional_readback_exact_current_observation(self):
        self.assertEqual(self.result["additionalOwnerReadback"]["observedAtJst"],"2026-12-28T08:41+09:00")
        self.assertFalse(self.result["additionalOwnerReadback"]["independentlyRetrieved"])
        expected={1405931353:True,1405939279:True,1512723678:False,1512723737:True}
        for rid,t in self.targets.items():
            self.assertEqual(t["measuredWorkflowPermissions"],{"defaultWorkflowPermissions":"read","canApprovePullRequestReviews":expected[rid]})
            self.assertEqual(t["latestAdminReadback"]["observationSources"]["currentPvr"],"08:41")
            self.assertEqual(t["latestAdminReadback"]["observationSources"]["nameInventories"],"08:32")
            self.assertEqual(t["currentVisibility"],"public")
        for rid,ctx in ((1405931353,"resolver"),(1405939279,"validate")):
            b=self.targets[rid]["latestAdminReadback"]["branchProtectionLatest"]
            self.assertTrue(b["strict"]);self.assertEqual(b["contexts"],[ctx])
            self.assertEqual(b["exactApprovingReviewCount"],0);self.assertEqual(b["checkAppBindings"],[{"context":ctx,"app_id":15368}])
    def test_four_exact_rows_reach_existing_planner_without_approval(self):
        for rid in (1512723678,1512723737):
            act=next(a for a in self.actions if a["repositoryId"]==rid and a["kind"]=="enable_pvr")
            self.assertEqual(act["existingPlannerComparison"],"difference")
            self.assertIs(act["observedFromMuseReadbacks"]["value"],False)
            workflow=next(a for a in self.actions if a["repositoryId"]==rid and a["kind"]=="workflow_permissions")
            self.assertIsNone(workflow["existingPlannerConditionalPayload"])
            self.assertEqual(workflow["existingPlannerComparison"],"pending")
        self.assertNotIn("existing_admin_readback",self.result["existingPlannerUnsupplied"])
        self.assertFalse(self.result["existingPlannerSettingsReady"])
    def test_new_protection_full_observation_is_current_not_target(self):
        src=self.result["protectionOwnerReadback"]
        self.assertEqual(src["observedAtJst"],"2026-12-28T08:50+09:00")
        self.assertEqual(src["timePrecision"],"approximate")
        self.assertFalse(src["independentlyRetrieved"])
        for rid,ctx,dismiss in ((1405931353,"resolver",False),(1405939279,"validate",True)):
            b=self.targets[rid]["latestAdminReadback"]["branchProtectionLatest"]
            p=b["fullProtection"]
            self.assertEqual(p["required_status_checks"]["checks"],[{"context":ctx,"app_id":15368}])
            self.assertEqual(p["required_pull_request_reviews"]["required_approving_review_count"],0)
            self.assertEqual(p["required_pull_request_reviews"]["dismiss_stale_reviews"],dismiss)
            self.assertTrue(p["enforce_admins"])
            for k in ("required_signatures","required_linear_history","allow_force_pushes","allow_deletions",
                      "block_creations","required_conversation_resolution","lock_branch","allow_fork_syncing"):
                self.assertIs(p[k],False)
            self.assertEqual(self.targets[rid]["latestAdminReadback"]["observationSources"]["branchProtectionLatest"],"08:50 approximate")
        for rid in (1512723678,1512723737):
            self.assertEqual(self.targets[rid]["latestAdminReadback"]["branchProtectionLatest"],{"protected":False,"httpStatus":404})
            goal={r["field"]:r for r in self.targets[rid]["goalComparisons"]}
            self.assertEqual(goal["required_review_count"]["comparison"],"unknown_baseline")
            self.assertIsNone(goal["required_review_count"]["baseline"]["value"])
        self.assertIn("clean_build.main_protection",self.result["existingPlannerUnsupplied"])
        self.assertIn("clean_catalog.main_protection",self.result["existingPlannerUnsupplied"])
    def test_owner_namespace_availability_is_time_scoped(self):
        src=self.result["namespaceOwnerReadback"];delta=self.result["existingPlannerInputDelta"]
        self.assertEqual(src["observedAtJst"],"2026-12-28T09:02+09:00")
        self.assertFalse(src["independentlyRetrieved"])
        self.assertEqual(delta["namespaceAvailableAtObservation"],{"pgextwin/build-dev":True,"pgextwin/catalog-dev":True})
        self.assertEqual({r["fullName"] for r in src["namespaceObservations"]},{"pgextwin/build-dev","pgextwin/catalog-dev"})
        self.assertTrue(all(r["httpStatus"]==404 and not r["present"] and r["availableAtObservation"] for r in src["namespaceObservations"]))
        self.assertEqual(src["executionTimeRecheck"],"existing Phase B preflight unchanged")
        self.assertFalse(delta["actualExecutionApproved"])
        self.assertFalse(self.result["settingsChanged"])
    def test_reconfirmed_current_policy_is_not_goal(self):
        for rid,target in self.targets.items():
            row=target["latestAdminReadback"]
            self.assertEqual(row["observationSources"]["actionsPolicy"],"09:02")
            self.assertEqual(row["observationSources"]["workflowPermissions"],"09:02")
            self.assertEqual(row["actionsPolicy"],{"enabled":True,"allowedActions":"all","shaPinningRequired":True})
        self.assertEqual(self.targets[1405939279]["latestAdminReadback"]["observationSources"]["pages"],"09:02")
        self.assertEqual(self.targets[1512723737]["latestAdminReadback"]["observationSources"]["pages"],"09:02")
        self.assertEqual(self.targets[1405931353]["latestAdminReadback"]["observationSources"]["pages"],"08:32")
        self.assertTrue(self.result["legacyCatalogPagesStop"]["observedEnabled"])
        self.assertFalse(self.result["legacyCatalogPagesStop"]["actualStopObserved"])
        for label in ("legacy_build.actions_policy","legacy_catalog.actions_policy","clean_build.actions_policy",
                      "clean_catalog.actions_policy","clean_build.workflow_permissions","clean_catalog.workflow_permissions",
                      "clean_catalog.pages","legacy_catalog.existing_pages_stop_observed"):
            self.assertIn(label,self.result["existingPlannerUnsupplied"])
    def test_latest_owner_supply_not_double_counted_or_formal_release(self):
        d=self.result["existingCentralEvidenceDelta"]
        self.assertEqual((d["beforeCovered"],d["afterCovered"],d["total"]),(250,296,296))
        self.assertEqual((d["afterUncovered"],d["afterHistoricShaMismatch"]),(0,0))
        self.assertTrue(d["noDoubleCountOf18"])
        self.assertEqual(d["runObservation"],"Muse_supplied")
        self.assertEqual(d["cliCandidateCompletion"],"0/1")
        self.assertFalse(d["historicVersionDriftRechecked"])
        self.assertEqual(self.result["existingPhaseBInputConvergence"],"1/1")
        self.assertEqual(self.result["g1ActualOwnerConfirmation"],"0/1")
        self.assertEqual(self.result["phaseBActualCutover"],"0/2")
        self.assertIsNone(self.result["ownerSelection"])
        self.assertFalse(self.result["settingsChanged"])
    def test_cli_deterministic_and_candidate_matches(self):
        p=subprocess.run([sys.executable,"-B",str(HERE/"g1_settings_action_join.py"),
                          "--readiness-dir",str(BASE),"--measurement",str(MEASUREMENT),"--triage-input",str(TRIAGE),"--triage-baseline",str(TRIAGE_BASELINE),"--rollback-runbook",str(RUNBOOK)],
                         capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout),self.result)
        candidate=HERE/"g1-settings-action-input.json"
        if candidate.exists():self.assertEqual(candidate.read_text(encoding="utf-8"),p.stdout)
    def test_wrong_measured_source_rejected(self):
        with self.assertRaises(ValueError):j.compose(BASE,BASE/"phase-b-cutover-readiness.json",triage_path=TRIAGE,triage_baseline_path=TRIAGE_BASELINE,rollback_runbook_path=RUNBOOK)

if __name__=="__main__":unittest.main()
