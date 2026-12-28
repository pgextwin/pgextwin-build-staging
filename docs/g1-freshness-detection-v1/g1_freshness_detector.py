"""Read-only #1631 G1 freshness diagnostic. No credentials or admin endpoints.

Public GitHub GET is restricted to four fixed repository IDs and main branches.
Muse may provide the *current* normalized admin observation as a local JSON
input. Missing observations stay unknown. Diagnostic status is not G1 approval
and does not alter existing Phase B gates.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BOUND=ROOT/"docs/g1-settings-action-join-v1/g1-settings-action-input.json"
META=ROOT/"docs/g1-settings-action-join-v1/owner-batch-current-public-observations.json"
CMP=ROOT/"docs/phase-b-readonly-rollback-snapshot-comparator-v1/rollback_snapshot_diff.py"
ENGINE=ROOT/"docs/phase-b-execution-input-code-v1/phase_b_execution_input.py"
BOUND_SHA="dc664768d2bac3b1cfacebdfcb73563f97c77785c6bb181111a6a13dd037ae8a"
META_SHA="9cfa67f2177e71747fd2cd9cf9277843e2e618c84e48f3847dc69b45fa042cf8"
CMP_SHA="f7222447b1ebea7f99f0b49084c1bdf5ccbdf0f8bb3d0bb141eff4500a56f3dc"
ENGINE_SHA="e122a54d1ab30dbb471ce16d705a1ba78240c2446d4a9e6201d5cfaa44c9f0a3"
NAMES={1405931353:"pgextwin/build",1512723678:"pgextwin/build-clean-candidate",
       1405939279:"pgextwin/catalog",1512723737:"pgextwin/catalog-clean-candidate"}
PATHS={f"/repositories/{rid}" for rid in NAMES}|{f"/repos/{name}/branches/main" for name in NAMES.values()}
PUBLIC_KEYS=("id","full_name","visibility","default_branch","archived","has_pages","description","topics","homepage",
             "has_wiki","has_discussions","has_issues","has_projects")
PUBLIC_BOOLEANS={"archived","has_pages","has_wiki","has_discussions","has_issues","has_projects","main_protected"}
PUBLIC_SCHEMA="pgextwin.g1-freshness-public-readback/v1"
ADMIN_SCHEMA="pgextwin.g1-freshness-admin-readback/v1"
MISSING=object()

def bound_file(path,sha):
    b=path.read_bytes()
    if hashlib.sha256(b).hexdigest()!=sha:raise ValueError("bound bytes changed")
    return b

def module(name,path,sha):
    bound_file(path,sha)
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def known(v,source):return {"status":"known","value":v,"source":source}
def unknown(source):return {"status":"unknown","value":None,"source":source}

def load_bound(bound_path=BOUND,meta_path=META):
    b=json.loads(bound_file(bound_path,BOUND_SHA));meta=json.loads(bound_file(meta_path,META_SHA))
    exact=b["ownerBatchDirectInput"]
    if exact["sourceCurrentPublicObservationSha256"]!=META_SHA:raise ValueError("public source binding mismatch")
    public={x["id"]:x for x in meta["repositories"]}
    latest={x["repositoryId"]:x["latestAdminReadback"] for line in b["lines"] for x in line["targets"]}
    targets={x["repositoryId"]:x for x in exact["exactTargets"]}
    if set(targets)!=set(NAMES) or set(public)!=set(NAMES) or set(latest)!=set(NAMES):raise ValueError("bound scope mismatch")
    expected={}
    for rid,t in targets.items():
        p=public[rid];r=t["rollback"];x=t["current"];m=p["mainBranchObservation"];admin=r["exactCurrentAdminReadback"]
        if (x["full_name"]!=NAMES[rid] or x["repository_id"]!=rid or p["fullName"]!=NAMES[rid]
            or p["defaultBranch"]!="main" or m["mainHead"]!=x["default_branch_head"] or p["visibility"]!=x["visibility"]):
            raise ValueError("bound identity inconsistent")
        fields={k:copy.deepcopy(v) for k,v in r["baselinePublicSettings1583"].items()}
        for k,v in {"visibility":x["visibility"],"default_branch":p["defaultBranch"],
                    "default_branch_head":x["default_branch_head"],"archived":p["archived"],
                    "main_protected":m["protected"],"has_pages":admin["pages_observed"]["present"],
                    "has_issues":latest[rid]["hasIssues"],"has_projects":latest[rid]["hasProjects"]}.items():
            fields[k]=known(v,"bound_1631")
        full_pages={k:v for k,v in r["fullCurrentPages"].items() if k!="httpStatus"}
        full_protection={k:v for k,v in r["fullCurrentBranchProtection"].items() if k!="httpStatus"}
        expected[rid]={"role":t["role"],"fields":fields,"admin":{"exactCurrentAdminReadback":admin,
                            "fullCurrentBranchProtection":full_protection,"fullCurrentPages":full_pages}}
    return expected

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def public_get(path):
    if path not in PATHS:raise ValueError("public path outside exact scope")
    req=urllib.request.Request("https://api.github.com"+path,method="GET",
            headers={"Accept":"application/vnd.github+json","User-Agent":"pgextwin-g1-readonly-freshness"})
    # No token, credential lookup, admin endpoint, redirect or mutation method.
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=15) as r:
            raw=json.loads(r.read(1000000))
            return r.status,raw,r.headers.get("Date")
    except urllib.error.HTTPError as e:return e.code,None,None
    except (OSError,ValueError,urllib.error.URLError):return None,None,None

def collect_public(get=public_get):
    rows=[]
    for rid,name in NAMES.items():
        status,raw,date=get(f"/repositories/{rid}")
        if status==200 and isinstance(raw,dict):
            repo={k:raw[k] for k in PUBLIC_KEYS if k in raw}
        else:repo={}
        branch={};bs=None;bd=None
        if repo.get("id")==rid and repo.get("full_name")==name:
            bs,braw,bd=get(f"/repos/{name}/branches/main")
            if bs==200 and isinstance(braw,dict):
                if "name" in braw:branch["name"]=braw["name"]
                if "protected" in braw:branch["protected"]=braw["protected"]
                if isinstance(braw.get("commit"),dict) and "sha" in braw["commit"]:branch["mainHead"]=braw["commit"]["sha"]
        rows.append({"boundRepositoryId":rid,"repoHttpStatus":status,"repoHttpDate":date,"repo":repo,
                     "branchHttpStatus":bs,"branchHttpDate":bd,"branch":branch})
    return {"schema":PUBLIC_SCHEMA,"source":"GitHub_public_GET","repositories":rows}

def index_input(data,schema,key):
    if not isinstance(data,dict) or data.get("schema")!=schema:raise ValueError("readback schema")
    rows=data.get("repositories")
    if not isinstance(rows,list):raise ValueError("readback rows")
    result={}
    for r in rows:
        rid=r.get(key)
        if type(rid) is not int or rid not in NAMES or rid in result:raise ValueError("readback scope")
        result[rid]=r
    return result

def normalized_public_value(field,value):
    if value is MISSING:return MISSING
    if isinstance(value,str) and ("\n" in value or len(value)>1000):return MISSING
    if field in PUBLIC_BOOLEANS:return value if type(value) is bool else MISSING
    if field in ("description","homepage"):return value if value is None or isinstance(value,str) else MISSING
    if field=="topics":
        return value if isinstance(value,list) and all(isinstance(x,str) and x and "\n" not in x and len(x)<=200 for x in value) and len(set(value))==len(value) else MISSING
    if field=="default_branch_head":return value if isinstance(value,str) and re.fullmatch("[0-9a-f]{40}",value) else MISSING
    if field=="visibility":return value if value in ("public","private","internal") else MISSING
    return value if isinstance(value,str) and value else MISSING

def diff_row(field,bound,current,kind):
    status="not_supplied" if current is MISSING else "match" if type(bound) is type(current) and bound==current else "drift"
    return {"field":field,"boundValue":bound,"currentValue":None if current is MISSING else current,
            "comparison":status,"sourceKind":kind}

def merge_shape(left,right):
    # Union of already bound shapes permits an observed protection/Pages state
    # to become active, without accepting arbitrary fields or values.
    if isinstance(left,dict) and isinstance(right,dict):
        return {k:merge_shape(left[k],right[k]) if k in left and k in right else left[k] if k in left else right[k] for k in set(left)|set(right)}
    return right if left is None else left

def strict_subset_shape(expected,actual):
    # Unexpected keys are not echoed or accepted. The input is only the
    # documented public-safe normalized projection supplied by Muse.
    if not isinstance(actual,dict) or set(actual)-set(expected):raise ValueError("unexpected admin readback fields")
    for k,v in actual.items():
        want=expected[k]
        if isinstance(want,dict):strict_subset_shape(want,v)
        elif isinstance(want,list):
            if not isinstance(v,list):raise ValueError("invalid admin list")
            if want and isinstance(want[0],dict):
                for x in v:strict_subset_shape(want[0],x)
            elif any(not isinstance(x,str) or not x or len(x)>200 or "\n" in x for x in v):
                raise ValueError("invalid admin list values")
        elif k in ("html_url","htmlUrl") and v is not None:
            if not isinstance(v,str) or not re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?/[A-Za-z0-9_./%~-]*",v):
                raise ValueError("invalid public Pages URL")
        elif k=="allowed_actions" and v not in ("all","local_only","selected"):raise ValueError("invalid Actions policy")
        elif k=="default_workflow_permissions" and v not in ("read","write"):raise ValueError("invalid workflow permission")
        elif isinstance(want,bool) and not (type(v) is bool or k=="httpsEnforced" and v is None):raise ValueError("invalid admin boolean")
        elif type(want) is int and not (type(v) is int or k=="app_id" and v is None):raise ValueError("invalid admin integer")
        elif v is not None and (not isinstance(v,(str,bool,int)) or isinstance(v,str) and ("\n" in v or len(v)>200)):
            raise ValueError("invalid admin scalar")

def flatten_compare(prefix,want,got,kind):
    if isinstance(want,dict):
        data=got if isinstance(got,dict) else {}
        return [row for k,v in want.items() for row in flatten_compare(prefix+"."+k,v,data.get(k,MISSING),kind)]
    if got is not MISSING and (isinstance(got,dict) or (isinstance(got,list) and not isinstance(want,list))):
        raise ValueError("unexpected admin value shape")
    return [diff_row(prefix,want,got,kind)]

def compare(expected,public,admin=None):
    cmp=module("existing_rollback_comparator",CMP,CMP_SHA)
    engine=module("existing_phase_b_planner",ENGINE,ENGINE_SHA)
    public_rows=index_input(public,PUBLIC_SCHEMA,"boundRepositoryId")
    admin_rows={} if admin is None else index_input(admin,ADMIN_SCHEMA,"repositoryId")
    admin_time=None if admin is None else admin.get("observedAtJst")
    if admin is not None and admin.get("source")!="Muse_supplied_current_admin_readback":raise ValueError("admin source scope")
    admin_available=isinstance(admin_time,str) and bool(admin_time) and "\n" not in admin_time
    before={"schema":cmp.SCHEMA,"repositories":[]};after={"schema":cmp.SCHEMA,"repositories":[]}
    side={}
    for rid,name in NAMES.items():
        e=expected[rid];p=public_rows.get(rid,{});repo=p.get("repo",{}) if p.get("repoHttpStatus")==200 else {}
        branch=p.get("branch",{}) if p.get("branchHttpStatus")==200 else {}
        # Check identity separately: an unexpected public name must be reported
        # rather than forced through the historical comparator's name allowlist.
        actual_id=repo.get("id",MISSING);actual_name=repo.get("full_name",MISSING)
        if type(actual_id) is not int:actual_id=MISSING
        if not isinstance(actual_name,str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",actual_name):actual_name=MISSING
        side[rid]=[diff_row("repository_id",rid,actual_id,"public"),
                   diff_row("full_name",name,actual_name,"public")]
        current={}
        for field in e["fields"]:
            v=MISSING
            if actual_id==rid:
                if field=="default_branch_head" and branch.get("name")=="main":v=branch.get("mainHead",MISSING)
                elif field=="main_protected" and branch.get("name")=="main":v=branch.get("protected",MISSING)
                elif field not in ("default_branch_head","main_protected"):v=repo.get(field,MISSING)
            v=normalized_public_value(field,v)
            if v is not MISSING:current[field]=known(v,"current_public_readback")
        before["repositories"].append({"repository_id":rid,"role":e["role"],"fields":e["fields"]})
        after["repositories"].append({"repository_id":rid,"role":e["role"],"fields":current})
    compared=cmp.compare(before,after)
    # Only the shapes already present in the bound four IDs, plus the existing
    # planner's conditional selected-actions projection, may be input.
    allowed_admin={}
    for e in expected.values():allowed_admin=merge_shape(allowed_admin,e["admin"])
    allowed_admin["exactCurrentAdminReadback"]["selected_actions"]={"github_owned_allowed":False,"verified_allowed":False,"patterns_allowed":[]}
    results=[]
    for r in compared["repositories"]:
        rid=r["repository_id"];e=expected[rid];rows=side[rid]
        for f in r["fieldComparisons"]:
            if f["field"] not in e["fields"]:continue
            code=f["comparison"]
            rows.append({"field":f["field"],"boundValue":f["baseline"]["value"],"currentValue":f["observed"]["value"],
                         "comparison":"match" if code=="match" else "drift" if code=="different" else "not_supplied",
                         "sourceKind":"public","existingRollbackStepRefs":f["existingRunbookStepRefs"]})
        supplied=admin_rows.get(rid,{})
        if set(supplied)-{"repositoryId",*e["admin"]}:raise ValueError("unexpected admin readback fields")
        payload={k:v for k,v in supplied.items() if k!="repositoryId"}
        # The supplied full protection/Pages may retain the HTTP status field;
        # it is a transport observation, not a setting. Never compare it as one.
        for key in ("fullCurrentBranchProtection","fullCurrentPages"):
            if isinstance(payload.get(key),dict):
                payload[key]={k:v for k,v in payload[key].items() if k!="httpStatus"}
        strict_subset_shape(allowed_admin,payload)
        for key,want in e["admin"].items():
            got=payload.get(key,MISSING) if admin_available else MISSING
            rows.extend(flatten_compare(key,want,got,"owner_current_admin"))
        if not engine.admin_input_ok(e["admin"]["exactCurrentAdminReadback"]):raise ValueError("bound admin projection invalid")
        complete=admin_available and engine.admin_input_ok(payload.get("exactCurrentAdminReadback"))
        if not complete and all(x["comparison"]=="match" for x in rows if x["sourceKind"]=="owner_current_admin"):
            # The existing schema requires a genuine complete current observation.
            rows.append(diff_row("exactCurrentAdminReadback.schemaComplete",True,MISSING,"owner_current_admin"))
        public_only=[x for x in rows if x["sourceKind"]=="public"]
        results.append({"repositoryId":rid,"boundFullName":NAMES[rid],
            "repoHttpStatus":public_rows.get(rid,{}).get("repoHttpStatus"),"repoHttpDate":public_rows.get(rid,{}).get("repoHttpDate"),
            "branchHttpStatus":public_rows.get(rid,{}).get("branchHttpStatus"),"branchHttpDate":public_rows.get(rid,{}).get("branchHttpDate"),
            "currentAdminSchemaComplete":complete,"publicAllMatch":all(x["comparison"]=="match" for x in public_only),
            "allBoundValuesMatch":all(x["comparison"]=="match" for x in rows),"fields":rows})
    all_rows=[x for r in results for x in r["fields"]]
    counts={k:sum(x["comparison"]==k for x in all_rows) for k in ("match","drift","not_supplied")}
    status="DRIFT" if counts["drift"] else "INCOMPLETE" if counts["not_supplied"] else "MATCH"
    return {"schema":"pgextwin.g1-freshness-diagnostic/v1","sourcePR":1631,"boundSha256":BOUND_SHA,
            "implementedRepositoryCount":len(results),"publicMatchRepositories":sum(r["publicAllMatch"] for r in results),
            "fullMatchRepositories":sum(r["allBoundValuesMatch"] for r in results),
            "currentAdminObservedAtJst":admin_time if admin_available else None,"fieldCounts":counts,
            "status":status,"exitCode":1 if status=="DRIFT" else 2 if status=="INCOMPLETE" else 0,
            "repositories":results,"actualSettingChanges":0,"secretOrCredentialAccess":False,
            "g1OrPhaseBApprovalGranted":False,"independentDiagnosticOnly":True}

def admin_template(expected):
    def paths(prefix,value):
        return [item for k,v in value.items() for item in paths(prefix+"."+k if prefix else k,v)] if isinstance(value,dict) else [prefix]
    return {"schema":ADMIN_SCHEMA,"source":"Muse_supplied_current_admin_readback","observedAtJst":None,
            "repositories":[{"repositoryId":rid,"exactCurrentAdminReadback":{},"fullCurrentBranchProtection":{},
                             "fullCurrentPages":{}} for rid in expected],
            "boundFieldPathsByRepository":{str(rid):paths("",e["admin"]) for rid,e in expected.items()},
            "scope":"Supply only the existing public-safe normalized current observation shapes; omitted fields are not supplied. Never add names or secret values."}

def main(argv=None):
    p=argparse.ArgumentParser(description="Independent read-only G1 freshness diagnostic.")
    p.add_argument("--bound",type=Path,default=BOUND);p.add_argument("--bound-public-metadata",type=Path,default=META)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--live-public",action="store_true");g.add_argument("--public-readback",type=Path)
    g.add_argument("--admin-template",action="store_true")
    p.add_argument("--admin-readback",type=Path)
    args=p.parse_args(argv)
    try:
        expected=load_bound(args.bound,args.bound_public_metadata)
        if args.admin_template:
            print(json.dumps(admin_template(expected),indent=2));return 0
        public=collect_public() if args.live_public else json.loads(args.public_readback.read_text(encoding="utf-8"))
        admin=json.loads(args.admin_readback.read_text(encoding="utf-8")) if args.admin_readback else None
        result=compare(expected,public,admin);print(json.dumps(result,ensure_ascii=False,indent=2));return result["exitCode"]
    except (OSError,ValueError,KeyError,TypeError):
        print(json.dumps({"schema":"pgextwin.g1-freshness-diagnostic/v1","status":"INVALID_INPUT","exitCode":2,
                          "actualSettingChanges":0,"g1OrPhaseBApprovalGranted":False}))
        return 2

if __name__=="__main__":raise SystemExit(main())
