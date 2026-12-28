"""Offline G1 settings/action input join. No live settings or credential API access.

Consumes the exact, separately drafted #1608 baseline, #1594 measurements and
the existing #1595 planner plus #1596/#1598 comparators without reimplementing them.
The output is presentation input; never an approval or an executable change.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import muse_admin_readback as admin
import archive27_presentation as archive_input
import g1_triage_binding as triage_input
import g1_owner_batch_input as owner_batch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DOCS=ROOT/"docs"
FILES={
    "engine":("phase-b-execution-input-code-v1/phase_b_execution_input.py","e122a54d1ab30dbb471ce16d705a1ba78240c2446d4a9e6201d5cfaa44c9f0a3"),
    "build":("build-phase-b-goal-diff-v1/build_phase_b_settings_diff.py","857475e314d3da58a2eceacb5320ff2084c6c4736867c55778d1f3aa689a2a30"),
    "build_projection":("build-phase-b-goal-diff-v1/build-current-projection.json","aea4ee8fa9d66e97e3e7d919d9398bcb57adf764d458c8e87df0393dabb8a4f7"),
    "catalog":("catalog-phase-b-goal-diff-v1/catalog_phase_b_settings_diff.py","1ffd53e128a60ce9a0d3b39c57ae7728a5e373eee056e8cb494ff04e621dc751"),
}
SOURCE_SHA="0503e816d52ab1b054c9b53ddb6e9971548f7c982fcdc9fae3e6409970c55dc7"
BASE_SHA="6062975bfc9b1522d6c5e7e28fd4c6b48fb0020c87e31a24e17689f07e44b583"
VALIDATOR_SHA="bb2d265577331bcf8ccdc262aa279a568e841642ab36d4ca49e9d9fef2c808a1"

def bound(path,expected):
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=expected:raise ValueError("bound source changed")
    return body

def module(name,path,sha):
    bound(path,sha)
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result

def existing(name):
    path,sha=FILES[name];return module("existing_"+name,DOCS/path,sha)

def existing_json(name):
    path,sha=FILES[name];return json.loads(bound(DOCS/path,sha))

def observed_for(kind,m,current):
    if kind=="rename_visibility":return {"fullName":current["currentFullName"],"visibility":current["currentVisibility"]}
    if kind=="actions_policy":return {"enabled":m["actions"]["enabled"],"allowedActions":m["actions"]["allowedActions"],"shaPinningRequired":None}
    if kind=="workflow_permissions":return {k:m["actions"][k] for k in ("defaultWorkflowPermissions","canApprovePullRequestReviews")}
    if kind in ("pages_create","require_pages_stopped"):return m["pages"]
    if kind=="protect_main":return {"protected":m["branchProtectionMain"]["protected"],
           "dependentSettings":m["branchProtectionMain"] if m["branchProtectionMain"]["protected"] else None}
    if kind=="repo_appearance":return {k:m[k] for k in ("homepage","hasWiki","hasDiscussions")}
    if kind=="topics":return {"topics":m["topics"]}
    if kind=="enable_pvr":return m["privateVulnerabilityReporting"]
    return None

def semantic_archive(row):
    return (row["repositoryId"],row["fullName"],row["visibility"],row["archived"])

def compose(readiness_dir,measurement_path,admin_path=admin.PROJECTION,additional_path=admin.ADDITIONAL,protection_path=admin.PROTECTION,namespace_path=admin.NAMESPACE,archive_path=archive_input.PROJECTION,*,triage_path,triage_baseline_path,owner_current_path=owner_batch.CURRENT,rollback_runbook_path):
    # Existing #1608 invariant checker validates its historical source, not a
    # newly imposed live condition. Its status/counters remain immutable.
    readiness=json.loads(bound(readiness_dir/"phase-b-cutover-readiness.json",BASE_SHA))
    validator=module("existing_1608_validator",readiness_dir/"validate_phase_b_cutover_readiness.py",VALIDATOR_SHA)
    if validator.validate_readiness(readiness):raise ValueError("existing readiness source is inconsistent")
    observed=json.loads(bound(measurement_path,SOURCE_SHA))
    if not observed["readOnlyObservation"] or observed["settingsModified"]:raise ValueError("not a read-only measurement")
    build=existing("build");catalog=existing("catalog");engine=existing("engine")
    bp=existing_json("build_projection");cp=catalog.projection()
    if not build.verify_projection(bp,measurement_path) or not catalog.verify_source(cp,measurement_path):raise ValueError("existing measurement projection mismatch")
    bdiff=build.calculate(bp);cdiff=catalog.calculate(cp)
    targets,snapshot=engine.load_inputs();settings=build.load(build.SETTINGS)
    # build_plan is the existing pure constructor. No run(), apply(), adapter,
    # credentials or GitHub clients are invoked or created here.
    latest,admin_by_id=admin.load(admin_path)
    additional,admin_by_id=admin.merge_additional(admin_by_id,additional_path)
    protection,admin_by_id=admin.merge_protection(admin_by_id,protection_path)
    namespace,admin_by_id,availability=admin.merge_namespace(admin_by_id,namespace_path)
    plan,input_delta=admin.target_inputs(settings,admin_by_id,availability,engine,targets,snapshot)
    if plan["g1_owner_selection"] is not None or plan["phase_b_execution_approval"] is not None or plan["actual_mutation_executed"]:
        raise ValueError("different approval or execution state; not this input")
    rows={r["repositoryId"]:r for r in readiness["exactTargets"]["fourTargets"]}
    target_by_id={r["current"]["repositoryId"]:r for r in targets["currentExactFourTargets"]}
    if set(rows)!=set(target_by_id):raise ValueError("exact target set mismatch")
    if set(rows)&set(plan["archive_ids"]):raise ValueError("archive mutation overlap")
    for rid,r in rows.items():
        t=target_by_id[rid];c=t["current"];f=t["conditionalPhaseBTarget"]
        if (r["role"]!=t["role"] or r["currentFullName"]!=c["fullName"] or r["currentVisibility"]!=c["visibility"]
            or r["defaultBranchHead"]!=c["defaultBranchHead"] or r["conditionalTargetFullName"]!=f["fullName"]
            or r["conditionalTargetVisibility"]!=f["visibility"]):raise ValueError("readiness target identity mismatch")
        a=admin_by_id[rid]
        if a["fullName"]!=r["currentFullName"] or a["visibility"]!=r["currentVisibility"] or a["defaultBranch"]!=r["defaultBranch"]:
            raise ValueError("latest owner metadata identity mismatch")
        m=observed["repositories"][r["currentFullName"]]
        if (m["defaultBranch"]!=r["defaultBranch"] or m["private"]!=(r["currentVisibility"]=="private")
            or m["archived"]!=r["currentArchived"] or m["pages"]["enabled"]!=r["hasPages"]
            or m["branchProtectionMain"]["protected"]!=r["mainProtected"]):raise ValueError("observed public settings drift")
    archive=readiness["exactTargets"]["archive27"]["rows"]
    plan_arch={(r["id"],r["full_name"],r["visibility"],r["archived"]) for r in plan["archive_expectations"]}
    if set(map(semantic_archive,archive))!=plan_arch or len(archive)!=len(plan_arch):raise ValueError("archive identity mismatch")
    if set(plan["archive_ids"])&{x["repository_id"] for x in plan["steps"]}:raise ValueError("archive action overlap")
    archive_presentation=archive_input.join_archive(archive_input.load(archive_path),readiness,targets,plan)
    triage,triage_baseline=triage_input.load(triage_path,triage_baseline_path)
    triage_presentation=triage_input.connect(triage,triage_baseline,plan,settings,archive_presentation,input_delta)
    owner_current,rollback_runbook=owner_batch.load(owner_current_path,rollback_runbook_path)
    owner_presentation=owner_batch.compose_owner_bundle(owner_current,rollback_runbook,targets,snapshot,settings,plan,input_delta,triage_presentation,archive_presentation,admin_by_id,engine)
    # The previous comparators own their comparisons. Bind every resulting
    # field to the existing Phase B step, rather than running another parity audit.
    clean_fields={}
    for diff,line in ((bdiff,"BUILD_LINE"),(cdiff,"CATALOG_LINE")):
        fields=copy.deepcopy(diff["comparisonRows"])
        for f in fields:
            if line=="BUILD_LINE":f["existingPhaseBStepRef"]="B-4"
        clean_fields[diff["repositoryId"]]=fields
    # Build PVR was outside #1596's scope; its existing B-5 goal is already
    # fixed by #1595. Build Discussions remains an unsupplied owner choice.
    for key,actual,expected,step in (
        ("private_vulnerability_reporting",observed["repositories"]["pgextwin/build-clean-candidate"]["privateVulnerabilityReporting"],
          settings["existing_fixed_policy"]["both_pvr_enabled"],"B-5"),
        ("has_discussions",observed["repositories"]["pgextwin/build-clean-candidate"]["hasDiscussions"],None,"B-3")):
        clean_fields[1512723678].append({"field":key,"observed":{"status":"known","value":actual,"source":"gemini_1594_measured"},
            "baseline":{"status":"unknown" if expected is None else "known","value":expected,"source":"existing_1595_target"},
            "comparison":"unknown_baseline" if expected is None else "match" if expected==actual else "different",
            "existingPhaseBStepRef":step})
    # Replace historical current observations by the newer supplied current fields;
    # absent latest fields remain unknown rather than backfilled from the old snapshot.
    comparator=catalog.module("existing_rollback_comparator",build.CMP)
    clean_fields={rid:admin.recompare(fs,admin_by_id[rid],snapshot,comparator) for rid,fs in clean_fields.items()}
    lines=[]
    for family in ("BUILD","CATALOG"):
        line=family+"_LINE";order=next(x for x in readiness["executionOrder"] if x["line"]==line)
        line_rows=[r for r in rows.values() if r["line"]==line]
        actions=[]
        for a in plan["steps"]:
            rid=a["repository_id"]
            if rows[rid]["line"]!=line:continue
            r=rows[rid];m=observed["repositories"][r["currentFullName"]];kind=a["kind"]
            ref_fields={"actions_policy":{"actions_enabled","actions_allowed","actions_sha_pinning_required"},
                        "workflow_permissions":{"default_workflow_token_permissions"},"protect_main":{"main_protected","required_status_checks","enforce_admins","pr_review_required","required_review_count","allow_force_pushes","allow_deletions"},
                        "pages_create":{"has_pages","pages_build_type","pages_url","pages_source_branch","pages_source_path","pages_https_enforced"},
                        "require_pages_stopped":{"has_pages"},"enable_pvr":{"private_vulnerability_reporting"},"repo_appearance":{"has_discussions"}}.get(kind,set())
            linked=[x["field"] for x in clean_fields.get(rid,[]) if x["field"] in ref_fields]
            actions.append({"step":a["step"],"kind":kind,"repositoryId":rid,"role":a["role"],
                            "observedFrom1594":observed_for(kind,m,r),"observedFromMuseReadbacks":admin.action_observation(kind,admin_by_id[rid]),"existingPlannerConditionalPayload":a["payload"],
                            "existingPlannerActionReady":a["actionReady"],"existingPlannerComparison":a["dryRunComparison"],
                            "goalComparisonFieldRefs":linked,"executed":False})
        records=[]
        for r in line_rows:
            rid=r["repositoryId"];m=observed["repositories"][r["currentFullName"]];latest_row=admin_by_id[rid]
            records.append({"repositoryId":rid,"role":r["role"],"currentFullName":r["currentFullName"],
                "currentVisibility":r["currentVisibility"],"mainHead":r["defaultBranchHead"],
                "conditionalTargetFullName":r["conditionalTargetFullName"],"conditionalTargetVisibility":r["conditionalTargetVisibility"],
                "identityStep":r["phaseBActionRef"],"rollbackStep":r["rollbackRestoreRef"],
                "measuredPvr":latest_row["currentPvr"]["value"],"measuredDiscussions":latest_row["hasDiscussions"],
                "priorPvrObservation1594":m["privateVulnerabilityReporting"],
                "priorRulesetsCount1594":len(m["rulesets"]),"priorActions1594":m["actions"],
                "measuredActions":latest_row["actionsPolicy"],"measuredWorkflowPermissions":latest_row["workflowPermissions"],"measuredPages":latest_row["pages"],
                "mainProtected":latest_row["mainProtected"],
                "priorBranchProtectionMain1594":m["branchProtectionMain"] if m["branchProtectionMain"]["protected"] else None,
                "latestAdminReadback":latest_row,
                "secretNames":latest_row["nameInventories"]["secret"],"variableNames":latest_row["nameInventories"]["variable"],
                "environmentNames":latest_row["nameInventories"]["environment"],
                "goalComparisons":clean_fields.get(rid,[])})
        lines.append({"line":line,"existingSteps":order["steps"],"targets":records,"actionInputs":actions})
    # Muse explicitly supplied the new result; GitHub PR#1 HEAD was read back,
    # but this task does not re-run, re-fetch artifacts or verify the Run itself.
    closure={"source":"Muse_verified_2026-12-28","previousBasePR":1608,"beforeCovered":250,"afterCovered":296,"total":296,
        "beforeUncovered":46,"afterUncovered":0,"beforeHistoricShaMismatch":18,"afterHistoricShaMismatch":0,
        "normalizationPR":1612,"normalizationHead":"3378ff900119d797c0316b96e03b6a0935600177",
        "connectionPR":1613,"connectionHead":"6e6639261fcf3bc9cee84090f9478203b2774906",
        "candidatePR":1,"candidateHeadReadback":"3c5f85177d3e1af2408e58dd20709517441b2d1b",
        "fixtureRun":52187236340,"fixtureRunConclusion":"success","runObservation":"Muse_supplied",
        "historicVersionDriftRechecked":False,"noDoubleCountOf18":True,"cliCandidateCompletion":"0/1"}
    return {"schema":"pgextwin.g1-phase-b-exact-settings-action-join/v1","mode":"read_only_dry_run",
            "existingReadinessPR":1608,"existingReadinessHead":"2c815d5f182e29440e27e90c27a63981d083d729",
            "existingReadinessSha256":BASE_SHA,"measurementPR":1594,"measurementSha256":SOURCE_SHA,
            "measurementTimeJst":observed["measuredAtJst"],"freshAdministratorMeasurementPerformed":False,
            "newOwnerReadback":{"source":latest["source"],"observedAtJst":latest["measuredAtJst"],"publicProjectionSha256":admin.SHA,
                                 "independentlyRetrieved":False,"nameComparisons":latest["nameComparisons"]},
            "additionalOwnerReadback":{"source":additional["source"],"observedAtJst":additional["measuredAtJst"],
                                      "publicProjectionSha256":admin.ADDITIONAL_SHA,"independentlyRetrieved":False},
            "protectionOwnerReadback":{"source":protection["source"],"observedAtJst":protection["observedAtJst"],
                "timePrecision":protection["timePrecision"],"publicProjectionSha256":admin.PROTECTION_SHA,"independentlyRetrieved":False},
            "namespaceOwnerReadback":{"source":namespace["source"],"observedAtJst":namespace["observedAtJst"],
                "publicProjectionSha256":admin.NAMESPACE_SHA,"independentlyRetrieved":False,
                "namespaceObservations":namespace["namespaceObservations"],"executionTimeRecheck":"existing Phase B preflight unchanged"},
            "existingPlanSha256":plan["plan_sha256"],"lines":lines,
            "archive27":archive_presentation,"existingPlannerTriageBinding":triage_presentation,"ownerBatchDirectInput":owner_presentation,
            "legacyCatalogPagesStop":{"step":"C-2","observedEnabled":admin_by_id[1405939279]["pages"]["present"],
                                      "conditionalGoalEnabled":False,"actualStopObserved":False,"observedSource":"Muse 09:02 current Pages readback"},
            "existingPlannerUnsupplied":plan["unsupplied"],"existingPlannerSettingsReady":plan["settings_ready"],
            "existingPlannerInputDelta":input_delta,"remainingExistingInputExplanations":admin.existing_missing_methods(plan["unsupplied"]),
            "secretAndVariableNames":"Muse_observed_counts_only_actual_names_withheld_public_staging","secretValuesRead":False,
            "existingCentralEvidenceDelta":closure,"existingPhaseBInputConvergence":"1/1",
            "g1ActualOwnerConfirmation":"0/1","phaseBActualCutover":"0/2","settingsChanged":False,
            "actualFinalInspectionVerdict":None,"ownerSelection":None,"noNewFormalConditionOrGate":True}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--readiness-dir",type=Path,required=True)
    p.add_argument("--measurement",type=Path,required=True)
    p.add_argument("--admin-readback",type=Path,default=admin.PROJECTION)
    p.add_argument("--additional-admin-readback",type=Path,default=admin.ADDITIONAL)
    p.add_argument("--protection-readback",type=Path,default=admin.PROTECTION)
    p.add_argument("--namespace-readback",type=Path,default=admin.NAMESPACE)
    p.add_argument("--archive-readback",type=Path,default=archive_input.PROJECTION)
    p.add_argument("--triage-input",type=Path,required=True)
    p.add_argument("--triage-baseline",type=Path,required=True)
    p.add_argument("--owner-current-readback",type=Path,default=owner_batch.CURRENT)
    p.add_argument("--rollback-runbook",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(compose(a.readiness_dir,a.measurement,a.admin_readback,a.additional_admin_readback,a.protection_readback,a.namespace_readback,a.archive_readback,triage_path=a.triage_input,triage_baseline_path=a.triage_baseline,owner_current_path=a.owner_current_readback,rollback_runbook_path=a.rollback_runbook),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
