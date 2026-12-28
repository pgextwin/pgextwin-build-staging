"""Offline integration fixture for #1595, #1631, #1635 and #1583.

The only transport is the existing in-memory MockAPI. No live mode, rollback
executor, network call or additional Phase B requirement is introduced.
"""
import copy
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
DOCS=HERE.parent
# Reuse the original implementation *and* its existing synthetic fixture.
for relative in ("phase-b-execution-input-code-v1","g1-freshness-detection-v1",
                 "phase-b-readonly-rollback-snapshot-comparator-v1"):
    sys.path.insert(0,str(DOCS/relative))
import phase_b_execution_input as engine
import test_phase_b_execution_input as fixture
import rollback_snapshot_diff as comparator
import g1_freshness_detector as freshness
from phase_b_github_adapter import GitHubAdapter

LEGACY_CATALOG=1405939279

def exact_inputs():
    bound=json.loads(freshness.bound_file(freshness.BOUND,freshness.BOUND_SHA))
    return bound["ownerBatchDirectInput"],freshness.load_bound()

class MemoryAPI(fixture.MockAPI):
    """Existing mock with deterministic injection on request/response boundaries."""
    def __init__(self,settings,expected,write_fault=None,read_fault=None):
        super().__init__(settings)
        self.write_fault=write_fault
        self.read_fault=read_fault
        self.action_index=0
        self.in_readback=False
        self.write_action_indices=[]
        self.request_action_indices=[]
        for rid,record in expected.items():
            for field,state in record["fields"].items():
                if state["status"]=="known" and field!="main_protected":
                    self.repos[rid][field]=copy.deepcopy(state["value"])
            self.admin[str(rid)]=copy.deepcopy(record["admin"]["exactCurrentAdminReadback"])
            p=record["admin"]["fullCurrentBranchProtection"]
            if p["protected"]:
                self.prot[rid]=copy.deepcopy(p["fullProtection"])
            else:self.prot.pop(rid,None)
            p=record["admin"]["fullCurrentPages"]
            if p["present"]:
                self.pages[rid]={"build_type":p["buildType"],"html_url":p["htmlUrl"],
                    "source":{"branch":p["sourceBranch"],"path":p["sourcePath"]},
                    "https_enforced":p["httpsEnforced"]}
            else:self.pages.pop(rid,None)

    def __call__(self,method,path,payload,allow404):
        self.request_action_indices.append(self.action_index)
        if self.in_readback and self.read_fault==self.action_index:
            self.requests.append((method,path))
            raise RuntimeError("synthetic readback transport failure")
        if method!="GET":
            self.write_action_indices.append(self.action_index)
            ordinal=len(self.write_action_indices)
            if self.write_fault==(ordinal,"before"):
                self.requests.append((method,path))
                self.mutations.append((method,path,copy.deepcopy(payload)))
                raise RuntimeError("synthetic failure before mock state change")
            result=super().__call__(method,path,payload,allow404)
            if self.write_fault==(ordinal,"after"):
                raise RuntimeError("synthetic lost response after mock state change")
            return result
        return super().__call__(method,path,payload,allow404)

class MemoryAdapter(GitHubAdapter):
    """Transport cannot fall through to the live GitHub implementation."""
    def __init__(self,api):
        if type(api) is not MemoryAPI:raise TypeError("in-memory fixture required")
        super().__init__("MOCK-ONLY",api)
        self.api=api
        self.action_number=0
        self.state_after_action=[]

    def _request(self,*args,**kwargs):
        if self._fixture is not self.api:raise AssertionError("fixture transport lost")
        return super()._request(*args,**kwargs)

    def perform(self,action):
        self.action_number+=1
        self.api.action_index=self.action_number
        return super().perform(action)

    def verify(self,action):
        self.api.in_readback=True
        try:
            result=super().verify(action)
            self.state_after_action.append(state_snapshot(self.api))
            return result
        finally:self.api.in_readback=False

def state_snapshot(api):
    return copy.deepcopy((api.repos,api.admin,api.prot,api.pages))

def synthetic_case(pages_stopped=True,write_fault=None,read_fault=None):
    """Goals and any C-2 observation are synthetic, never owner authorization."""
    bundle,expected=exact_inputs()
    settings=fixture.config()
    settings["approved_current_admin_snapshot"]={
        str(rid):copy.deepcopy(r["admin"]["exactCurrentAdminReadback"])
        for rid,r in expected.items()}
    api=MemoryAPI(settings,expected,write_fault,read_fault)
    baseline=project_snapshot(api)
    if pages_stopped:
        # Represent an externally supplied C-2 stop *in memory only*. The actual
        # #1631 observation is active and its stop value remains null.
        api.pages.pop(LEGACY_CATALOG)
        api.repos[LEGACY_CATALOG]["has_pages"]=False
        api.admin[str(LEGACY_CATALOG)]["pages_observed"]={"present":False}
        settings["approved_current_admin_snapshot"][str(LEGACY_CATALOG)]["pages_observed"]={"present":False}
    targets,snapshot=engine.load_inputs()
    plan=engine.build_plan(targets,snapshot,settings)
    return bundle,baseline,api,plan

def project_snapshot(api):
    """Project the mock state to the existing #1583 comparison vocabulary.

    Presence/absence of Settings is explicit; any unavailable values are left
    unknown. The comparator is not a general restoration executor.
    """
    rows=[]
    for rid,role in comparator.ROLES.items():
        repo=api.repos[rid];admin=api.admin[str(rid)];p=api.prot.get(rid);page=api.pages.get(rid)
        fields={}
        def known(key,value):
            fields[key]={"status":"known","value":copy.deepcopy(value),"source":"synthetic_mock_state"}
        def absent(keys):
            for key in keys:
                fields[key]={"status":"not_applicable","value":None,"source":"synthetic_mock_state"}
        for key in ("full_name","visibility","default_branch","default_branch_head","description",
                    "topics","homepage","has_pages","has_discussions","has_wiki","has_issues",
                    "has_projects","archived"):
            if key in repo:known(key,repo[key])
        known("main_protected",p is not None)
        known("private_vulnerability_reporting",admin["private_vulnerability_reporting"])
        for key,value in (("actions_enabled",admin["actions_policy"]["enabled"]),
                          ("actions_allowed",admin["actions_policy"]["allowed_actions"]),
                          ("actions_sha_pinning_required",admin["actions_policy"]["sha_pinning_required"]),
                          ("default_workflow_token_permissions",admin["workflow_permissions"]["default_workflow_permissions"])):
            known(key,value)
        protection_keys=("required_status_checks","enforce_admins","pr_review_required",
                         "required_review_count","allow_force_pushes","allow_deletions")
        if p is None:absent(protection_keys)
        else:
            checks=p.get("required_status_checks",{}).get("checks")
            if isinstance(checks,list):known("required_status_checks",[x["context"] for x in checks])
            for key in ("enforce_admins","allow_force_pushes","allow_deletions"):
                if key in p:known(key,p[key])
            reviews=p.get("required_pull_request_reviews")
            known("pr_review_required",reviews is not None)
            if isinstance(reviews,dict) and "required_approving_review_count" in reviews:
                known("required_review_count",reviews["required_approving_review_count"])
        page_keys=("pages_build_type","pages_source_branch","pages_source_path","pages_https_enforced","pages_url")
        if page is None:absent(page_keys)
        else:
            for key,value in (("pages_build_type",page.get("build_type")),
                              ("pages_source_branch",page.get("source",{}).get("branch")),
                              ("pages_source_path",page.get("source",{}).get("path")),
                              ("pages_https_enforced",page.get("https_enforced")),
                              ("pages_url",page.get("html_url"))):
                if value is not None:known(key,value)
        rows.append({"repository_id":rid,"role":role,"fields":fields})
    return {"schema":comparator.SCHEMA,"repositories":rows}

def rollback_review(bundle,baseline,api):
    """Return existing manual rollback references and name reachability only.

    No state is changed. Other repository settings may still need separate
    owner-authorized restoration; the snapshot comparison does not prove it.
    """
    comparison=comparator.compare(baseline,project_snapshot(api))
    by_line={x["line"]:x for x in bundle["existingOrderedCutoverAndRollbackSteps"]}
    exact={x["repositoryId"]:x for x in bundle["exactTargets"]}
    actual_names={api.repos[r]["full_name"]:r for r in engine.IDS}
    lines={}
    for name in ("BUILD_LINE","CATALOG_LINE"):
        rows=[r for r in exact.values() if r["line"]==name]
        legacy=next(x for x in rows if x["role"].startswith("legacy"))
        clean=next(x for x in rows if x["role"].startswith("clean"))
        old_id=legacy["repositoryId"];new_id=clean["repositoryId"]
        old_name=legacy["current"]["full_name"]
        candidate_name=clean["current"]["full_name"]
        order=[s["step"] for s in by_line[name]["rollbackSteps"]]
        references={step for d in comparison["observedDifferencesForOwnerReview"]
                    if d["repository_id"] in (old_id,new_id)
                    for step in d["existingRunbookStepRefs"]}
        # Existing BR/CR order releases the canonical name from the new ID
        # before restoring the old ID. Both alternatives remain owner decisions.
        canonical_owner=actual_names.get(old_name)
        candidate_owner=actual_names.get(candidate_name)
        release_needed=canonical_owner==new_id
        clean_restore=clean["rollback"]["identityRestoreStep"]
        legacy_restore=legacy["rollback"]["identityRestoreStep"]
        reachable=(canonical_owner in (None,old_id,new_id) and candidate_owner in (None,new_id)
                   and order.index(clean_restore)<order.index(legacy_restore))
        lines[name]={"existingOrderedRollbackSteps":order,
                     "differenceStepReferences":[s for s in order if s in references],
                     "unmappedDifferenceReferences":sorted(references-set(order)),
                     "canonicalNameReleaseNeededInFixture":release_needed,
                     "identityRestoreNameOrderReachableInFixture":reachable,
                     "ownerRestorationDecision":None}
    return {"comparison":comparison,"lines":lines,"automaticRollbackExecuted":False,
            "actualRollbackPerformed":False,"physicalRollbackVerdict":None}
