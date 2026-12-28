"""Static PG19 single-frame contract; not a Windows execution result."""
import json
import re
import subprocess
import unittest
from pathlib import Path

def suite(pins_text,workflow,probe,build,previous_build,acl):
    pins=json.loads(pins_text)
    class Contract(unittest.TestCase):
        def test_single_frame(self):
            self.assertEqual(pins["sdk"]["pgMajor"],19)
            self.assertIn("options: ['19']",workflow)
            self.assertIn("ValidateSet('19')",probe)
            self.assertNotIn("matrix:",workflow)
            self.assertNotIn("pull_request:",workflow)
            self.assertNotIn("push:",workflow)
        def test_successful_baseline(self):
            self.assertEqual(pins["previousSuccessful"],{"pr":1797,"head":"21f11409d3098f9654f2d660259763cce1992bc1","run":52343285257,"pgMajor":17})
            self.assertEqual(pins["baseline"]["run"],52311226004)
            self.assertIn("merge-base --is-ancestor $pins.previousSuccessful.head",probe)
            self.assertIn("extensions/pgextwlist ':(exclude)extensions/pgextwlist/build-candidate.ps1'",probe)
            self.assertIn(pins["upstream"]["commit"],build)
            self.assertIn(pins["upstream"]["tree"],build)
            self.assertIn("PostgreSQL versions 10 and later are supported",pins["upstream"]["supportEvidence"])
        def test_mechanical_build_delta(self):
            self.assertEqual(build,previous_build.replace("[ValidateSet(17)][int]$PgMajor = 17","[ValidateSet(19)][int]$PgMajor = 19").replace("cl /nologo /O2 /MD /DWIN32","cl /nologo /O2 /MD /TC /std:c17 /DWIN32"))
            self.assertIn("ValidateSet(19)",build)
            self.assertIn("source/pgextwlist-$Version-source.zip",build)
        def test_sdk(self):
            self.assertEqual(pins["sdk"],{"pgMajor":19,"version":"19.0","file":"postgresql-19.0-1-windows-x64-binaries.zip","sha256":"bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff","sourcePr":1786,"sourceRun":52323062198})
            self.assertLess(probe.index("$sha -cne $sdk.sha256"),probe.index("Expand-Archive"))
            self.assertIn("$version -cne 'PostgreSQL 19.0'",probe)
            self.assertIn("StartsWith($prefix",probe)
        def test_expected_commit_and_upload(self):
            self.assertIn("$head -cne $ExpectedCommit",probe)
            self.assertIn("$head -cne $env:GITHUB_SHA",probe)
            self.assertIn("expected_commit:",workflow)
            self.assertIn("contents: read",workflow)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("pgextwlist-pg19-receipt.json",workflow)
            self.assertNotIn("dist/",workflow)
            self.assertFalse(pins["rawUpload"])
            self.assertFalse(pins["formalRedistribution"])
        def test_real_probe_scope(self):
            self.assertIn("whitelisted_dblink_installed=true",build)
            self.assertIn("nonwhitelisted_postgres_fdw_blocked=t",build)
            self.assertIn("general_user_write_denied=true",acl)
            self.assertIn("measure-acl.ps1",probe)
            self.assertIn("general_user_write_exit_pgextwlist.dll=3",probe)
            self.assertIn("general_user_write_exit_postgresql.conf=3",probe)
            self.assertIn("Remove-LocalUser -Name 'pgextmeasure'",probe)
            self.assertIn("Scratch ACL test user already exists",probe)
            self.assertIn("$info.smokeChecksTrue -ne 9",probe)
            self.assertIn("$hash -cne $info.zipSha256",probe)
            self.assertIn("$receipt.cleanup",probe)
            self.assertIn("Remove-Item -LiteralPath $root",probe)
    return unittest.defaultTestLoader.loadTestsFromTestCase(Contract)
if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    repo=folder.parents[1]
    pins=(folder/"pins.json").read_text(encoding="utf-8")
    previous=subprocess.check_output(["git","-C",str(repo),"show",json.loads(pins)["previousSuccessful"]["head"]+":extensions/pgextwlist/build-candidate.ps1"]).decode("utf-8")
    result=unittest.TextTestRunner(verbosity=2).run(suite(
        pins,(repo/".github/workflows/pgextwlist-candidate.yml").read_text(),
        (folder/"probe.ps1").read_text(),(repo/"extensions/pgextwlist/build-candidate.ps1").read_text(),
        previous,(repo/"extensions/pgextwlist/tests/measure-acl.ps1").read_text()))
    raise SystemExit(not result.wasSuccessful())
