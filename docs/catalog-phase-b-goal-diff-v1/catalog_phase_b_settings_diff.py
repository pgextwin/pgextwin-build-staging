"""Catalog-only, offline current-vs-Phase-B-goal comparison.

Reuse #1596 input bindings/state helpers and #1583 comparison implementation.
Measured inputs are the scoped #1594 values, not a second live settings audit.
No network, credentials, or repository mutation calls.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BUILD=ROOT/"docs/build-phase-b-goal-diff-v1/build_phase_b_settings_diff.py"
BUILD_SHA="857475e314d3da58a2eceacb5320ff2084c6c4736867c55778d1f3aa689a2a30"
PROJECTION_SHA="b43eb8257a7f08b732a99d66029fde7380d38795494b6c0a792ea4515f0290d8"
SOURCE_SHA="0503e816d52ab1b054c9b53ddb6e9971548f7c982fcdc9fae3e6409970c55dc7"
RUNBOOK_SHA="825ca669a023451ddf928f62c4a0d6aa59d4011ad36e57beb409e6c8eb82df4b"
RID=1512723737
NAME="pgextwin/catalog-clean-candidate"
GOAL_URL="https://pgextwin.github.io/catalog/"

def digest(body):return hashlib.sha256(body).hexdigest()

def bound_file(path,expected):
    body=path.read_bytes()
    if digest(body)!=expected:raise ValueError("bound input changed")
    return body

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj)
    return obj

def helpers():
    bound_file(BUILD,BUILD_SHA)
    common=module("existing_build_goal_helpers",BUILD)
    for path,expected in common.PINNED.items():bound_file(path,expected)
    return common

def projection(path=HERE/"catalog-current-projection.json"):
    return json.loads(bound_file(path,PROJECTION_SHA))

def verify_source(p,path):
    """Verify the projected values against the original, already measured #1594 JSON."""
    if p["observed"]["sha256"]!=SOURCE_SHA:raise ValueError("measurement binding changed")
    src=json.loads(bound_file(path,SOURCE_SHA))
    actual=src["repositories"][NAME];old=src["repositories"]["pgextwin/catalog"];current=p["current"]
    return (src["readOnlyObservation"] is True and src["settingsModified"] is False
      and src["measuredAtJst"]==p["observed"]["measuredAtJst"]
      and current["visibility"]==("private" if actual["private"] else "public")
      and actual["defaultBranch"]==current["defaultBranch"]
      and all(actual[k]==current[k] for k in ("pages","actions","branchProtectionMain","hasDiscussions","privateVulnerabilityReporting"))
      and len(actual["rulesets"])==current["rulesetsCount"]
      and old["pages"]==p["referenceOnly"]["pages"]
      and old["actions"]["canApprovePullRequestReviews"]==p["referenceOnly"]["canApprovePullRequestReviews"]
      and len(old["rulesets"])==p["referenceOnly"]["rulesetsCount"])

def verify_goal_reference(p,path):
    """Read-only check of the already fixed #1499 C-4 public destination."""
    if p["goalEvidence"]["sha256"]!=RUNBOOK_SHA:raise ValueError("goal binding changed")
    doc=json.loads(bound_file(path,RUNBOOK_SHA))
    line=next(x for x in doc["lines"] if x["id"]=="CATALOG_LINE")
    actions={x["step"]:x["action"] for x in line["cutoverOrderSteps"]}
    return (GOAL_URL in actions["C-4"] and all(s in actions for s in ("C-5","C-6"))
            and p["goalEvidence"]["expectedPagesUrl"]==GOAL_URL)

def calculate(p):
    b=helpers()
    baseline=b.load(b.BASE);targets=b.load(b.TARGET);settings=b.load(b.SETTINGS)
    c=p["current"];identity=p["identityEvidence"]
    if (p["schema"]!="pgextwin.catalog-phase-b-current-settings-projection/v1"
        or p["observed"]["pr"]!=1594 or p["observed"]["sha256"]!=SOURCE_SHA
        or not p["observed"]["readOnlyObservation"] or p["observed"]["settingsModified"]
        or identity["repositoryId"]!=RID or identity["fullName"]!=NAME
        or c["repositoryId"]!=RID or c["fullName"]!=NAME or c["visibility"]!="public"):
        raise ValueError("observed identity or measurement scope mismatch")
    target=next(x for x in targets["currentExactFourTargets"] if x["current"]["repositoryId"]==RID)
    if target["role"]!="clean_catalog" or target["current"]["fullName"]!=NAME:
        raise ValueError("existing target mismatch")
    if targets["existingDecision"]["currentOwnerSelection"] is not None:
        raise ValueError("re-review changed owner decision input")
    policy=settings["existing_fixed_policy"]
    if (policy["catalog_required_check"]!="validate" or policy["catalog_pages_build_type"]!="workflow"
        or not policy["catalog_discussions_enabled"] or not policy["both_pvr_enabled"]
        or policy["required_pr_review_count"] is not None):
        raise ValueError("existing target policy changed")
    if p["goalEvidence"]["sha256"]!=RUNBOOK_SHA or p["goalEvidence"]["expectedPagesUrl"]!=GOAL_URL:
        raise ValueError("existing C-4 goal reference mismatch")
    known,unknown,na=b.known,b.unknown,b.na
    expected={
      "has_pages":known(True,"existing_phase_b_c4_pages_enable"),
      "pages_build_type":known(policy["catalog_pages_build_type"],"existing_phase_b_catalog_workflow"),
      "pages_url":known(GOAL_URL,"existing_1499_c4_destination"),
      "pages_source_branch":unknown("owner_exact_pages_payload_not_supplied"),
      "pages_source_path":unknown("owner_exact_pages_payload_not_supplied"),
      "pages_https_enforced":unknown("owner_exact_target_not_supplied"),
      "has_discussions":known(policy["catalog_discussions_enabled"],"existing_phase_b_c6"),
      "private_vulnerability_reporting":known(policy["both_pvr_enabled"],"existing_phase_b_c6"),
      "actions_enabled":known(True,"existing_phase_b_workflow_policy"),
      "actions_allowed":unknown("owner_target_not_supplied"),
      "actions_sha_pinning_required":unknown("owner_target_not_supplied"),
      "default_workflow_token_permissions":unknown("owner_target_not_supplied"),
      "main_protected":known(True,"existing_phase_b_main_protection"),
      "required_status_checks":known([policy["catalog_required_check"]],"existing_phase_b_validate"),
      "enforce_admins":known(True,"existing_phase_b_protection_policy"),
      "pr_review_required":known(True,"existing_phase_b_protection_policy"),
      "required_review_count":unknown("owner_exact_count_not_supplied"),
      "allow_force_pushes":known(False,"existing_phase_b_protection_policy"),
      "allow_deletions":known(False,"existing_phase_b_protection_policy"),
    }
    pg=c["pages"];ac=c["actions"];bp=c["branchProtectionMain"]
    observed={
      "has_pages":known(pg["enabled"],"gemini_1594_measured"),
      "has_discussions":known(c["hasDiscussions"],"gemini_1594_measured"),
      "private_vulnerability_reporting":known(c["privateVulnerabilityReporting"],"gemini_1594_measured"),
      "actions_enabled":known(ac["enabled"],"gemini_1594_measured"),
      "actions_allowed":known(ac["allowedActions"],"gemini_1594_measured"),
      "actions_sha_pinning_required":unknown("not_measured_in_1594"),
      "default_workflow_token_permissions":known(ac["defaultWorkflowPermissions"],"gemini_1594_measured"),
      "main_protected":known(bp["protected"],"gemini_1594_measured"),
    }
    # Disabled Pages and unprotected main have no applicable dependent settings.
    # Legacy main:/ and historical HTTPS state are never substituted as goals.
    if pg["enabled"] or bp["protected"]:
        raise ValueError("changed settings require a fresh scoped observation")
    for k in ("pages_build_type","pages_url","pages_source_branch","pages_source_path","pages_https_enforced"):
        observed[k]=na("pages_disabled")
    for k in b.FIELDS[6:]:observed[k]=na("unprotected_main")
    goal=copy.deepcopy(baseline);seen=copy.deepcopy(baseline)
    for data,fields in ((goal,expected),(seen,observed)):
        next(x for x in data["repositories"] if x["repository_id"]==RID)["fields"].update(fields)
    result=module("existing_rollback_comparator",b.CMP).compare(goal,seen)
    rows=[x for x in next(x for x in result["repositories"] if x["repository_id"]==RID)["fieldComparisons"]
          if x["field"] in expected]
    refs={}
    for step,keys in (("C-4",("has_pages","pages_build_type","pages_url","pages_source_branch","pages_source_path","pages_https_enforced")),
                      ("C-6",("has_discussions","private_vulnerability_reporting"))):
        refs.update({x:step for x in keys})
    for row in rows:row["existingPhaseBStepRef"]=refs.get(row["field"],"C-5")
    old=p["referenceOnly"]
    return {"schema":"pgextwin.catalog-phase-b-target-diff/v1","mode":"read_only_dry_run",
      "sourcePRs":[1499,1583,1587,1594,1595,1596],"repositoryId":RID,
      "comparisonRows":rows,
      "fieldCounts":{k:sum(x["comparison"]==k for x in rows) for k in ("match","different","unknown_baseline","unknown_observation","not_applicable_baseline")},
      "legacyReferenceOnly":[
        {"field":"pages_source","legacy":old["pages"]["source"],"phaseBTarget":None,"status":"owner_exact_payload_not_supplied"},
        {"field":"canApprovePullRequestReviews","legacy":old["canApprovePullRequestReviews"],"current":ac["canApprovePullRequestReviews"],"phaseBTarget":None,"status":"owner_target_not_supplied"},
        {"field":"rulesetsCount","legacy":old["rulesetsCount"],"current":c["rulesetsCount"],"phaseBTarget":None,"status":"no_final_target_in_existing_phase_b_plan"}],
      "measurementTimeJst":p["observed"]["measuredAtJst"],"freshSettingsMeasurementPerformed":False,
      "existingSettingsPoint":"known_difference_with_unsupplied_details",
      "settingsChanged":False,"actualFinalInspectionVerdict":None,"actualPointIncrement":0,
      "noNewFormalConditionOrGate":True}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--projection",type=Path,default=HERE/"catalog-current-projection.json")
    parser.add_argument("--source-snapshot",type=Path)
    parser.add_argument("--goal-runbook",type=Path)
    args=parser.parse_args();p=projection(args.projection)
    if args.source_snapshot and not verify_source(p,args.source_snapshot):raise ValueError("measurement projection mismatch")
    if args.goal_runbook and not verify_goal_reference(p,args.goal_runbook):raise ValueError("goal reference mismatch")
    print(json.dumps(calculate(p),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
