"""Read-only Build-only current-vs-existing-Phase-B-goal projection.
Uses Gemini #1594 measured values, not legacy parity as final policy.
Reuses #1583 comparator and #1595 fixed intent. No network or setting changes.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
BASE=ROOT/"docs/phase-b-readonly-rollback-snapshot-comparator-v1/current-public-snapshot.json"
CMP=ROOT/"docs/phase-b-readonly-rollback-snapshot-comparator-v1/rollback_snapshot_diff.py"
TARGET=ROOT/"docs/g1-exact-target-latest-rollback-binding-v1/g1-exact-target-latest.json"
SETTINGS=ROOT/"docs/phase-b-execution-input-code-v1/pending-phase-b-settings.json"
ENGINE=ROOT/"docs/phase-b-execution-input-code-v1/phase_b_execution_input.py"
PINNED={
 BASE:"a7eecb300f9cabb9dc9e0cf0055aca994469f194139a477bfb420dec5a82a0e8",
 CMP:"f7222447b1ebea7f99f0b49084c1bdf5ccbdf0f8bb3d0bb141eff4500a56f3dc",
 TARGET:"fe1aa5ac3005527063265faa321e71e425fcde0c56b5584ac5f0c51f245bb947",
 SETTINGS:"fda609088d5780c40e8c1b234da2ada66ffd6ef01104ba817a107bb46aafb978",
 ENGINE:"e122a54d1ab30dbb471ce16d705a1ba78240c2446d4a9e6201d5cfaa44c9f0a3",
}
RID=1512723678
FIELDS=("has_pages","actions_enabled","actions_allowed","actions_sha_pinning_required",
        "default_workflow_token_permissions","main_protected","required_status_checks","enforce_admins",
        "pr_review_required","required_review_count","allow_force_pushes","allow_deletions")

def digest(b):return hashlib.sha256(b).hexdigest()
def known(v,source):return {"status":"known","value":v,"source":source}
def unknown(source):return {"status":"unknown","value":None,"source":source}
def na(source):return {"status":"not_applicable","value":None,"source":source}
def load(path):return json.loads(path.read_text(encoding="utf-8"))

def verify_projection(proj,source_path):
    """Optional exact readback of the existing public #1594 source; never fetches it."""
    body=source_path.read_bytes()
    if digest(body)!=proj["observed"]["sha256"]:raise ValueError("measurement snapshot changed")
    src=json.loads(body)
    a=src["repositories"]["pgextwin/build-clean-candidate"];b=proj["current"]
    return (src["readOnlyObservation"] and not src["settingsModified"]
            and src["measuredAtJst"]==proj["observed"]["measuredAtJst"]
            and all(a[k]==b[k] for k in ("pages","actions","branchProtectionMain"))
            and len(a["rulesets"])==b["rulesetsCount"])

def calculate(proj):
    for file,want in PINNED.items():
        if digest(file.read_bytes())!=want:raise ValueError("existing input changed")
    baseline=load(BASE);target=load(TARGET);settings=load(SETTINGS)
    current=proj["current"]
    if (proj["observed"]["pr"]!=1594 or not proj["observed"]["readOnlyObservation"] or proj["observed"]["settingsModified"]
        or current["repositoryId"]!=RID or current["publicRepoIdReadback"]!=RID
        or current["fullName"]!="pgextwin/build-clean-candidate" or current["visibility"]!="public"):
        raise ValueError("measured identity mismatch")
    row=next(x for x in target["currentExactFourTargets"] if x["current"]["repositoryId"]==RID)
    if row["role"]!="clean_build" or row["current"]["fullName"]!=current["fullName"]:raise ValueError("target mismatch")
    policy=settings["existing_fixed_policy"]
    if (not policy["build_pages_unused"] or policy["build_required_check"]!="resolver"
        or policy["required_pr_review_count"] is not None):
        raise ValueError("existing target policy changed")
    if target["existingDecision"]["currentOwnerSelection"] is not None:raise ValueError("re-review changed owner decision input")
    # Exact fixed intent only; details absent from #1595 remain unprovided.
    desired={
      "has_pages":known(False,"existing_phase_b_build_pages_unused"),
      "actions_enabled":known(True,"existing_phase_b_workflow_policy"),
      "actions_allowed":unknown("owner_target_not_supplied"),
      "actions_sha_pinning_required":unknown("owner_target_not_supplied"),
      "default_workflow_token_permissions":unknown("owner_target_not_supplied"),
      "main_protected":known(True,"existing_phase_b_main_protection"),
      "required_status_checks":known([policy["build_required_check"]],"existing_phase_b_resolver"),
      "enforce_admins":known(True,"existing_phase_b_protection_policy"),
      "pr_review_required":known(True,"existing_phase_b_protection_policy"),
      "required_review_count":unknown("owner_exact_count_not_supplied"),
      "allow_force_pushes":known(False,"existing_phase_b_protection_policy"),
      "allow_deletions":known(False,"existing_phase_b_protection_policy"),
    }
    pg=current["pages"];ac=current["actions"];bp=current["branchProtectionMain"]
    actual={
      "has_pages":known(pg["enabled"],"gemini_1594_measured"),
      "actions_enabled":known(ac["enabled"],"gemini_1594_measured"),
      "actions_allowed":known(ac["allowedActions"],"gemini_1594_measured"),
      "actions_sha_pinning_required":unknown("not_measured_in_1594"),
      "default_workflow_token_permissions":known(ac["defaultWorkflowPermissions"],"gemini_1594_measured"),
      "main_protected":known(bp["protected"],"gemini_1594_measured"),
    }
    # An unprotected branch has no applicable protection subfield values. Don't
    # interpret absent fields as a measured false rule or zero reviewer count.
    if bp["protected"]:raise ValueError("new protected state needs exact scoped observation")
    for key in FIELDS[6:]:actual[key]=na("unprotected_main")
    expected=copy.deepcopy(baseline);seen=copy.deepcopy(baseline)
    e=next(x for x in expected["repositories"] if x["repository_id"]==RID)
    s=next(x for x in seen["repositories"] if x["repository_id"]==RID)
    e["fields"].update(desired);s["fields"].update(actual)
    mod_spec=importlib.util.spec_from_file_location("existing_rollback_comparator",CMP)
    mod=importlib.util.module_from_spec(mod_spec);mod_spec.loader.exec_module(mod)
    result=mod.compare(expected,seen)
    rows=next(x["fieldComparisons"] for x in result["repositories"] if x["repository_id"]==RID)
    rows=[x for x in rows if x["field"] in FIELDS]
    # Only this existing Build setting scope, not whole pre-cutover verdict.
    return {"schema":"pgextwin.build-phase-b-target-diff/v1","mode":"read_only_dry_run",
      "sourcePRs":[1594,1595,1583,1587],"repositoryId":RID,
      "comparisonRows":rows,
      "fieldCounts":{k:sum(x["comparison"]==k for x in rows) for k in ["match","different","unknown_baseline","unknown_observation","not_applicable_baseline"]},
      "legacyReferenceOnly":[
        {"field":"canApprovePullRequestReviews","legacy":proj["legacyReferenceOnly"]["canApprovePullRequestReviews"],
         "current":ac["canApprovePullRequestReviews"],"phaseBTarget":None,"status":"owner_target_not_supplied"},
        {"field":"rulesetsCount","legacy":proj["legacyReferenceOnly"]["rulesetsCount"],"current":current["rulesetsCount"],
         "phaseBTarget":None,"status":"no_final_target_in_existing_phase_b_plan"}],
      "existingSettingsPoint":"known_difference_with_unsupplied_details",
      "settingsChanged":False,"actualFinalInspectionVerdict":None,"actualPointIncrement":0,
      "noNewFormalConditionOrGate":True}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--projection",type=Path,default=HERE/"build-current-projection.json")
    p.add_argument("--source-snapshot",type=Path)
    a=p.parse_args()
    proj=load(a.projection)
    if a.source_snapshot and not verify_projection(proj,a.source_snapshot):raise ValueError("projection mismatch")
    print(json.dumps(calculate(proj),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
