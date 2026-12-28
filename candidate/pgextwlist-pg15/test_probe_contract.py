"""Static single-frame candidate input checks; Windows result is separate."""
import json
import re
import subprocess
import unittest
from pathlib import Path

def suite(pins_text, workflow, probe, build, original_build, acl):
    pins=json.loads(pins_text)
    class Contract(unittest.TestCase):
        def test_single_frame(self):
            self.assertEqual(pins["sdk"]["pgMajor"],15)
            self.assertIn("options: ['15']",workflow)
            self.assertIn("ValidateSet('15')",probe)
            self.assertNotIn("matrix:",workflow)
            self.assertNotIn("pull_request:",workflow)
            self.assertNotIn("push:",workflow)
        def test_baseline_and_source(self):
            self.assertEqual(pins["baseline"]["pr"],1753)
            self.assertEqual(pins["baseline"]["head"],"8b0a7e5bad08b661053a2fccb5dbf3a98aaeca67")
            self.assertEqual(pins["baseline"]["run"],52311226004)
            self.assertIn("merge-base --is-ancestor",probe)
            self.assertIn("extensions/pgextwlist ':(exclude)extensions/pgextwlist/build-candidate.ps1'",probe)
            self.assertIn(pins["upstream"]["commit"],original_build)
            self.assertIn(pins["upstream"]["tree"],original_build)
            self.assertIn("PostgreSQL versions 10 and later are supported",pins["upstream"]["supportEvidence"])
        def test_only_pg_parameter_delta(self):
            expected=original_build.replace(
                "[Parameter(Mandatory = $true)][string]$DistDir\n)",
                "[Parameter(Mandatory = $true)][string]$DistDir,\n    [ValidateSet(15)][int]$PgMajor = 15\n)"
            ).replace(
                """if ($pgVersion -notmatch '^PostgreSQL 18\\.') { throw "Expected PostgreSQL 18, got: $pgVersion" }""",
                """if ($pgVersion -notmatch "^PostgreSQL $PgMajor\\.") { throw "Expected PostgreSQL $PgMajor, got: $pgVersion" }"""
            ).replace("PostgreSQL: $pgVersion (major 18), Windows x64","PostgreSQL: $pgVersion (major $PgMajor), Windows x64"
            ).replace("pgextwlist-$Version-pg18-windows-x64-candidate.zip","pgextwlist-$Version-pg$PgMajor-windows-x64-candidate.zip"
            ).replace("postgresql=$pgVersion; architecture='x64'","postgresql=$pgVersion; postgresqlMajor=$PgMajor; architecture='x64'")
            self.assertEqual(build,expected)
            self.assertIn("ValidateSet(15)",build)
            self.assertIn("source/pgextwlist-$Version-source.zip",build)
        def test_sdk(self):
            self.assertEqual(pins["sdk"]["file"],"postgresql-15.20-1-windows-x64-binaries.zip")
            self.assertEqual(pins["sdk"]["sha256"],"6fbe06a1c3d63494baa7a76ad6426968fa5b6cfdd37fbfd5c2febd3be748eb09")
            self.assertEqual(pins["sdk"]["sourceRun"],52323973985)
            self.assertLess(probe.index("$sha -cne $sdk.sha256"),probe.index("Expand-Archive"))
            self.assertIn("$version -cne 'PostgreSQL 15.20'",probe)
            self.assertIn("StartsWith($prefix",probe)
        def test_expected_commit_and_upload(self):
            self.assertIn("$head -cne $ExpectedCommit",probe)
            self.assertIn("$head -cne $env:GITHUB_SHA",probe)
            self.assertIn("expected_commit:",workflow)
            self.assertIn("contents: read",workflow)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("pgextwlist-pg15-receipt.json",workflow)
            self.assertNotIn("dist/",workflow)
            self.assertFalse(pins["rawUpload"])
            self.assertFalse(pins["formalRedistribution"])
        def test_actual_smoke_acl_and_cleanup(self):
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
    original=subprocess.check_output(["git","-C",str(repo),"show",json.loads(pins)["baseline"]["head"]+":extensions/pgextwlist/build-candidate.ps1"]).decode("utf-8")
    result=unittest.TextTestRunner(verbosity=2).run(suite(
        pins,(repo/".github/workflows/pgextwlist-candidate.yml").read_text(),
        (folder/"probe.ps1").read_text(),(repo/"extensions/pgextwlist/build-candidate.ps1").read_text(),
        original,(repo/"extensions/pgextwlist/tests/measure-acl.ps1").read_text()))
    raise SystemExit(not result.wasSuccessful())
