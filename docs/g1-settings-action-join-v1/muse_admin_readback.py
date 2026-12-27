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

def current_settings(row):
    """Exact supplied admin fields in existing planner schema; missing parts stay null."""
    ap=row["actionsPolicy"];pg=row["pages"]
    return {"actions_policy":{"enabled":ap["enabled"],"allowed_actions":ap["allowedActions"],"sha_pinning_required":ap["shaPinningRequired"]},
        "pages_observed":({"present":True,"build_type":pg["buildType"],"html_url":pg["htmlUrl"]} if pg["present"] else {"present":False}),
        "branch_protection_observed":None if row["mainProtected"] else {"protected":False},
        "workflow_permissions":None,"private_vulnerability_reporting":None}

def target_inputs(settings,observed,engine,targets,snapshot):
    """Use one existing fixed intent; do not convert observed settings into targets."""
    before=engine.build_plan(targets,snapshot,settings)
    candidate=copy.deepcopy(settings)
    if candidate["existing_fixed_policy"]["catalog_discussions_enabled"] is not True:
        raise ValueError("existing Catalog Discussions policy changed")
    # This goal was already explicit in #1595/#1598; the new measured false
    # confirms its delta. This is not a new decision or an execution approval.
    candidate["roles"]["clean_catalog"]["has_discussions"]={"supplied":True,"value":True}
    partial={str(rid):current_settings(row) for rid,row in observed.items()}
    if any(engine.admin_input_ok(x) for x in partial.values()):
        raise ValueError("unexpected complete administrator readback; re-review")
    # Do not set approved_current_admin_snapshot using partial/current-only data.
    after=engine.build_plan(targets,snapshot,candidate)
    resolved=sorted(set(before["unsupplied"])-set(after["unsupplied"]))
    added=sorted(set(after["unsupplied"])-set(before["unsupplied"]))
    if resolved!=["clean_catalog.has_discussions"] or added:raise ValueError("unexpected existing planner input delta")
    return after,{"before":len(before["unsupplied"]),"after":len(after["unsupplied"]),"resolved":resolved,
                  "basis":"existing #1595 fixed Catalog Discussions target, newly observed disabled",
                  "added":added,"partialCurrentAdministratorReadback":partial,
                  "approvedCompleteAdminReadback":False,"actualExecutionApproved":False}

def observed_states(row):
    def known(v):return {"status":"known","value":v,"source":SOURCE}
    def unknown():return {"status":"unknown","value":None,"source":"not_supplied_0832"}
    def na():return {"status":"not_applicable","value":None,"source":"not_applicable_current"}
    p=row["pages"];a=row["actionsPolicy"]
    out={"has_pages":known(p["present"]),"has_discussions":known(row["hasDiscussions"]),
         "private_vulnerability_reporting":unknown(),"actions_enabled":known(a["enabled"]),
         "actions_allowed":known(a["allowedActions"]),"actions_sha_pinning_required":known(a["shaPinningRequired"]),
         "default_workflow_token_permissions":unknown(),"main_protected":known(row["mainProtected"])}
    for name,key in (("pages_build_type","buildType"),("pages_url","htmlUrl"),("pages_source_branch","sourceBranch"),
                     ("pages_source_path","sourcePath"),("pages_https_enforced","httpsEnforced")):
        out[name]=known(p[key]) if p["present"] else na()
    for name in ("required_status_checks","enforce_admins","pr_review_required","required_review_count","allow_force_pushes","allow_deletions"):
        out[name]=unknown() if row["mainProtected"] else na()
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
    if kind=="protect_main":return {"protected":row["mainProtected"],"exactDependentSettings":None}
    if kind=="repo_appearance":return {"homepage":None,"hasWiki":row["hasWiki"],"hasDiscussions":row["hasDiscussions"]}
    if kind=="enable_pvr":return row["currentPvr"]
    # Exact workflow permissions, topics not included in this measurement.
    return None

def existing_missing_methods(unsupplied):
    """Explanatory projection of the existing pending labels, not new gates."""
    out={}
    for label in unsupplied:
        if label.startswith("namespace."):
            value=("destination availability not supplied","owner confirms exact destination name availability immediately before authorized Phase B")
        elif label=="existing_admin_readback":
            value=("current PVR and workflow permissions not supplied; two protected legacy branches lack exact protection detail",
                   "authorized owner supplies complete four-ID settings readback; PVR confirmed through owner settings if API cannot report it")
        elif label=="legacy_catalog.existing_pages_stop_observed":
            value=("08:32 legacy Catalog Pages observed enabled","owner confirms existing C-2 stop/readback after G1 authorization")
        else:
            value=("current observation does not establish final approved target payload",
                   "owner supplies exact existing target setting in the G1/Phase B input; confirm by readback during authorized action")
        out[label]={"reason":value[0],"existingConfirmationMethod":value[1]}
    return out
