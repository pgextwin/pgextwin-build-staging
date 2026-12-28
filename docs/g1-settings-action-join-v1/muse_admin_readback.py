"""Project Muse's supplied 08:32 administrator readback into G1 input.

Only the public-safe, name-count projection is consumed here. No secret or
variable names/values, authentication, network access or mutation methods.
"""
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECTION=HERE/"muse-0832-admin-public-projection.json"
SHA="91d5ab5a5c319b4ec331828cbdbf8d9165e4c77ff496e36eaa7a693ad0491b9d"
IDS={1405931353,1405939279,1512723678,1512723737}
KINDS=("secret","variable","environment")
SOURCE="muse_0832_supplied"
SOURCE841="muse_0841_supplied"
ADDITIONAL=HERE/"muse-0841-admin-public-projection.json"
ADDITIONAL_SHA="3a5a3185920697e291ac1d668ca36a86e38e5249e318a587447e3eb6bca58eef"
SOURCE850="muse_0850_approx_supplied"
PROTECTION=HERE/"muse-0850-protection-public-projection.json"
PROTECTION_SHA="4947678d62a4e2869ef2ae4645134c605e0a2cc9177cda53f936313fe3b2eb66"
SOURCE902="muse_0902_supplied"
NAMESPACE=HERE/"muse-0902-namespace-public-projection.json"
NAMESPACE_SHA="08de726e5343e50e9638ba0883325c40e117952d7e81e773e99f0be8d7ec93fc"

def load(path=PROJECTION):
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=SHA:raise ValueError("administrator projection changed")
    data=json.loads(body)
    if (data["schema"]!="pgextwin.muse-admin-readback-public-projection/v1"
        or data["source"]!="Muse_supplied_gh_api_readback"
        or data["independentlyRetrieved"] or data["settingsModified"]
        or data["privateNamesPublished"] or data["secretOrVariableValuesRead"]):
        raise ValueError("administrator projection scope")
    by={r["repositoryId"]:r for r in data["rows"]}
    if set(by)!=IDS or len(by)!=len(data["rows"]):raise ValueError("administrator identity scope")
    for row in by.values():
        if set(row["nameInventories"])!=set(KINDS):raise ValueError("inventory scope")
        for inv in row["nameInventories"].values():
            if (inv["names"] is not None or inv["contentScope"]!="names_only"
                or inv["observed"] is not True or inv["count"]!=inv["uniqueCount"]
                or type(inv["count"]) is not int or inv["count"]<0
                or inv["disclosure"]!=("withheld_public_staging" if inv["count"] else "empty")):
                raise ValueError("non-public or invalid name inventory")
        if row["currentPvr"]!={"status":"not_supplied","value":None}:raise ValueError("PVR not in supplied observation")
    for comp in data["nameComparisons"]:
        old=by[comp["legacyId"]];clean=by[comp["cleanId"]]
        if comp["targetNamesApproved"] is not False:raise ValueError("name target unapproved")
        for k,stats in comp["byKind"].items():
            a=old["nameInventories"][k]["count"];b=clean["nameInventories"][k]["count"]
            n=stats["sharedCount"]
            if stats["legacyCount"]!=a or stats["cleanCount"]!=b or not 0<=n<=min(a,b) or stats["legacyOnlyCount"]!=a-n or stats["cleanOnlyCount"]!=b-n:
                raise ValueError("name inventory count mismatch")
    return data,by

def merge_additional(base,path=ADDITIONAL):
    """Combine the source-attributed current observations without inventing missing values."""
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=ADDITIONAL_SHA:raise ValueError("additional readback changed")
    data=json.loads(body)
    if (data["schema"]!="pgextwin.muse-admin-additional-readback/v1"
        or data["source"]!="Muse_supplied_gh_api_readback" or data["independentlyRetrieved"]
        or data["settingsModified"] or data["secretOrVariableValuesRead"]):
        raise ValueError("additional observation scope")
    additions={r["repositoryId"]:r for r in data["rows"]}
    if set(additions)!=IDS or len(additions)!=len(data["rows"]):raise ValueError("additional observation identity scope")
    joined=copy.deepcopy(base)
    for rid,new in additions.items():
        row=joined[rid]
        if new["fullName"]!=row["fullName"] or new["visibility"]!=row["visibility"]:
            raise ValueError("repository identity changed")
        if new["branchProtection"]["protected"]!=row["mainProtected"]:
            raise ValueError("changed branch observation needs new target review")
        wp=new["workflowPermissions"]
        if (set(wp)!={"defaultWorkflowPermissions","canApprovePullRequestReviews"}
            or wp["defaultWorkflowPermissions"] not in ("read","write") or type(wp["canApprovePullRequestReviews"]) is not bool
            or type(new["privateVulnerabilityReporting"]) is not bool):
            raise ValueError("invalid additional current values")
        row["currentPvr"]={"status":"known","value":new["privateVulnerabilityReporting"]}
        row["workflowPermissions"]=wp
        row["branchProtectionLatest"]=new["branchProtection"]
        row["hasDiscussions"]=new["hasDiscussions"];row["hasWiki"]=new["hasWiki"]
        if new["hasIssues"] is not None:row["hasIssues"]=new["hasIssues"]
        row["observationSources"]={"actionsPolicy":"08:32","pages":"08:32","nameInventories":"08:32",
            "workflowPermissions":"08:41","currentPvr":"08:41","branchProtectionLatest":"08:41",
            "visibility":"08:41","hasDiscussions":"08:41","hasWiki":"08:41",
            "hasIssues":"08:41" if new["hasIssues"] is not None else "08:32",
            "defaultBranch":"08:32","hasProjects":"08:32"}
    return data,joined

def merge_protection(base,path=PROTECTION):
    """Add newly supplied exact protected-main details, preserving literal current values."""
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=PROTECTION_SHA:raise ValueError("protection readback changed")
    data=json.loads(body)
    if (data["schema"]!="pgextwin.muse-admin-protection-readback/v1"
        or data["source"]!="Muse_supplied_gh_api_readback" or data["independentlyRetrieved"]
        or data["settingsModified"] or data["secretOrVariableValuesRead"]):
        raise ValueError("protection readback scope")
    latest={r["repositoryId"]:r for r in data["rows"]}
    if set(latest)!=IDS or len(latest)!=len(data["rows"]):raise ValueError("protection readback identity scope")
    joined=copy.deepcopy(base)
    for rid,new in latest.items():
        row=joined[rid];previous=row["branchProtectionLatest"];p=new["mainProtection"]
        if (new["fullName"]!=row["fullName"] or new["visibility"]!=row["visibility"]
            or new["hasDiscussions"]!=row["hasDiscussions"] or p["protected"]!=previous["protected"]):
            raise ValueError("current identity or protection state changed")
        if p["protected"]:
            checks=p["required_status_checks"];reviews=p["required_pull_request_reviews"]
            if (checks["strict"]!=previous["strict"] or checks["contexts"]!=previous["contexts"]
                or checks["contexts"]!=[x["context"] for x in checks["checks"]]):
                raise ValueError("supplied protection context mismatch")
            row["branchProtectionLatest"]={"protected":True,"strict":checks["strict"],
                "contexts":checks["contexts"],"checkAppBindings":checks["checks"],
                "pullRequestReviewsPresent":True,"dismissStale":reviews["dismiss_stale_reviews"],
                "exactApprovingReviewCount":reviews["required_approving_review_count"],
                "enforceAdmins":p["enforce_admins"],"allowForcePushes":p["allow_force_pushes"],
                "allowDeletions":p["allow_deletions"],"fullProtection":p}
        else:
            if p!={"protected":False,"httpStatus":404}:raise ValueError("unprotected observation mismatch")
            row["branchProtectionLatest"]=p
        row["observationSources"]["branchProtectionLatest"]="08:50 approximate"
        row["observationSources"]["visibility"]="08:50 approximate"
        row["observationSources"]["hasDiscussions"]="08:50 approximate"
    return data,joined

def merge_namespace(base,path=NAMESPACE):
    """Join owner's time-scoped name availability and repeated current settings."""
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=NAMESPACE_SHA:raise ValueError("namespace readback changed")
    data=json.loads(body)
    if (data["schema"]!="pgextwin.muse-admin-namespace-readback/v1"
        or data["source"]!="Muse_supplied_gh_api_readback" or data["independentlyRetrieved"]
        or data["settingsModified"] or data["secretOrVariableValuesRead"]):
        raise ValueError("namespace readback scope")
    rows={r["repositoryId"]:r for r in data["rows"]}
    if set(rows)!=IDS or len(rows)!=len(data["rows"]):raise ValueError("namespace current identity scope")
    destinations={r["fullName"]:r for r in data["namespaceObservations"]}
    if set(destinations)!={"pgextwin/build-dev","pgextwin/catalog-dev"} or len(destinations)!=len(data["namespaceObservations"]):
        raise ValueError("destination scope")
    # Use the owner's explicit available-at-observation statement, not a
    # general inference that HTTP 404 always means an available name.
    for name,r in destinations.items():
        if r!={"fullName":name,"httpStatus":404,"present":False,"availableAtObservation":True}:
            raise ValueError("owner availability statement not supplied")
    joined=copy.deepcopy(base)
    for rid,new in rows.items():
        row=joined[rid]
        if new["fullName"]!=row["fullName"]:raise ValueError("repository identity changed")
        if new["actionsPolicy"]!=row["actionsPolicy"] or new["workflowPermissions"]!=row["workflowPermissions"]:
            raise ValueError("current policy drift requires fresh review")
        row["actionsPolicy"]=new["actionsPolicy"];row["workflowPermissions"]=new["workflowPermissions"]
        row["observationSources"]["actionsPolicy"]="09:02"
        row["observationSources"]["workflowPermissions"]="09:02"
        if new["pages"] is not None:
            if new["pages"]!=row["pages"]:raise ValueError("current Pages drift requires fresh review")
            row["pages"]=new["pages"];row["observationSources"]["pages"]="09:02"
    return data,joined,{name:r["availableAtObservation"] for name,r in destinations.items()}

def current_settings(row):
    """Exact supplied admin fields in existing planner schema; missing parts stay null."""
    ap=row["actionsPolicy"];pg=row["pages"];bp=row["branchProtectionLatest"]
    protected=({"protected":True,"strict":bp["strict"],"checks":bp["checkAppBindings"],
       "enforce_admins":bp["enforceAdmins"],"required_approving_review_count":bp["exactApprovingReviewCount"],
       "allow_force_pushes":bp["allowForcePushes"],"allow_deletions":bp["allowDeletions"]}
       if bp["protected"] else {"protected":False})
    return {"actions_policy":{"enabled":ap["enabled"],"allowed_actions":ap["allowedActions"],"sha_pinning_required":ap["shaPinningRequired"]},
        "pages_observed":({"present":True,"build_type":pg["buildType"],"html_url":pg["htmlUrl"]} if pg["present"] else {"present":False}),
        "branch_protection_observed":protected,
        "workflow_permissions":{"default_workflow_permissions":row["workflowPermissions"]["defaultWorkflowPermissions"],"can_approve_pull_request_reviews":row["workflowPermissions"]["canApprovePullRequestReviews"]},
        "private_vulnerability_reporting":row["currentPvr"]["value"]}

def target_inputs(settings,observed,namespace,engine,targets,snapshot):
    """Supply the two existing destination inputs from the time-scoped owner readback."""
    original=engine.build_plan(targets,snapshot,settings)
    candidate=copy.deepcopy(settings)
    if candidate["existing_fixed_policy"]["catalog_discussions_enabled"] is not True:
        raise ValueError("existing Catalog Discussions policy changed")
    candidate["roles"]["clean_catalog"]["has_discussions"]={"supplied":True,"value":True}
    previous_goal_only=engine.build_plan(targets,snapshot,candidate)
    prior_resolved=sorted(set(original["unsupplied"])-set(previous_goal_only["unsupplied"]))
    if prior_resolved!=["clean_catalog.has_discussions"]:raise ValueError("existing #1617 delta changed")
    current={str(rid):current_settings(row) for rid,row in observed.items()}
    complete={rid:row for rid,row in current.items() if engine.admin_input_ok(row)}
    if set(complete)!=set(map(str,IDS)):raise ValueError("exact current admin readback remains incomplete")
    previous={rid:complete[rid] for rid in ("1512723678","1512723737")}
    candidate["approved_current_admin_snapshot"]=previous
    before1620=engine.build_plan(targets,snapshot,candidate)
    candidate["approved_current_admin_snapshot"]=complete
    before=engine.build_plan(targets,snapshot,candidate)
    prior1620=sorted(set(before1620["unsupplied"])-set(before["unsupplied"]))
    if prior1620!=["existing_admin_readback"]:raise ValueError("existing #1620 delta changed")
    if namespace!={"pgextwin/build-dev":True,"pgextwin/catalog-dev":True}:raise ValueError("owner availability input missing")
    candidate["destination_name_availability"]=namespace
    after=engine.build_plan(targets,snapshot,candidate)
    resolved=sorted(set(before["unsupplied"])-set(after["unsupplied"]))
    added=sorted(set(after["unsupplied"])-set(before["unsupplied"]))
    if resolved!=["namespace.pgextwin/build-dev","namespace.pgextwin/catalog-dev"] or added:
        raise ValueError("unexpected existing planner input delta")
    if after["existing_admin_observation"]!=complete or after["settings_ready"] or after["g1_owner_selection"] is not None or after["phase_b_execution_approval"] is not None:
        raise ValueError("current readback is not authorization")
    return after,{"before":len(before["unsupplied"]),"after":len(after["unsupplied"]),"resolved":resolved,
                  "previousResolved1617":prior_resolved,"previousResolved1620":prior1620,"added":added,
                  "basis":"Muse explicitly confirmed two destination names available at 09:02; existing execution-time preflight rechecks remain unchanged",
                  "partialCurrentAdministratorReadback":current,"completeCurrentAdminRepositoryIds":sorted(map(int,complete)),
                  "completeCurrentAdminRowsBefore":len(complete),"completeCurrentAdminRowsAfter":len(complete),
                  "namespaceAvailableAtObservation":namespace,"namespaceAvailableBeforeCount":0,"namespaceAvailableAfterCount":2,
                  "namespaceExecutionTimeRecheck":"existing Phase B preflight unchanged",
                  "approvedCompleteAdminReadback":True,"actualExecutionApproved":False}

def observed_states(row):
    def known(v):return {"status":"known","value":v,"source":SOURCE}
    def known841(v):return {"status":"known","value":v,"source":SOURCE841}
    def known850(v):return {"status":"known","value":v,"source":SOURCE850}
    def known902(v):return {"status":"known","value":v,"source":SOURCE902}
    def unknown():return {"status":"unknown","value":None,"source":"not_supplied_0841"}
    def na():return {"status":"not_applicable","value":None,"source":"not_applicable_current"}
    p=row["pages"];a=row["actionsPolicy"]
    page_known=known902 if row["observationSources"]["pages"]=="09:02" else known
    out={"has_pages":page_known(p["present"]),"has_discussions":known850(row["hasDiscussions"]),
         "private_vulnerability_reporting":known841(row["currentPvr"]["value"]),"actions_enabled":known902(a["enabled"]),
         "actions_allowed":known902(a["allowedActions"]),"actions_sha_pinning_required":known902(a["shaPinningRequired"]),
         "default_workflow_token_permissions":known902(row["workflowPermissions"]["defaultWorkflowPermissions"]),"main_protected":known850(row["mainProtected"])}
    for name,key in (("pages_build_type","buildType"),("pages_url","htmlUrl"),("pages_source_branch","sourceBranch"),
                     ("pages_source_path","sourcePath"),("pages_https_enforced","httpsEnforced")):
        out[name]=page_known(p[key]) if p["present"] else na()
    bp=row["branchProtectionLatest"]
    if bp["protected"]:
        for name,key in (("required_status_checks","contexts"),("enforce_admins","enforceAdmins"),
                         ("pr_review_required","pullRequestReviewsPresent"),("required_review_count","exactApprovingReviewCount"),
                         ("allow_force_pushes","allowForcePushes"),("allow_deletions","allowDeletions")):
            out[name]=known850(bp[key])
    else:
        for name in ("required_status_checks","enforce_admins","pr_review_required","required_review_count","allow_force_pushes","allow_deletions"):
            out[name]=na()
    return out

def recompare(goal_rows,row,snapshot,comparator):
    """Reproject the current observation through the existing #1583 comparator."""
    rid=row["repositoryId"];current=observed_states(row)
    base=copy.deepcopy(snapshot);seen=copy.deepcopy(snapshot)
    ref={r["field"]:r for r in goal_rows}
    b=next(r for r in base["repositories"] if r["repository_id"]==rid)
    s=next(r for r in seen["repositories"] if r["repository_id"]==rid)
    for field,r in ref.items():
        b["fields"][field]=r["baseline"]
        s["fields"][field]=current[field]
    result=comparator.compare(base,seen)
    rows=next(r["fieldComparisons"] for r in result["repositories"] if r["repository_id"]==rid)
    return [{**r,"existingPhaseBStepRef":ref[r["field"]]["existingPhaseBStepRef"]} for r in rows if r["field"] in ref]

def action_observation(kind,row):
    if kind=="rename_visibility":return {k:row[k] for k in ("fullName","visibility")}
    if kind=="actions_policy":return row["actionsPolicy"]
    if kind in ("pages_create","require_pages_stopped"):return row["pages"]
    if kind=="workflow_permissions":return row["workflowPermissions"]
    if kind=="protect_main":return {"protected":row["mainProtected"],"observedDependentSettings":row["branchProtectionLatest"] if row["mainProtected"] else None}
    if kind=="repo_appearance":return {"homepage":None,"hasWiki":row["hasWiki"],"hasDiscussions":row["hasDiscussions"]}
    if kind=="enable_pvr":return row["currentPvr"]
    # Topics are not included in the latest measurement.
    return None

def existing_missing_methods(unsupplied):
    """Explanatory projection of the existing pending labels, not new gates."""
    out={}
    for label in unsupplied:
        if label.startswith("namespace."):
            value=("destination availability not supplied","owner confirms exact destination name availability immediately before authorized Phase B")
        elif label=="existing_admin_readback":
            value=("latest workflow permissions and PVR supplied for four IDs; two legacy protected branches still lack exact review count, check app bindings, enforce-admins, force/deletion restrictions",
                   "authorized owner supplies remaining exact protected-main settings under existing readback; do not copy historic observations or infer null app bindings")
        elif label=="legacy_catalog.existing_pages_stop_observed":
            value=("08:32 legacy Catalog Pages observed enabled","owner confirms existing C-2 stop/readback after G1 authorization")
        else:
            value=("current observation does not establish final approved target payload",
                   "owner supplies exact existing target setting in the G1/Phase B input; confirm by readback during authorized action")
        out[label]={"reason":value[0],"existingConfirmationMethod":value[1]}
    return out
