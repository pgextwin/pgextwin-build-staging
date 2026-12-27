"""Local fixture tests; fake approval and token exist only in these tests.
No live HTTP or GitHub credential access occurs.
"""
import copy
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
import phase_b_execution_input as engine
from phase_b_github_adapter import GitHubAdapter

HERE=Path(__file__).resolve().parent
PENDING=json.loads((HERE/"pending-phase-b-settings.json").read_text())
TARGET,SNAPSHOT=engine.load_inputs()

def supplied(value):
    return {"supplied":True,"value":value}

def config():
    """Synthetic settings only. They are not owner decisions or production values."""
    s=copy.deepcopy(PENDING)
    s["destination_name_availability"]={"pgextwin/build-dev":True,"pgextwin/catalog-dev":True}
    enabled={"enabled":True,"allowed_actions":"all","sha_pinning_required":True}
    disabled={"enabled":False,"allowed_actions":"all","sha_pinning_required":True}
    workflow={"default_workflow_permissions":"read","can_approve_pull_request_reviews":False}
    s["roles"]["legacy_build"]["actions_policy"]=supplied(disabled)
    s["roles"]["legacy_catalog"]["actions_policy"]=supplied(disabled)
    s["roles"]["legacy_catalog"]["existing_pages_stop_observed"]=supplied(True)
    def protection(check):
        return {"required_status_checks":{"strict":True,"checks":[{"context":check,"app_id":-1}]},
                "enforce_admins":True,"required_pull_request_reviews":{"required_approving_review_count":1},
                "restrictions":None,"allow_force_pushes":False,"allow_deletions":False}
    for family,check in (("build","resolver"),("catalog","validate")):
        role="clean_"+family
        for k,v in {"topics":["fixture"],"homepage":None,"has_wiki":False,"has_discussions":family=="catalog",
                    "actions_policy":enabled,"workflow_permissions":workflow,"main_protection":protection(check)}.items():
            s["roles"][role][k]=supplied(v)
    s["roles"]["clean_catalog"]["pages"]=supplied({"build_type":"workflow"})
    s["approved_current_admin_snapshot"]={}
    for rid,role in ((1405931353,"legacy_build"),(1512723678,"clean_build"),(1405939279,"legacy_catalog"),(1512723737,"clean_catalog")):
        check="resolver" if role.endswith("build") else "validate"
        bp={"protected":True,"strict":True,"checks":[{"context":check,"app_id":-1}],"enforce_admins":True,
            "required_approving_review_count":1,"allow_force_pushes":False,"allow_deletions":False} if role.startswith("legacy") else {"protected":False}
        s["approved_current_admin_snapshot"][str(rid)]={"actions_policy":copy.deepcopy(enabled),"workflow_permissions":copy.deepcopy(workflow),
            "private_vulnerability_reporting":False,"branch_protection_observed":bp,"pages_observed":{"present":False}}
    return s

def approved_fixture(plan):
    # This artificial approval is used solely by the injected fake HTTP fixture.
    token="MOCK-ONLY-NOT-G1-APPROVAL"
    return {"owner_explicit_g1_approval":True,"g1_choice":1,"target_head":engine.TARGET_HEAD,
      "target_sha256":engine.TARGET_SHA,"snapshot_sha256":engine.SNAPSHOT_SHA,"plan_sha256":plan["plan_sha256"],
      "confirmation_sha256":hashlib.sha256(token.encode()).hexdigest()},token

class MockAPI:
    def __init__(self,settings,fail_at=None):
        self.requests=[];self.mutations=[];self.fail_at=fail_at;self.occupied_names=set();self.corrupt_readback=False
        self.repos={};self.admin=copy.deepcopy(settings["approved_current_admin_snapshot"])
        for x in TARGET["currentExactFourTargets"]:
            c=x["current"];rid=c["repositoryId"]
            self.repos[rid]={"id":rid,"full_name":c["fullName"],"visibility":c["visibility"],"default_branch_head":c["defaultBranchHead"],
                            "has_pages":False,"archived":False,"has_wiki":c["hasWiki"],"has_discussions":c["hasDiscussions"],
                            "topics":c["topics"],"homepage":c["homepage"]}
        for x in TARGET["archiveProtection"]["rows"]:
            self.repos[x["repositoryId"]]={"id":x["repositoryId"],"full_name":x["currentName"],"visibility":x["currentVisibility"],"archived":True}
        self.prot={}
        for i in engine.IDS:
            p=self.admin[str(i)]["branch_protection_observed"]
            if p["protected"]:
                self.prot[i]={"required_status_checks":{"strict":p["strict"],"checks":copy.deepcopy(p["checks"])},
                    "enforce_admins":p["enforce_admins"],"required_pull_request_reviews":{"required_approving_review_count":p["required_approving_review_count"]},
                    "allow_force_pushes":p["allow_force_pushes"],"allow_deletions":p["allow_deletions"],"restrictions":None}
        self.pages={}
    def __call__(self,method,path,payload,allow404):
        self.requests.append((method,path))
        if method!="GET":
            self.mutations.append((method,path,copy.deepcopy(payload)))
            if self.fail_at==len(self.mutations):raise RuntimeError("injected API failure")
        if path.startswith("/repositories/"):
            return copy.deepcopy(self.repos[int(path.rsplit("/",1)[1])])
        chunks=path.split("/")
        name=chunks[2]+"/"+chunks[3]
        rid=next((i for i,r in self.repos.items() if r["full_name"]==name),None)
        if name in self.occupied_names and method=="GET":return {"id":999,"full_name":name}
        if rid is None:
            if allow404 and method=="GET":return None
            raise RuntimeError("not found")
        if rid not in engine.IDS:
            raise AssertionError("archive path must never be mutated or read for admin")
        r=self.repos[rid];a=self.admin[str(rid)];suffix="/".join(chunks[4:])
        if method=="GET":
            if self.corrupt_readback and self.mutations and suffix=="actions/permissions":
                return {"enabled":True,"allowed_actions":"all","sha_pinning_required":True}
            if suffix=="":return copy.deepcopy(r)
            if suffix=="branches/main":return {"protected":rid in self.prot,"commit":{"sha":r["default_branch_head"]}}
            if suffix=="actions/permissions":return copy.deepcopy(a["actions_policy"])
            if suffix=="actions/permissions/workflow":return copy.deepcopy(a["workflow_permissions"])
            if suffix=="private-vulnerability-reporting":return {"enabled":a["private_vulnerability_reporting"]}
            if suffix=="branches/main/protection":return copy.deepcopy(self.prot.get(rid))
            if suffix=="pages":return copy.deepcopy(self.pages.get(rid))
            if suffix=="topics":return {"names":copy.deepcopy(r["topics"])}
        if method=="PATCH" and suffix=="":
            if "name" in payload:
                r["full_name"]="pgextwin/"+payload["name"];r["visibility"]="private" if payload["private"] else "public"
            else:r.update(payload)
            return {}
        if method=="PUT":
            if suffix=="topics":r["topics"]=payload["names"];return {}
            if suffix=="actions/permissions":a["actions_policy"]=copy.deepcopy(payload);return {}
            if suffix=="actions/permissions/workflow":a["workflow_permissions"]=copy.deepcopy(payload);return {}
            if suffix=="branches/main/protection":self.prot[rid]=copy.deepcopy(payload);return {}
            if suffix=="private-vulnerability-reporting":a["private_vulnerability_reporting"]=True;return {}
        if method=="POST" and suffix=="pages":
            r["has_pages"]=True;self.pages[rid]={**payload,"html_url":"https://pgextwin.github.io/catalog/"};return {}
        raise AssertionError("unexpected API fixture request")

class PhaseBTests(unittest.TestCase):
    def test_current_default_dry_run_holds_missing_values_no_calls(self):
        p=engine.build_plan(TARGET,SNAPSHOT,PENDING)
        self.assertFalse(p["settings_ready"])
        self.assertIsNone(p["g1_owner_selection"])
        api=MockAPI(config())
        result=engine.run(p,GitHubAdapter("MOCK",api))
        self.assertEqual(result["writes"],0);self.assertEqual(api.requests,[])
        self.assertIn("namespace.pgextwin/build-dev",p["unsupplied"])
        self.assertIn("clean_catalog.main_protection",p["unsupplied"])
        self.assertIn("existing_admin_readback",p["unsupplied"])

    def test_plan_scope_and_mutation_order(self):
        p=engine.build_plan(TARGET,SNAPSHOT,config())
        self.assertTrue(p["settings_ready"])
        self.assertEqual(p["unsupplied"],[])
        self.assertEqual(len(p["archive_ids"]),27)
        self.assertFalse(set(p["archive_ids"])&{a["repository_id"] for a in p["steps"]})
        identities=[(x["step"],x["repository_id"]) for x in p["steps"] if x["kind"]=="rename_visibility"]
        self.assertEqual(identities,[("B-2",1405931353),("B-3",1512723678),("C-2",1405939279),("C-3",1512723737)])
        self.assertEqual([x["step"] for x in p["steps"] if x["kind"]=="verify_line_identity"],["B-7","C-8"])
        self.assertFalse(any(x["kind"]=="delete" for x in p["steps"]))

    def test_explicit_flag_and_confirmation_wrong_no_requests(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s);a=GitHubAdapter("MOCK",api)
        with self.assertRaises(PermissionError):engine.run(p,a,True,approval,"wrong")
        self.assertEqual(api.requests,[])
        with self.assertRaises(PermissionError):engine.run(p,a,True,None,token)
        self.assertEqual(api.requests,[])
        self.assertEqual(engine.run(p,a,False,approval,token)["writes"],0)
        self.assertEqual(api.requests,[])

    def test_tampered_plan_blocks_before_requests(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        p["steps"][0]["payload"]["enabled"]=True
        api=MockAPI(s)
        with self.assertRaises(PermissionError):engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertEqual(api.requests,[])

    def test_invalid_extra_admin_fields_not_emitted(self):
        s=config()
        s["approved_current_admin_snapshot"]["1405931353"]["unapproved_extra"]="fixture-not-output"
        p=engine.build_plan(TARGET,SNAPSHOT,s)
        self.assertFalse(p["settings_ready"])
        self.assertIsNone(p["existing_admin_observation"])
        self.assertNotIn("fixture-not-output",json.dumps(p))

    def test_pending_settings_cannot_be_overridden_by_fixture_token(self):
        p=engine.build_plan(TARGET,SNAPSHOT,PENDING);approval,token=approved_fixture(p);api=MockAPI(config())
        with self.assertRaises(PermissionError):engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertEqual(api.requests,[])

    def test_mock_api_success_full_id_order_and_readbacks(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s);result=engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertNotIn("stopped_at",result)
        self.assertEqual(len(result["completed"]),len(p["steps"]))
        names=[api.repos[r]["full_name"] for r in engine.IDS]
        self.assertEqual(names,["pgextwin/build-dev","pgextwin/build","pgextwin/catalog-dev","pgextwin/catalog"])
        self.assertEqual([api.repos[r]["visibility"] for r in engine.IDS],["private","public","private","public"])
        self.assertTrue(all(m in {"PATCH","PUT","POST"} for m,_,_ in api.mutations))
        self.assertTrue(all(api.repos[i]["archived"] for i in p["archive_ids"]))

    def test_mock_failure_stops_without_retry_or_later_steps(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s,fail_at=3);result=engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertIn("stopped_at",result)
        self.assertEqual(len(api.mutations),3)
        self.assertTrue(result["requires_existing_rollback_review"])
        self.assertFalse(result["automaticRollbackExecuted"])
        self.assertEqual(api.repos[1405939279]["full_name"],"pgextwin/catalog")

    def test_namespace_or_admin_drift_blocks_before_mutation(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s);api.admin["1405931353"]["workflow_permissions"]["default_workflow_permissions"]="write"
        with self.assertRaises(RuntimeError):engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertEqual(api.mutations,[])

    def test_real_mock_namespace_collision_blocks_before_any_mutation(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s);api.occupied_names.add("pgextwin/build-dev")
        with self.assertRaises(RuntimeError):engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertEqual(api.mutations,[])

    def test_mock_readback_failure_stops_and_locks_adapter(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s);api.corrupt_readback=True;a=GitHubAdapter("MOCK",api)
        result=engine.run(p,a,True,approval,token)
        self.assertIn("stopped_at",result);self.assertTrue(result["failedOperationMayHaveChangedState"])
        self.assertEqual(len(api.mutations),1)
        with self.assertRaises(PermissionError):a.perform(p["steps"][1])

    def test_legacy_pages_active_blocks_before_any_mutation(self):
        s=config();p=engine.build_plan(TARGET,SNAPSHOT,s);approval,token=approved_fixture(p)
        api=MockAPI(s);api.repos[1405939279]["has_pages"]=True
        api.pages[1405939279]={"build_type":"workflow","html_url":"https://pgextwin.github.io/catalog/"}
        with self.assertRaises(RuntimeError):engine.run(p,GitHubAdapter("MOCK",api),True,approval,token)
        self.assertEqual(api.mutations,[])

    def test_adapter_cannot_bypass_guard(self):
        a=GitHubAdapter("MOCK",MockAPI(config()))
        p=engine.build_plan(TARGET,SNAPSHOT,config())
        with self.assertRaises(PermissionError):a.perform(p["steps"][0])
        with self.assertRaises(PermissionError):a.preflight(p)

    def test_cli_default_and_unapproved_apply(self):
        cmd=[sys.executable,"-B",str(HERE/"phase_b_execution_input.py")]
        p=subprocess.run(cmd,capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout)["writes"],0)
        p=subprocess.run(cmd+["--apply"],capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(json.loads(p.stdout)["writes"],0)

if __name__=="__main__":unittest.main()
