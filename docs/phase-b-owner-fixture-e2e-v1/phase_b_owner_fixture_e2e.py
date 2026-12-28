"""End-to-end *synthetic* owner-input rehearsal of the existing G1/Phase B path.

The only input selector is a fixed fixture marker. No owner input/credential
file, live execution option, or real approval is accepted. Mock state is thrown
away; the actual #1631 and #1654 binding remains unchanged.
"""
import argparse
import copy
import json
import sys
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
DOCS=HERE.parent
for d in ("g1-existing-inputs-offline-runner-v1","g1-settings-action-join-v1",
          "phase-b-integrated-mock-dry-run-v1"):
    sys.path.insert(0,str(DOCS/d))
import g1_preapproval_offline_runner as runner
import g1_owner_batch_input as batch
import phase_b_integrated_dry_run as dryrun

engine=dryrun.engine
FIXTURE="FIXTURE-ONLY-NOT-AN-OWNER-APPROVAL"
C2="legacy_catalog.existing_pages_stop_observed"

def require(ok,message):
    if not ok:raise ValueError(message)

def fixture_owner_values(template):
    """Generate only deterministic synthetic values for the existing keys."""
    require(len(template)==16 and all(v=={"supplied":False,"value":None} for v in template.values()),
            "existing unanswered owner template differs")
    values={}
    for key in template:
        role,field=key.split(".",1)
        if field=="actions_policy":
            value={"enabled":role.startswith("clean"),"allowed_actions":"all","sha_pinning_required":True}
        elif field=="workflow_permissions":
            value={"default_workflow_permissions":"read","can_approve_pull_request_reviews":False}
        elif field=="main_protection":
            check="resolver" if role=="clean_build" else "validate"
            value={"required_status_checks":{"strict":True,"checks":[{"context":check,"app_id":-1}]},
                "enforce_admins":True,"required_pull_request_reviews":{"required_approving_review_count":1},
                "restrictions":None,"allow_force_pushes":False,"allow_deletions":False}
        elif field=="pages":value={"build_type":"workflow"}
        elif field=="topics":value=["fixture-only-g1-rehearsal"]
        elif field=="homepage":value="https://fixture.invalid/g1-rehearsal/"+role
        elif field in ("has_wiki","has_discussions"):value=False
        else:raise ValueError("unexpected existing owner field")
        values[key]={"supplied":True,"value":value}
    return values

def actual_input():
    # Reuse the exact #1654 runner manifest and its existing classifier.
    manifest=runner.load_manifest()
    bound=json.loads(dryrun.freshness.bound_file(dryrun.freshness.BOUND,dryrun.freshness.BOUND_SHA))
    partition=runner.verify_partition(bound,manifest)
    owner,expected=dryrun.exact_inputs()
    require(owner==bound["ownerBatchDirectInput"],"owner source binding differs")
    targets,snapshot=engine.load_inputs()
    settings=copy.deepcopy(dryrun.fixture.PENDING)
    actual=copy.deepcopy(settings)
    actual["roles"]["clean_catalog"]["has_discussions"]={"supplied":True,"value":True}
    actual["approved_current_admin_snapshot"]={
        str(x["repositoryId"]):copy.deepcopy(x["rollback"]["exactCurrentAdminReadback"])
        for x in owner["exactTargets"]}
    delta=bound["existingPlannerInputDelta"]
    actual["destination_name_availability"]=copy.deepcopy(delta["namespaceAvailableAtObservation"])
    actual_plan=engine.build_plan(targets,snapshot,actual)
    require(actual_plan["plan_sha256"]==owner["existingPlanSha256"]==bound["existingPlanSha256"],
            "materialized prior actual planner SHA differs")
    require(actual_plan["unsupplied"]==partition["existingUnsuppliedKeys"] and not actual_plan["settings_ready"]
            and actual_plan["g1_owner_selection"] is None and actual_plan["phase_b_execution_approval"] is None,
            "actual plan unexpectedly resolved or authorized")
    return bound,partition,owner,expected,targets,snapshot,settings,delta,actual_plan

def action_key(row):
    return (row["repository_id"],row["role"],row["step"],row["kind"])

def original_pending(plan):
    return {action_key(a):a for a in plan["steps"] if a["dryRunComparison"]=="pending"}

def transitions(initial,plan):
    pending=original_pending(initial)
    after={action_key(a):a for a in plan["steps"]}
    require(len(pending)==14 and len(after)==len(plan["steps"]) and set(pending)<=set(after),
            "existing pending action scope differs")
    out=[]
    for k,a in pending.items():
        new=after[k]
        out.append({"repositoryId":k[0],"role":k[1],"step":k[2],"kind":k[3],
                    "actualPayloadWasNull":a["payload"] is None,
                    "fixturePayloadPresent":new["payload"] is not None,
                    "fixtureActionReady":new["actionReady"]})
    return out

def owner_stage(inputs,marker):
    require(marker==FIXTURE,"explicit fixture-only marker required")
    bound,partition,owner,expected,targets,snapshot,settings,delta,actual_plan=inputs
    template=owner["ownerValueInputTemplate"]
    values=fixture_owner_values(template)
    require(set(values)==set(partition["existingUnsuppliedKeys"])-{C2},"owner keys do not match prior partition")
    # Existing #1631 evaluator does the first stage. Reconstruct the exact same
    # settings to make the result usable by the existing #1595 mock execution.
    evaluated=batch.evaluate_owner_values(values,template,settings,actual_plan,delta,engine,targets,snapshot)
    candidate=batch.existing_candidate_settings(settings,actual_plan,delta,engine,targets,snapshot)
    for key,value in values.items():
        role,field=key.split(".",1)
        candidate["roles"][role][field]=copy.deepcopy(value)
    require(engine.build_plan(targets,snapshot,candidate)==evaluated,"evaluated plan disagrees with next-stage settings")
    require(evaluated["unsupplied"]==[C2] and not evaluated["settings_ready"]
            and evaluated["g1_owner_selection"] is None and evaluated["phase_b_execution_approval"] is None,
            "owner fixture values must leave the separate C-2 observation pending")
    rows=transitions(actual_plan,evaluated)
    require(sum(x["fixtureActionReady"] for x in rows)==13,"owner stage did not resolve the 13 corresponding actions")
    return values,candidate,evaluated,rows

def rehearse(marker):
    require(marker==FIXTURE,"explicit fixture-only marker required")
    inputs=actual_input()
    bound,partition,owner,expected,targets,snapshot,settings,delta,actual_plan=inputs
    actual_unchanged=copy.deepcopy((bound,actual_plan))
    values,candidate,owner_plan,owner_rows=owner_stage(inputs,marker)
    # Existing #1638 MemoryAPI is the only transport. Before the separate
    # synthetic runtime observation, there is no permission to even mock-apply.
    api=dryrun.MemoryAPI(candidate,expected)
    adapter=dryrun.MemoryAdapter(api)
    before=dryrun.state_snapshot(api)
    diagnostic=engine.run(owner_plan,adapter)
    require(diagnostic["writes"]==0 and not diagnostic["execution_authorized"] and
            api.requests==[] and api.mutations==[],"pending owner stage unexpectedly invoked transport")
    old=1405939279
    runtime=owner["runtimeObservation"]
    require(runtime["value"] is None and runtime["executed"] is False and runtime["currentPagesEnabled"] is True
            and api.repos[old]["has_pages"] is True and old in api.pages,
            "actual C-2 baseline observation differs")

    # Synthetic observed stop is separate from the sixteen synthetic decisions.
    # This is direct in-memory fixture setup, not a Pages operation or proof.
    c2_fixture={"marker":FIXTURE,"key":C2,"step":"C-2","fixtureObservedStopped":True,
                "actualObservedStopped":None,"actualOperation":False}
    candidate["roles"]["legacy_catalog"]["existing_pages_stop_observed"]={"supplied":True,"value":True}
    candidate["approved_current_admin_snapshot"][str(old)]["pages_observed"]={"present":False}
    api.pages.pop(old)
    api.repos[old]["has_pages"]=False
    api.admin[str(old)]["pages_observed"]={"present":False}
    synthetic=engine.build_plan(targets,snapshot,candidate)
    require(synthetic["unsupplied"]==[] and synthetic["settings_ready"]
            and synthetic["g1_owner_selection"] is None and synthetic["phase_b_execution_approval"] is None,
            "synthetic observation did not resolve the remaining planner input")
    rows=transitions(actual_plan,synthetic)
    require(len(rows)==sum(x["fixtureActionReady"] for x in rows)==14,"synthetic stage pending actions differ")
    # Only the original, internally generated #1595 test authorization fixture
    # is passed to the unchanged guard. No caller-controlled approval/token.
    require(type(adapter) is dryrun.MemoryAdapter and type(api) is dryrun.MemoryAPI and adapter._fixture is api,
            "in-memory fixture transport required")
    approval,token=dryrun.fixture.approved_fixture(synthetic)
    with patch("urllib.request.OpenerDirector.open",side_effect=AssertionError("no live transport in fixture rehearsal")):
        result=engine.run(synthetic,adapter,True,approval,token)
    expected_trace=[{k:a[k] for k in ("step","kind","repository_id")} for a in synthetic["steps"]]
    require(result.get("completed")==expected_trace and len(expected_trace)==23 and
            "stopped_at" not in result and result["public_completion_claim"] is False,
            "mock end-to-end ordered execution failed")
    order=[s["step"] for line in owner["existingOrderedCutoverAndRollbackSteps"] for s in line["cutoverSteps"]]
    require([a["step"] for a in expected_trace]==sorted([a["step"] for a in expected_trace],key=order.index),
            "existing cutover order differs")
    final_ids={r["repositoryId"]:(r["conditionalPhaseBTarget"]["fullName"],r["conditionalPhaseBTarget"]["visibility"])
               for r in owner["exactTargets"]}
    require({i:(api.repos[i]["full_name"],api.repos[i]["visibility"]) for i in engine.IDS}==final_ids,
            "mock identity/visibility readback differs")
    require(all(api.repos[i]["default_branch_head"]==before[0][i]["default_branch_head"] for i in engine.IDS)
            and all(api.repos[i]==before[0][i] for i in synthetic["archive_ids"]),
            "mock archive or HEAD scope changed")
    require((bound,actual_plan)==actual_unchanged and actual_plan["unsupplied"]==partition["existingUnsuppliedKeys"],
            "actual input changed during synthetic rehearsal")
    return {"mode":FIXTURE,"actualSourcePlanSha256":actual_plan["plan_sha256"],
            "actualExistingUnsuppliedKeys":partition["existingUnsuppliedKeys"],
            "actualExistingCategoryCounts":partition["existingCategoryCounts"],"actualOwnerValuesDecided":0,
            "actualRuntimeObservation":copy.deepcopy(runtime),"actualG1":"0/1","actualPhaseB":"0/2",
            "actualSettingsReady":False,"actualExecutionAuthorized":False,"actualOperationsExecuted":False,
            "fixtureOwnerValues":values,"fixtureOwnerValueCount":len(values),
            "fixtureAfterOwner":{"ownerPlanSha256":owner_plan["plan_sha256"],"unsupplied":owner_plan["unsupplied"],
                "settingsReady":False,"transportRequests":0,"pendingActionTransitions":owner_rows,
                "resolvedOriginalPendingActions":sum(x["fixtureActionReady"] for x in owner_rows)},
            "fixtureRuntimeObservation":c2_fixture,
            "fixtureAfterRuntime":{"fixturePlanSha256":synthetic["plan_sha256"],"unsupplied":synthetic["unsupplied"],
                "settingsReadyInFixtureOnly":True,"pendingActionTransitions":rows,"resolvedOriginalPendingActions":14},
            "mockCompletedTrace":result["completed"],"mockCompletedActions":len(result["completed"]),
            "mockMutationRequests":len(api.mutations),"archiveIdsExcluded":len(synthetic["archive_ids"]),
            "mockFinalIdentityReadbacks":[{"repositoryId":i,"fullName":api.repos[i]["full_name"],
                "visibility":api.repos[i]["visibility"],"fixtureOnly":True} for i in engine.IDS],
            "manualRunbookStepsNotExecuted":sorted(set(order)-{a["step"] for a in expected_trace}),
            "nativeOrRealOperationsClaimed":False,"newFormalConditionsOrDenominatorsAdded":0}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture-only",action="store_true",required=True)
    p.parse_args(argv)
    print(json.dumps(rehearse(FIXTURE),ensure_ascii=False,indent=2))

if __name__=="__main__":main()
