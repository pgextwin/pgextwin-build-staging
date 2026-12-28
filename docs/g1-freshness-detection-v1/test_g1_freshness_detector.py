"""Offline fixtures for the independent #1631 freshness diagnostic."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import g1_freshness_detector as d

HERE=Path(__file__).resolve().parent

def public_fixture(expected):
    rows=[]
    for rid,name in d.NAMES.items():
        e=expected[rid]["fields"]
        repo={"id":rid,"full_name":name}
        for k in e:
            if k not in ("default_branch_head","main_protected"):repo[k]=e[k]["value"]
        rows.append({"boundRepositoryId":rid,"repoHttpStatus":200,"repoHttpDate":"fixture","repo":repo,
                     "branchHttpStatus":200,"branchHttpDate":"fixture",
                     "branch":{"name":"main","mainHead":e["default_branch_head"]["value"],"protected":e["main_protected"]["value"]}})
    return {"schema":d.PUBLIC_SCHEMA,"source":"fixture","repositories":rows}

def admin_fixture(expected):
    return {"schema":d.ADMIN_SCHEMA,"source":"Muse_supplied_current_admin_readback","observedAtJst":"fixture_only",
            "repositories":[{"repositoryId":rid,**copy.deepcopy(e["admin"])} for rid,e in expected.items()]}

class G1FreshnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.expected=d.load_bound()
    def setUp(self):
        self.public=public_fixture(self.expected);self.admin=admin_fixture(self.expected)
    def field(self,result,rid,name):
        return next(f for r in result["repositories"] if r["repositoryId"]==rid for f in r["fields"] if f["field"]==name)
    def test_match_four_bound_repositories(self):
        r=d.compare(self.expected,self.public,self.admin)
        self.assertEqual(r["status"],"MATCH");self.assertEqual(r["exitCode"],0)
        self.assertEqual(r["implementedRepositoryCount"],4);self.assertEqual(r["fullMatchRepositories"],4)
        self.assertEqual(r["fieldCounts"]["drift"],0);self.assertFalse(r["g1OrPhaseBApprovalGranted"])
    def test_head_drift_fails_with_values(self):
        self.public["repositories"][0]["branch"]["mainHead"]="a"*40
        r=d.compare(self.expected,self.public,self.admin);f=self.field(r,1405931353,"default_branch_head")
        self.assertEqual(r["status"],"DRIFT");self.assertEqual(r["exitCode"],1)
        self.assertEqual(f["boundValue"],"854efcd52d2b10c0478fd1290a7a6b87874f744a")
        self.assertEqual(f["currentValue"],"a"*40);self.assertEqual(f["comparison"],"drift")
    def test_visibility_drift_fails_with_values(self):
        self.public["repositories"][1]["repo"]["visibility"]="private"
        r=d.compare(self.expected,self.public,self.admin);f=self.field(r,1512723678,"visibility")
        self.assertEqual(r["exitCode"],1);self.assertEqual((f["boundValue"],f["currentValue"]),("public","private"))
    def test_public_protection_drift_and_nested_admin_drift(self):
        self.public["repositories"][1]["branch"]["protected"]=True
        r=d.compare(self.expected,self.public,self.admin);f=self.field(r,1512723678,"main_protected")
        self.assertEqual(r["exitCode"],1);self.assertEqual((f["boundValue"],f["currentValue"]),(False,True))
        a=next(x for x in self.admin["repositories"] if x["repositoryId"]==1405931353)
        a["exactCurrentAdminReadback"]["branch_protection_observed"]["required_approving_review_count"]=1
        a["fullCurrentBranchProtection"]["fullProtection"]["required_pull_request_reviews"]["required_approving_review_count"]=1
        r=d.compare(self.expected,public_fixture(self.expected),self.admin)
        f=self.field(r,1405931353,"fullCurrentBranchProtection.fullProtection.required_pull_request_reviews.required_approving_review_count")
        self.assertEqual(r["exitCode"],1);self.assertEqual((f["boundValue"],f["currentValue"]),(0,1))
    def test_missing_admin_not_match(self):
        r=d.compare(self.expected,self.public)
        self.assertEqual(r["status"],"INCOMPLETE");self.assertEqual(r["exitCode"],2)
        self.assertEqual(r["publicMatchRepositories"],4);self.assertEqual(r["fullMatchRepositories"],0)
        self.assertEqual(self.field(r,1512723737,"exactCurrentAdminReadback.private_vulnerability_reporting")["comparison"],"not_supplied")
    def test_partial_admin_and_unknown_public_not_match(self):
        self.admin["repositories"].pop()
        self.public["repositories"][0]["repoHttpStatus"]=404
        self.public["repositories"][0]["repo"]={}
        r=d.compare(self.expected,self.public,self.admin)
        self.assertEqual(r["exitCode"],2);self.assertEqual(self.field(r,1405931353,"repository_id")["comparison"],"not_supplied")
        self.assertEqual(self.field(r,1512723737,"exactCurrentAdminReadback.workflow_permissions.default_workflow_permissions")["comparison"],"not_supplied")
    def test_id_and_name_drift_are_explicit(self):
        self.public["repositories"][0]["repo"]["id"]=123456
        self.public["repositories"][0]["repo"]["full_name"]="pgextwin/build-other"
        r=d.compare(self.expected,self.public,self.admin)
        self.assertEqual(r["exitCode"],1)
        self.assertEqual(self.field(r,1405931353,"repository_id")["currentValue"],123456)
        self.assertEqual(self.field(r,1405931353,"full_name")["currentValue"],"pgextwin/build-other")
    def test_pages_activated_admin_shape_reports_drift(self):
        a=next(x for x in self.admin["repositories"] if x["repositoryId"]==1512723737)
        a["exactCurrentAdminReadback"]["pages_observed"]={"present":True,"build_type":"workflow","html_url":"https://pgextwin.github.io/catalog/"}
        a["fullCurrentPages"]={"present":True,"buildType":"workflow","sourceBranch":"main","sourcePath":"/",
                               "htmlUrl":"https://pgextwin.github.io/catalog/","httpsEnforced":True}
        r=d.compare(self.expected,self.public,self.admin)
        self.assertEqual(r["exitCode"],1)
        self.assertEqual(self.field(r,1512723737,"fullCurrentPages.present")["comparison"],"drift")
    def test_only_exact_public_paths_no_admin_or_credentials(self):
        responses={}
        for row in self.public["repositories"]:
            rid=row["boundRepositoryId"];name=d.NAMES[rid]
            responses[f"/repositories/{rid}"]=(200,{**row["repo"],"ignored_nonpublic_fixture":"do_not_copy"},"fixture")
            b=row["branch"];responses[f"/repos/{name}/branches/main"]=(200,{"name":b["name"],"protected":b["protected"],"commit":{"sha":b["mainHead"]}},"fixture")
        calls=[]
        def get(path):calls.append(path);return responses[path]
        out=d.collect_public(get)
        self.assertEqual(set(calls),d.PATHS);self.assertEqual(len(calls),8)
        self.assertFalse(any("ignored_nonpublic_fixture" in r["repo"] for r in out["repositories"]))
        self.assertEqual(d.compare(self.expected,out,self.admin)["exitCode"],0)
        with self.assertRaises(ValueError):d.public_get("/repos/pgextwin/build/actions/permissions")
    def test_cli_exit_codes_and_safe_empty_admin_template(self):
        self.assertEqual(len(d.admin_template(self.expected)["repositories"]),4)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"public.json";a=Path(tmp)/"admin.json"
            p.write_text(json.dumps(self.public),encoding="utf-8");a.write_text(json.dumps(self.admin),encoding="utf-8")
            cmd=[sys.executable,"-B",str(HERE/"g1_freshness_detector.py"),"--public-readback",str(p)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
            self.assertEqual(subprocess.run(cmd+["--admin-readback",str(a)],capture_output=True).returncode,0)
            self.public["repositories"][0]["branch"]["mainHead"]="b"*40
            p.write_text(json.dumps(self.public),encoding="utf-8")
            run=subprocess.run(cmd+["--admin-readback",str(a)],capture_output=True)
            self.assertEqual(run.returncode,1)
            self.assertEqual(json.loads(run.stdout)["status"],"DRIFT")
if __name__=="__main__":unittest.main()
