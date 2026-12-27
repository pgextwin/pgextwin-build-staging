"""Phase B execution-input candidate. Default is offline dry-run; no credentials read.
Live application requires a separately supplied G1 decision, plan-bound approval,
explicit --apply and confirmation file. No repository deletion operation exists.
"""
import argparse
import copy
import hashlib
import hmac
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGET_PATH = ROOT / "docs/g1-exact-target-latest-rollback-binding-v1/g1-exact-target-latest.json"
SNAPSHOT_PATH = ROOT / "docs/phase-b-readonly-rollback-snapshot-comparator-v1/current-public-snapshot.json"
COMPARATOR_PATH = ROOT / "docs/phase-b-readonly-rollback-snapshot-comparator-v1/rollback_snapshot_diff.py"
SETTINGS_PATH = Path(__file__).with_name("pending-phase-b-settings.json")
TARGET_SHA = "fe1aa5ac3005527063265faa321e71e425fcde0c56b5584ac5f0c51f245bb947"
TARGET_HEAD = "d9a89f2b2b0e9078bedb2079eef7f33a0667ec0a"
SNAPSHOT_SHA = "a7eecb300f9cabb9dc9e0cf0055aca994469f194139a477bfb420dec5a82a0e8"
COMPARATOR_SHA = "f7222447b1ebea7f99f0b49084c1bdf5ccbdf0f8bb3d0bb141eff4500a56f3dc"
IDS = (1405931353, 1512723678, 1405939279, 1512723737)
ROLE_IDS = dict(zip(("legacy_build", "clean_build", "legacy_catalog", "clean_catalog"), IDS))
ALLOWED_REPO_NAMES = {"pgextwin/build","pgextwin/build-dev","pgextwin/build-clean-candidate",
                      "pgextwin/catalog","pgextwin/catalog-dev","pgextwin/catalog-clean-candidate"}
SCHEMA = "pgextwin.phase-b-settings-input/v1"

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

def digest_bytes(b):
    return hashlib.sha256(b).hexdigest()

def read_bound(path, digest):
    body = path.read_bytes()
    if not hmac.compare_digest(digest_bytes(body),digest):
        raise ValueError("bound input changed")
    return json.loads(body)

def load_inputs():
    targets = read_bound(TARGET_PATH, TARGET_SHA)
    snapshot = read_bound(SNAPSHOT_PATH, SNAPSHOT_SHA)
    ref=targets["rollbackSnapshotBinding"]
    if ref["snapshotSHA256"]!=SNAPSHOT_SHA or ref["comparatorSHA256"]!=COMPARATOR_SHA:
        raise ValueError("rollback binding mismatch")
    if digest_bytes(COMPARATOR_PATH.read_bytes())!=COMPARATOR_SHA:
        raise ValueError("rollback comparator changed")
    sp=importlib.util.spec_from_file_location("bound_rollback",COMPARATOR_PATH)
    mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
    if mod.compare(snapshot,snapshot)["counts"]["different"]!=0:
        raise ValueError("rollback input mismatch")
    return targets,snapshot

def field(row,name):
    state=row.get("fields",{}).get(name,{})
    return state.get("value") if state.get("status")=="known" else None

def explicit(fields,key):
    # known null (e.g. homepage) is distinct from not supplied
    v=fields.get(key)
    return isinstance(v,dict) and v.get("supplied") is True and "value" in v

def val(fields,key):
    return fields[key]["value"] if explicit(fields,key) else None

def protection_ok(payload,required):
    if not isinstance(payload,dict):return False
    mandatory={"required_status_checks","enforce_admins","required_pull_request_reviews","restrictions",
               "allow_force_pushes","allow_deletions"}
    if not mandatory.issubset(payload):return False
    allowed=mandatory|{"required_linear_history","block_creations","required_conversation_resolution","lock_branch","allow_fork_syncing"}
    if set(payload)-allowed:return False
    checks=payload.get("required_status_checks")
    reviews=payload.get("required_pull_request_reviews")
    if not isinstance(checks,dict) or type(checks.get("strict")) is not bool:return False
    # Exact check context and optional app binding are intentionally owner supplied.
    rows=checks.get("checks")
    if not isinstance(rows,list) or any(not isinstance(x,dict) for x in rows):return False
    if [x.get("context") for x in rows]!=[required]:return False
    if not isinstance(reviews,dict) or type(reviews.get("required_approving_review_count")) is not int:return False
    return reviews["required_approving_review_count"]>0 and payload["enforce_admins"] is True and payload["allow_force_pushes"] is False and payload["allow_deletions"] is False

def policy_ok(p, legacy=False):
    if not isinstance(p,dict) or set(p)!={"enabled","allowed_actions","sha_pinning_required"}:return False
    if type(p["enabled"]) is not bool or type(p["sha_pinning_required"]) is not bool:return False
    if p["allowed_actions"] not in {"all","local_only","selected"}:return False
    return legacy or p["enabled"]

def workflow_ok(p):
    return isinstance(p,dict) and set(p)=={"default_workflow_permissions","can_approve_pull_request_reviews"} and p["default_workflow_permissions"] in {"read","write"} and type(p["can_approve_pull_request_reviews"]) is bool

def selected_ok(p):
    return isinstance(p,dict) and set(p)=={"github_owned_allowed","verified_allowed","patterns_allowed"} and type(p["github_owned_allowed"]) is bool and type(p["verified_allowed"]) is bool and isinstance(p["patterns_allowed"],list) and all(isinstance(x,str) for x in p["patterns_allowed"])

def admin_input_ok(x):
    if not isinstance(x,dict):return False
    required={"actions_policy","workflow_permissions","private_vulnerability_reporting","branch_protection_observed","pages_observed"}
    if not required.issubset(x) or set(x)-required-{"selected_actions"}:return False
    if not policy_ok(x["actions_policy"],True) or not workflow_ok(x["workflow_permissions"]) or type(x["private_vulnerability_reporting"]) is not bool:return False
    if x["actions_policy"]["allowed_actions"]=="selected" and not selected_ok(x.get("selected_actions")):return False
    if "selected_actions" in x and not selected_ok(x["selected_actions"]):return False
    bp=x["branch_protection_observed"]
    if not isinstance(bp,dict) or type(bp.get("protected")) is not bool:return False
    if bp["protected"]:
        if set(bp)!={"protected","strict","checks","enforce_admins","required_approving_review_count","allow_force_pushes","allow_deletions"}:return False
        if any(type(bp[k]) is not bool for k in ("strict","enforce_admins","allow_force_pushes","allow_deletions")):return False
        if type(bp["required_approving_review_count"]) is not int or bp["required_approving_review_count"]<0:return False
        if not isinstance(bp["checks"],list) or any(not isinstance(c,dict) or set(c)!={"context","app_id"} or not isinstance(c["context"],str) or (c["app_id"] is not None and type(c["app_id"]) is not int) for c in bp["checks"]):return False
    elif set(bp)!={"protected"}:return False
    pa=x["pages_observed"]
    return isinstance(pa,dict) and type(pa.get("present")) is bool and (set(pa)=={"present","build_type","html_url"} and isinstance(pa["build_type"],str) and isinstance(pa["html_url"],str) if pa["present"] else set(pa)=={"present"})

def actions(rows, desired, role, add, blockers):
    p=val(desired,"actions_policy")
    if not policy_ok(p,role.startswith("legacy")):
        blockers.append(role+".actions_policy")
    add("actions_policy",p if policy_ok(p,role.startswith("legacy")) else None,role)
    if isinstance(p,dict) and p.get("allowed_actions")=="selected":
        v=val(desired,"selected_actions")
        if not selected_ok(v):blockers.append(role+".selected_actions")
        add("selected_actions",v if selected_ok(v) else None,role)
    if role.startswith("clean"):
        q=val(desired,"workflow_permissions")
        if not workflow_ok(q):blockers.append(role+".workflow_permissions")
        add("workflow_permissions",q if workflow_ok(q) else None,role)

def build_plan(target,snapshot,settings):
    if settings.get("schema")!=SCHEMA:raise ValueError("settings schema")
    lines=target["conditionalExistingOrder"]["lines"]
    if [x["id"] for x in lines]!=["BUILD_LINE","CATALOG_LINE"]:raise ValueError("existing line order")
    by_role={x["role"]:x for x in target["currentExactFourTargets"]}
    base={x["repository_id"]:x for x in snapshot["repositories"]}
    if tuple(by_role[k]["current"]["repositoryId"] for k in ROLE_IDS)!=IDS or set(base)!=set(IDS):
        raise ValueError("identity scope")
    archive=target["archiveProtection"]["rows"]
    if len(archive)!=27 or len({x["repositoryId"] for x in archive})!=27 or set(IDS)&{x["repositoryId"] for x in archive}:
        raise ValueError("archive scope")
    for role,rid in ROLE_IDS.items():
        b=base[rid];c=by_role[role]["current"]
        if b["role"]!=role or field(b,"full_name")!=c["fullName"] or field(b,"visibility")!=c["visibility"] or field(b,"default_branch_head")!=c["defaultBranchHead"]:
            raise ValueError("rollback identity mismatch")
    pending=[]
    supplied_admin=settings.get("approved_current_admin_snapshot")
    valid_admin={str(rid):supplied_admin[str(rid)] for rid in IDS if isinstance(supplied_admin,dict) and str(rid) in supplied_admin and admin_input_ok(supplied_admin[str(rid)])}
    # Existing requirements: G1 exact targets and owner-confirmed destination availability.
    availability=settings.get("destination_name_availability",{})
    for destination in ("pgextwin/build-dev","pgextwin/catalog-dev"):
        if availability.get(destination) is not True:pending.append("namespace."+destination)
    steps=[]
    expected_before={rid:{"repository_id":rid,"full_name":field(base[rid],"full_name"),
                          "visibility":field(base[rid],"visibility"),"default_branch_head":field(base[rid],"default_branch_head")}
                     for rid in IDS}
    def action(step,kind,role,payload):
        rid=ROLE_IDS[role]
        b=base[rid]
        observed_admin=valid_admin.get(str(rid),{})
        current=None
        if kind=="rename_visibility":
            current={"full_name":field(b,"full_name"),"visibility":field(b,"visibility")}
        elif kind=="repo_appearance":
            current={k:field(b,k) for k in ("homepage","has_wiki","has_discussions")}
        elif kind=="topics":current={"names":field(b,"topics")}
        elif kind in {"actions_policy","workflow_permissions","selected_actions"}:
            current=observed_admin.get(kind)
        elif kind=="protect_main":current=observed_admin.get("branch_protection_observed")
        elif kind=="pages_create":current=observed_admin.get("pages_observed") or {"present":field(b,"has_pages")}
        elif kind=="require_pages_stopped":current=observed_admin.get("pages_observed") or {"present":field(b,"has_pages")}
        elif kind=="enable_pvr":current=observed_admin.get("private_vulnerability_reporting")
        comparison="pending" if payload is None or current is None else "match" if current==payload else "difference"
        if kind=="topics" and current is not None and payload is not None and isinstance(current.get("names"),list):
            comparison="match" if sorted(current["names"])==sorted(payload["names"]) else "difference"
        if kind=="require_pages_stopped":comparison="readback_only" if payload is not None else "pending"
        if kind=="verify_line_identity":comparison="readback_only"
        if kind=="enable_pvr" and current is not None:comparison="match" if current is True else "difference"
        steps.append({"step":step,"kind":kind,"role":role,"repository_id":rid,
                      "currentObserved":copy.deepcopy(current),"payload":copy.deepcopy(payload),
                      "actionReady":payload is not None,"dryRunComparison":comparison})
    def identity(step,role):
        p=by_role[role]["conditionalPhaseBTarget"]
        action(step,"rename_visibility",role,{"full_name":p["fullName"],"visibility":p["visibility"]})
    for family in ("build","catalog"):
        legacy="legacy_"+family;clean="clean_"+family;letter="B" if family=="build" else "C"
        ld=settings.get("roles",{}).get(legacy,{})
        cd=settings.get("roles",{}).get(clean,{})
        def add_legacy(kind,payload,role):action(letter+"-2",kind,role,payload)
        actions(base,ld,legacy,add_legacy,pending)
        if family=="catalog":
            # #1499 C-2 already requires legacy Pages serving to stop.
            # No Pages/repository delete endpoint is automated by this candidate.
            proof=val(ld,"existing_pages_stop_observed")
            if proof is not True:pending.append("legacy_catalog.existing_pages_stop_observed")
            action("C-2","require_pages_stopped",legacy,{} if proof is True else None)
        identity(letter+"-2",legacy)
        identity(letter+"-3",clean)
        # Preserve exact owner choices: do not copy old About/Wiki values blindly.
        for k in ("topics","homepage","has_wiki","has_discussions"):
            if not explicit(cd,k):pending.append(clean+"."+k)
        topics=val(cd,"topics")
        if explicit(cd,"topics") and (not isinstance(topics,list) or any(not isinstance(x,str) for x in topics)):pending.append(clean+".topics")
        if explicit(cd,"homepage") and val(cd,"homepage") is not None and not isinstance(val(cd,"homepage"),str):pending.append(clean+".homepage")
        for k in ("has_wiki","has_discussions"):
            if explicit(cd,k) and type(val(cd,k)) is not bool:pending.append(clean+"."+k)
        if family=="catalog" and explicit(cd,"has_discussions") and val(cd,"has_discussions") is not True:pending.append(clean+".has_discussions")
        about={"homepage":val(cd,"homepage"),"has_wiki":val(cd,"has_wiki"),"has_discussions":val(cd,"has_discussions")} if all(explicit(cd,k) for k in ("homepage","has_wiki","has_discussions")) and (val(cd,"homepage") is None or isinstance(val(cd,"homepage"),str)) and type(val(cd,"has_wiki")) is bool and type(val(cd,"has_discussions")) is bool else None
        action(letter+"-3","repo_appearance",clean,about)
        action(letter+"-3","topics",clean,{"names":topics} if isinstance(topics,list) and all(isinstance(x,str) for x in topics) else None)
        if family=="catalog":
            page=val(cd,"pages")
            if not isinstance(page,dict) or page.get("build_type")!="workflow" or set(page)-{"build_type","source"}:pending.append(clean+".pages")
            action("C-4","pages_create",clean,page if isinstance(page,dict) and page.get("build_type")=="workflow" and not set(page)-{"build_type","source"} else None)
        else:
            # Existing policy: no Build Pages.
            action("B-4","require_pages_stopped",clean,{})
        step="B-4" if family=="build" else "C-5"
        def add_clean(kind,payload,role):action(step,kind,role,payload)
        actions(base,cd,clean,add_clean,pending)
        prot=val(cd,"main_protection")
        if not protection_ok(prot,"resolver" if family=="build" else "validate"):pending.append(clean+".main_protection")
        action(step,"protect_main",clean,prot if protection_ok(prot,"resolver" if family=="build" else "validate") else None)
        action("B-5" if family=="build" else "C-6","enable_pvr",clean,{})
        action("B-7" if family=="build" else "C-8","verify_line_identity",clean,{"repository_ids":[ROLE_IDS[legacy],ROLE_IDS[clean]],"expected_names":[by_role[legacy]["conditionalPhaseBTarget"]["fullName"],by_role[clean]["conditionalPhaseBTarget"]["fullName"]],"expected_visibility":[by_role[legacy]["conditionalPhaseBTarget"]["visibility"],by_role[clean]["conditionalPhaseBTarget"]["visibility"]]})
    # Existing administrator details must be supplied, never inferred from #1533 old values.
    # Owner may attach an approved current snapshot with exactly the four identities.
    observed=valid_admin if isinstance(supplied_admin,dict) and set(supplied_admin)==set(map(str,IDS)) and set(valid_admin)==set(map(str,IDS)) else None
    if observed is None:pending.append("existing_admin_readback")
    # Deduplicate only reporting, not operations.
    hold=sorted(set(pending))
    plan={"schema":"pgextwin.phase-b-execution-plan/v1","existingStepOrder":[{"id":l["id"],"phaseBStepIds":l["phaseBStepIds"],"rollbackStepIds":l["rollbackStepIds"]} for l in lines],"targets_sha256":TARGET_SHA,
          "target_head":TARGET_HEAD,"snapshot_sha256":SNAPSHOT_SHA,
          "g1_owner_selection":target["existingDecision"]["currentOwnerSelection"],
          "archive_ids":[x["repositoryId"] for x in archive],
          "archive_expectations":[{"id":x["repositoryId"],"full_name":x["currentName"],"visibility":x["currentVisibility"],"archived":x["currentArchived"]} for x in archive],
          "expected_before":{str(k):v for k,v in expected_before.items()},
          "existing_admin_observation":observed,
          "steps":steps,"unsupplied":hold,
          "settings_ready":not hold and all(x["actionReady"] for x in steps),
          "actual_mutation_executed":False,"phase_b_execution_approval":None}
    plan["plan_sha256"]=digest_bytes(canonical(plan))
    return plan

def validate_apply(plan,apply,approval,token):
    if not apply:raise PermissionError("apply flag absent")
    if not plan["settings_ready"]:raise PermissionError("existing inputs not supplied")
    unsigned={k:v for k,v in plan.items() if k!="plan_sha256"}
    if digest_bytes(canonical(unsigned))!=plan.get("plan_sha256"):raise PermissionError("plan changed")
    if not isinstance(approval,dict) or approval.get("owner_explicit_g1_approval") is not True or approval.get("g1_choice")!=1:
        raise PermissionError("G1 approval absent")
    if approval.get("target_head")!=TARGET_HEAD or approval.get("target_sha256")!=TARGET_SHA or approval.get("snapshot_sha256")!=SNAPSHOT_SHA:
        raise PermissionError("approval binding mismatch")
    if approval.get("plan_sha256")!=plan["plan_sha256"]:raise PermissionError("plan not approved")
    expected=approval.get("confirmation_sha256")
    if not isinstance(token,str) or not token or not isinstance(expected,str) or not re.fullmatch("[0-9a-f]{64}",expected) or not hmac.compare_digest(digest_bytes(token.encode("utf-8")),expected):
        raise PermissionError("confirmation mismatch")
    if set(plan["archive_ids"])&{x["repository_id"] for x in plan["steps"]}:raise PermissionError("archive target")

def run(plan, adapter, apply=False, approval=None, token=None):
    if not apply:
        return {"mode":"dry_run","plan":plan,"writes":0,"execution_authorized":False}
    validate_apply(plan,apply,approval,token)
    adapter.preflight(plan,apply=apply,approval=approval,token=token)
    completed=[]
    for action in plan["steps"]:
        if action["repository_id"] not in IDS or action["repository_id"] in plan["archive_ids"]:
            raise PermissionError("operation out of scope")
        try:
            adapter.perform(action)
            adapter.verify(action)
        except Exception:
            if hasattr(adapter,"lock"):adapter.lock()
            # Never retry or continue to a later repository after a failed operation.
            return {"mode":"approved_apply","stopped_at":action["step"],"failed_kind":action["kind"],
                    "completed":completed,"requires_existing_rollback_review":True,
                    "public_completion_claim":False,"failedOperationMayHaveChangedState":True,"automaticRollbackExecuted":False}
        completed.append({"step":action["step"],"kind":action["kind"],"repository_id":action["repository_id"]})
    return {"mode":"approved_apply","completed":completed,"requires_existing_readback":True,
            "public_completion_claim":False}

# The actual transport is only imported/created after the explicit authorization
# check in main. Tests pass an injected in-memory API adapter to run().
def main(argv=None):
    p=argparse.ArgumentParser(description="Phase B exact-ID execution input; dry-run by default.")
    p.add_argument("--settings",type=Path,default=SETTINGS_PATH)
    p.add_argument("--apply",action="store_true")
    p.add_argument("--approval-file",type=Path)
    p.add_argument("--confirmation-file",type=Path)
    args=p.parse_args(argv)
    try:
        target,snapshot=load_inputs()
        settings=json.loads(args.settings.read_text(encoding="utf-8"))
        plan=build_plan(target,snapshot,settings)
        if not args.apply:
            print(json.dumps(run(plan,None),ensure_ascii=False,indent=2))
            return 0
        if args.approval_file is None or args.confirmation_file is None:raise PermissionError("explicit inputs absent")
        approval=json.loads(args.approval_file.read_text(encoding="utf-8"))
        token=args.confirmation_file.read_text(encoding="utf-8").rstrip("\r\n")
        validate_apply(plan,True,approval,token)
        # Production transport is read/constructed only after externally supplied authorization.
        from phase_b_github_adapter import GitHubAdapter
        credential=os.environ.get("PGEXTWIN_PHASE_B_GITHUB_TOKEN")
        if not credential:raise PermissionError("authorized transport absent")
        result=run(plan,GitHubAdapter(credential),True,approval,token)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 3 if "stopped_at" in result else 0
    except (OSError, ValueError, PermissionError, KeyError, TypeError):
        print(json.dumps({"mode":"blocked","writes":0,"execution_authorized":False,
                          "reason":"missing_or_mismatched_existing_inputs"},ensure_ascii=False))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
