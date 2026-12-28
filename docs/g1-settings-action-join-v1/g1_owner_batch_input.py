"""Build an owner-review data bundle from the existing exact G1 planner.

No GitHub clients, write APIs, approval-token generation or live apply.
Future values are only evaluated in the already existing pure planner.
"""
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
CURRENT=HERE/"owner-batch-current-public-observations.json"
CURRENT_SHA="9cfa67f2177e71747fd2cd9cf9277843e2e618c84e48f3847dc69b45fa042cf8"
RUNBOOK_SHA="825ca669a023451ddf928f62c4a0d6aa59d4011ad36e57beb409e6c8eb82df4b"
RUNBOOK_HEAD="a03a6acbc6fac339a6edaae61141263446987c53"
PRIOR_PLAN_SHA="d59ce63ded78fc271ae56348a3d82f2a59f742fc3ad3753c83c8164fe2b7af67"

def bound(path,sha):
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=sha:raise ValueError("owner decision source changed")
    return json.loads(body)

def load(current_path,runbook_path):
    return bound(current_path,CURRENT_SHA),bound(runbook_path,RUNBOOK_SHA)

def existing_candidate_settings(settings,plan,input_delta,engine,targets,snapshot):
    candidate=copy.deepcopy(settings)
    candidate["roles"]["clean_catalog"]["has_discussions"]={"supplied":True,"value":True}
    candidate["approved_current_admin_snapshot"]=copy.deepcopy(plan["existing_admin_observation"])
    candidate["destination_name_availability"]=copy.deepcopy(input_delta["namespaceAvailableAtObservation"])
    before=engine.build_plan(targets,snapshot,candidate)
    if before["plan_sha256"]!=plan["plan_sha256"]:raise ValueError("existing current planner inputs differ")
    return candidate

def evaluate_owner_values(values,template,settings,plan,input_delta,engine,targets,snapshot):
    """Offline evaluation of explicit future input values, never an approval."""
    if set(values)!=set(template):raise ValueError("owner decision slots differ from existing sixteen")
    candidate=existing_candidate_settings(settings,plan,input_delta,engine,targets,snapshot)
    for key,item in values.items():
        if not isinstance(item,dict) or set(item)!={"supplied","value"} or type(item["supplied"]) is not bool:
            raise ValueError("existing input shape invalid")
        if not item["supplied"] and item["value"] is not None:raise ValueError("unsupplied slot carries a value")
        role,field=key.split(".",1)
        candidate["roles"][role][field]=copy.deepcopy(item)
    result=engine.build_plan(targets,snapshot,candidate)
    if result["g1_owner_selection"] is not None or result["phase_b_execution_approval"] is not None or result["actual_mutation_executed"]:
        raise ValueError("offline values are not G1 authorization")
    return result

def target_constraints(field,role,policy):
    """Existing #1595 input shape/intent only; no defaults for unchosen fields."""
    if field=="actions_policy":
        return {"existingValidator":"policy_ok","requiredKeys":["enabled","allowed_actions","sha_pinning_required"],
                "targetEnabledFixed":True if role.startswith("clean") else None,
                "allowedActionsChoices":["all","local_only","selected"],"selectedPolicyUsesExistingSelectedActionsInput":True,
                "exactAllowedActions":None,"exactShaPinningRequired":None}
    if field=="workflow_permissions":
        return {"existingValidator":"workflow_ok","requiredKeys":["default_workflow_permissions","can_approve_pull_request_reviews"],
                "defaultWorkflowPermissionsChoices":["read","write"],"exactDefaultWorkflowPermissions":None,
                "exactCanApprovePullRequestReviews":None}
    if field=="main_protection":
        context=policy["build_required_check"] if role=="clean_build" else policy["catalog_required_check"]
        return {"existingValidator":"protection_ok","requiredStatusCheckContext":context,"enforceAdmins":True,
                "allowForcePushes":False,"allowDeletions":False,"existingValidatorRequiresPositiveReviewCount":True,
                "exactReviewCount":policy["required_pr_review_count"],"exactStrictAndCheckAppBinding":None,
                "exactRestrictions":None,"requiredKeys":["required_status_checks","enforce_admins","required_pull_request_reviews",
                                                          "restrictions","allow_force_pushes","allow_deletions"]}
    if field=="pages":
        return {"existingFixedBuildType":policy["catalog_pages_build_type"],"allowedExistingPayloadKeys":["build_type","source"],
                "exactSourcePayload":None,"existingRunbookPlannedDestination":"https://pgextwin.github.io/catalog/"}
    return {"existingValueType":({"topics":"array_of_strings","homepage":"nullable_string","has_wiki":"boolean",
                                 "has_discussions":"boolean"})[field],"exactValue":None}

def compose_owner_bundle(current,runbook,targets,snapshot,settings,plan,input_delta,triage,archive,admin_rows,engine):
    if current["schema"]!="pgextwin.g1-owner-batch-current-public-observations/v1" or current["settingsModified"] or current["administratorReadbackRepeated"]:
        raise ValueError("public metadata observation scope")
    if plan["plan_sha256"]!=PRIOR_PLAN_SHA or plan["settings_ready"] or plan["g1_owner_selection"] is not None:
        raise ValueError("existing planner state differs")
    fresh={r["id"]:r for r in current["repositories"]}
    target_by_id={r["current"]["repositoryId"]:r for r in targets["currentExactFourTargets"]}
    if len(fresh)!=len(current["repositories"]) or set(fresh)!=set(target_by_id) or set(fresh)!=set(admin_rows):
        raise ValueError("exact public target identities differ")
    rollrows={r["repository_id"]:r for r in snapshot["repositories"]}
    exact=[]
    for rid,t in target_by_id.items():
        c=t["current"];f=fresh[rid];m=f["mainBranchObservation"];a=admin_rows[rid]
        if (f["fullName"]!=c["fullName"] or f["visibility"]!=c["visibility"] or f["defaultBranch"]!=c["defaultBranch"]
            or f["archived"]!=c["archived"] or m["status"]!=200 or m["branch"]!=c["defaultBranch"]
            or m["mainHead"]!=c["defaultBranchHead"] or m["protected"]!=a["mainProtected"]):
            raise ValueError("fresh target public identity drift")
        before=plan["expected_before"][str(rid)]
        if before!={"repository_id":rid,"full_name":f["fullName"],"visibility":f["visibility"],"default_branch_head":m["mainHead"]}:
            raise ValueError("existing rollback identity drift")
        r=t["rollbackBinding"]
        restore_fields=rollrows[rid]["fields"]
        exact.append({"repositoryId":rid,"role":t["role"],"line":t["line"],
          "current":before,"publicMainReadback":{"httpStatus":m["status"],"httpDate":m["httpDate"],"protected":m["protected"]},
          "conditionalPhaseBTarget":{"fullName":t["conditionalPhaseBTarget"]["fullName"],
                 "visibility":t["conditionalPhaseBTarget"]["visibility"],"actionReference":t["conditionalPhaseBTarget"]["actionReference"],
                 "executed":False},
          "rollback":{"identityRestoreStep":r["identityRestoreStep"],"readbackStep":r["readbackStep"],
             "restoreIdentity":before,"baselinePublicSettings1583":{k:restore_fields[k] for k in ("description","topics","homepage","has_wiki","has_discussions")},
             "exactCurrentAdminReadback":plan["existing_admin_observation"][str(rid)],
             "fullCurrentBranchProtection":a["branchProtectionLatest"],"fullCurrentPages":a["pages"],
             "currentAdminObservationSources":a["observationSources"],"actualRollbackPerformed":False}})
    drafts=current["candidateDrafts"]
    if len(drafts)!=3 or any(not d["draft"] or d["merged"] or d["state"]!="open" for d in drafts):raise ValueError("candidate draft state changed")
    cli=current["latestCliCandidateEvidence"];cli_draft=next(x for x in drafts if x["repository"]==cli["candidateRepository"] and x["pr"]==cli["candidatePrNumber"])
    if cli_draft["head"]!=cli["actualHead"] or cli["metadataVerifiedCount"]!=len(cli["metadataObservations"]):
        raise ValueError("CLI candidate metadata binding differs")
    if ({r["id"] for r in cli["metadataObservations"]}!=set(cli["ownerSuppliedRuns"])
        or any(r["status"]!="completed" or r["conclusion"]!="success" for r in cli["metadataObservations"])):
        raise ValueError("CLI Run metadata observation mismatch")
    steps=[]
    for line in runbook["lines"]:
        expected=next(x for x in targets["conditionalExistingOrder"]["lines"] if x["id"]==line["id"])
        if ([r["step"] for r in line["cutoverOrderSteps"]]!=expected["phaseBStepIds"]
            or [r["step"] for r in line["rollbackSteps"]]!=expected["rollbackStepIds"]):
            raise ValueError("existing cutover/rollback order differs")
        steps.append({"line":line["id"],"cutoverSteps":copy.deepcopy(line["cutoverOrderSteps"]),
                      "rollbackSteps":copy.deepcopy(line["rollbackSteps"]),"sourcePR":1499,
                      "sourceHead":RUNBOOK_HEAD,"existingOperationsOnly":True,"actualExecution":False})
    template={};slots=[]
    policy=settings["existing_fixed_policy"]
    for row in triage["mappedRows"]:
        if row["category"]!="owner_batch_approval":continue
        key=row["key"];role,field=key.split(".",1)
        act=next(a for a in plan["steps"] if a["role"]==role and a["kind"]==row["existingPlannerActionKind"])
        current_value=act["currentObserved"][field] if act["kind"]=="repo_appearance" else act["currentObserved"]
        template[key]={"supplied":False,"value":None}
        slots.append({"key":key,"repositoryId":row["repositoryId"],"role":role,"existingStep":row["existingPlannerStep"],
                      "existingActionKind":row["existingPlannerActionKind"],"currentObservedValue":current_value,
                      "currentValueSource":"existing_complete_admin_and_public_observations",
                      "existingTargetConstraintSource":"#1595 existing planner and #1499 runbook",
                      "existingTargetConstraints":target_constraints(field,role,policy),"ownerApprovedTarget":None})
    if set(template)!={r["key"] for r in triage["mappedRows"] if r["category"]=="owner_batch_approval"} or len(template)!=16:
        raise ValueError("existing owner batch slots differ")
    if evaluate_owner_values(template,template,settings,plan,input_delta,engine,targets,snapshot)["plan_sha256"]!=plan["plan_sha256"]:
        raise ValueError("unanswered owner template changed existing planner")
    runtime=next(r for r in triage["mappedRows"] if r["category"]=="phase_b_execution_time_observed")
    return {"schema":"pgextwin.g1-existing-owner-batch-direct-input/v1","sourceCurrentPublicObservationSha256":CURRENT_SHA,
       "existingRollbackSnapshotSha256":engine.SNAPSHOT_SHA,"existingTargetSha256":engine.TARGET_SHA,
       "existingRunbookSha256":RUNBOOK_SHA,"existingPlanSha256":plan["plan_sha256"],
       "exactTargets":exact,"candidateDrafts":drafts,"latestCliCandidateRunMetadata":cli,
       "existingOrderedCutoverAndRollbackSteps":steps,"archiveScope":{"count":archive["count"],"excludedFromPhaseB":True,
           "sourceExistingArchivePresentation":"archive27","laterPrivateOrDeletionApproval":None},
       "ownerBatchSlots":slots,"ownerValueInputTemplate":template,"ownerChoiceSource":archive["g1Presentation"],
       "runtimeObservation":{"key":runtime["key"],"step":runtime["existingPlannerStep"],"currentPagesEnabled":True,
           "value":None,"executed":False,"notIncludedInOwnerValueTemplate":True},
       "existingMissingItems":len(plan["unsupplied"]),"ownerValueSlotCount":len(template),"ownerValuesDecided":0,
       "g1ActualOwnerConfirmation":"0/1","phaseBActualCutover":"0/2","existingG1InputConvergence":"1/1",
       "settingsReady":plan["settings_ready"],"actualApproval":None,"actualOperation":False,
       "existingExecutionTimeReverification":"unchanged","noNewFormalConditionOrGate":True}
