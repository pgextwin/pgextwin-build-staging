"""Restricted GitHub adapter for a separately authorized Phase B apply.
No production requests are made by importing or constructing the adapter.
No repository deletion, Pages deletion, or archive mutation endpoint is implemented.
"""
import json
import copy
import urllib.request
import urllib.error
from urllib.parse import quote

IDS={1405931353,1512723678,1405939279,1512723737}
ALLOWED_NAMES={"pgextwin/build","pgextwin/build-dev","pgextwin/build-clean-candidate",
               "pgextwin/catalog","pgextwin/catalog-dev","pgextwin/catalog-clean-candidate"}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

class GitHubAdapter:
    def __init__(self, credential, request_fixture=None):
        if not isinstance(credential,str) or not credential:
            raise ValueError("authorized credential absent")
        self._credential=credential
        self._fixture=request_fixture
        self._opener=urllib.request.build_opener(NoRedirect())
        self._authorized=False
        self._plan=None
        self._cursor=0
        self._awaiting_verify=False

    def _request(self,method,path,payload=None,allow404=False):
        if not path.startswith("/repos/pgextwin/") and not path.startswith("/repositories/"):
            raise PermissionError("GitHub path outside the exact scope")
        if method not in {"GET","PATCH","PUT","POST"}:
            raise PermissionError("method not allowed")
        if method!="GET" and (not self._authorized or not path.startswith("/repos/pgextwin/")):raise PermissionError("read-only adapter")
        if self._fixture is not None:
            return self._fixture(method,path,payload,allow404)
        data=json.dumps(payload).encode("utf-8") if payload is not None else None
        req=urllib.request.Request("https://api.github.com"+path,data=data,method=method,
            headers={"Authorization":"Bearer "+self._credential,"Accept":"application/vnd.github+json",
                     "X-GitHub-Api-Version":"2026-03-10","Content-Type":"application/json","User-Agent":"pgextwin-phase-b-confirmed"})
        try:
            with self._opener.open(req,timeout=30) as r:
                body=r.read()
                return json.loads(body.decode("utf-8")) if body else {}
        except urllib.error.HTTPError as e:
            if allow404 and e.code==404:return None
            # Never return API bodies, credentials, or request payloads on error.
            raise RuntimeError("GitHub request failed") from None
        except Exception:
            raise RuntimeError("GitHub request failed") from None

    def _repo(self,rid,archive=False):
        if type(rid) is not int or (not archive and rid not in IDS):raise PermissionError("repo identity outside scope")
        r=self._request("GET","/repositories/"+str(rid))
        if r.get("id")!=rid:raise RuntimeError("repository identity mismatch")
        if not archive and r.get("full_name") not in ALLOWED_NAMES:raise RuntimeError("repository name mismatch")
        return r

    def _path(self,rid):
        name=self._repo(rid)["full_name"]
        return "/repos/"+name

    def _main(self,base):
        return self._request("GET",base+"/branches/main")

    def _admin_projection(self,base,repo,branch):
        action=self._request("GET",base+"/actions/permissions")
        workflow=self._request("GET",base+"/actions/permissions/workflow")
        pvr=self._request("GET",base+"/private-vulnerability-reporting")
        protection=self._request("GET",base+"/branches/main/protection",allow404=True)
        pages=self._request("GET",base+"/pages",allow404=True)
        if action is None or workflow is None or pvr is None:raise RuntimeError("administrator readback unavailable")
        if branch.get("protected") and protection is None:raise RuntimeError("protection readback unavailable")
        if repo.get("has_pages") and pages is None:raise RuntimeError("Pages readback unavailable")
        def bit(obj,key):
            v=obj.get(key)
            return v.get("enabled") if isinstance(v,dict) else v
        if protection is not None:
            rs=protection.get("required_status_checks") or {}
            pr=protection.get("required_pull_request_reviews") or {}
            protection_info={"protected":True,"strict":rs.get("strict"),
              "checks":[{"context":x.get("context"),"app_id":x.get("app_id")} for x in rs.get("checks",[])],
              "enforce_admins":bit(protection,"enforce_admins"),
              "required_approving_review_count":pr.get("required_approving_review_count"),
              "allow_force_pushes":bit(protection,"allow_force_pushes"),"allow_deletions":bit(protection,"allow_deletions")}
            if (type(protection_info["strict"]) is not bool or not protection_info["checks"]
                or any(not isinstance(x["context"],str) for x in protection_info["checks"])
                or type(protection_info["enforce_admins"]) is not bool
                or type(protection_info["required_approving_review_count"]) is not int
                or type(protection_info["allow_force_pushes"]) is not bool
                or type(protection_info["allow_deletions"]) is not bool):
                raise RuntimeError("protection readback partial")
        else:protection_info={"protected":False}
        if pages is not None and (not pages.get("build_type") or not pages.get("html_url")):
            raise RuntimeError("Pages readback partial")
        projection={
            "actions_policy":{k:action.get(k) for k in ("enabled","allowed_actions","sha_pinning_required")},
            "workflow_permissions":{k:workflow.get(k) for k in ("default_workflow_permissions","can_approve_pull_request_reviews")},
            "private_vulnerability_reporting":pvr.get("enabled"),
            "branch_protection_observed":protection_info,
            "pages_observed":{"present":pages is not None,"build_type":pages.get("build_type"),"html_url":pages.get("html_url")} if pages is not None else {"present":False}
        }
        if any(x is None for x in projection["actions_policy"].values()) or any(x is None for x in projection["workflow_permissions"].values()) or projection["private_vulnerability_reporting"] is None:
            raise RuntimeError("administrator readback partial")
        if projection["actions_policy"]["allowed_actions"]=="selected":
            selected=self._request("GET",base+"/actions/permissions/selected-actions")
            projection["selected_actions"]={k:selected.get(k) for k in ("github_owned_allowed","verified_allowed","patterns_allowed")}
            if any(v is None for v in projection["selected_actions"].values()):raise RuntimeError("selected actions readback partial")
        return projection

    def lock(self):
        self._authorized=False
        self._awaiting_verify=False

    def preflight(self,plan,apply=False,approval=None,token=None):
        """All writes still locked. Re-read identities, current approved admin values and archived metadata."""
        self._authorized=False
        from phase_b_execution_input import validate_apply
        validate_apply(plan,apply,approval,token)
        self._plan=copy.deepcopy(plan)
        self._cursor=0
        self._awaiting_verify=False
        for sid,expected in plan["expected_before"].items():
            rid=int(sid);r=self._repo(rid);base="/repos/"+r["full_name"];branch=self._main(base)
            observed={"repository_id":rid,"full_name":r.get("full_name"),"visibility":r.get("visibility"),
                      "default_branch_head":branch.get("commit",{}).get("sha")}
            if observed!=expected:raise RuntimeError("preflight identity drift")
            admin=self._admin_projection(base,r,branch)
            if admin!=plan["existing_admin_observation"][sid]:raise RuntimeError("preflight administrator drift")
            # Catalog legacy Pages stop must be separately approved/performed; the existing C-2 rule
            # is not simulated as deletion by this script. Refuse before any mutation if still active.
            if rid==1405939279 and r.get("has_pages") is not False:raise RuntimeError("existing legacy Pages stop not observed")
        for row in plan["archive_expectations"]:
            r=self._repo(row["id"],archive=True)
            if any(r.get(k)!=row[k] for k in ("id","full_name","visibility","archived")):raise RuntimeError("archive readback drift")
        for name in ("pgextwin/build-dev","pgextwin/catalog-dev"):
            if self._request("GET","/repos/"+name,allow404=True) is not None:raise RuntimeError("destination occupied")
        self._authorized=True

    def perform(self,a):
        if (not self._authorized or self._awaiting_verify or self._cursor>=len(self._plan["steps"])
            or a!=self._plan["steps"][self._cursor]):raise PermissionError("preflight/order not satisfied")
        self._awaiting_verify=True
        rid=a["repository_id"];base=self._path(rid);kind=a["kind"];pay=a["payload"]
        if kind=="verify_line_identity" or a["dryRunComparison"]=="match":return
        if kind=="require_pages_stopped":
            if self._repo(rid).get("has_pages") is not False:raise RuntimeError("Pages stop not observed")
            return
        if kind=="rename_visibility":
            if pay["full_name"] not in ALLOWED_NAMES or pay["visibility"] not in {"public","private"}:raise PermissionError("invalid bound target")
            self._request("PATCH",base,{"name":pay["full_name"].split("/")[-1],"private":pay["visibility"]=="private"})
        elif kind=="repo_appearance":
            if set(pay)!={"homepage","has_wiki","has_discussions"}:raise PermissionError("appearance scope")
            self._request("PATCH",base,pay)
        elif kind=="topics":self._request("PUT",base+"/topics",pay)
        elif kind=="actions_policy":self._request("PUT",base+"/actions/permissions",pay)
        elif kind=="selected_actions":self._request("PUT",base+"/actions/permissions/selected-actions",pay)
        elif kind=="workflow_permissions":self._request("PUT",base+"/actions/permissions/workflow",pay)
        elif kind=="protect_main":self._request("PUT",base+"/branches/main/protection",pay)
        elif kind=="pages_create":
            if rid!=1512723737 or self._repo(rid).get("has_pages") is not False:raise PermissionError("Pages create scope")
            self._request("POST",base+"/pages",pay)
        elif kind=="enable_pvr":self._request("PUT",base+"/private-vulnerability-reporting")
        else:raise PermissionError("unsupported mutation")

    @staticmethod
    def _subset(expected,actual):
        if isinstance(expected,dict):
            return isinstance(actual,dict) and all(k in actual and GitHubAdapter._subset(v,actual[k]) for k,v in expected.items())
        if type(expected) is bool and isinstance(actual,dict):
            return actual.get("enabled") is expected
        if isinstance(expected,list):
            if not isinstance(actual,list) or len(expected)!=len(actual):return False
            return all(any(GitHubAdapter._subset(e,v) for v in actual) for e in expected)
        return actual==expected

    def verify(self,a):
        if not self._authorized or not self._awaiting_verify or a!=self._plan["steps"][self._cursor]:raise PermissionError("readback order mismatch")
        rid=a["repository_id"];kind=a["kind"];pay=a["payload"];r=self._repo(rid);base="/repos/"+r["full_name"]
        if kind=="verify_line_identity":
            ok=True
            for i,name,vis in zip(pay["repository_ids"],pay["expected_names"],pay["expected_visibility"]):
                rr=self._repo(i);ok=ok and rr.get("full_name")==name and rr.get("visibility")==vis
            for row in self._plan["archive_expectations"]:
                rr=self._repo(row["id"],archive=True);ok=ok and all(rr.get(k)==row[k] for k in ("id","full_name","visibility","archived"))
        elif kind=="require_pages_stopped":ok=r.get("has_pages") is False
        elif kind=="rename_visibility":ok=r.get("full_name")==pay["full_name"] and r.get("visibility")==pay["visibility"]
        elif kind=="repo_appearance":ok=self._subset(pay,r)
        elif kind=="topics":ok=self._subset(pay,self._request("GET",base+"/topics"))
        elif kind=="actions_policy":ok=self._subset(pay,self._request("GET",base+"/actions/permissions"))
        elif kind=="selected_actions":ok=self._subset(pay,self._request("GET",base+"/actions/permissions/selected-actions"))
        elif kind=="workflow_permissions":ok=self._subset(pay,self._request("GET",base+"/actions/permissions/workflow"))
        elif kind=="protect_main":ok=self._subset(pay,self._request("GET",base+"/branches/main/protection"))
        elif kind=="pages_create":
            page=self._request("GET",base+"/pages");ok=self._subset(pay,page) and page.get("html_url")=="https://pgextwin.github.io/catalog/"
        elif kind=="enable_pvr":ok=self._request("GET",base+"/private-vulnerability-reporting").get("enabled") is True
        else:ok=False
        if not ok:
            self._authorized=False
            raise RuntimeError("action readback mismatch")
        self._cursor+=1
        self._awaiting_verify=False
        if self._cursor==len(self._plan["steps"]):self._authorized=False
