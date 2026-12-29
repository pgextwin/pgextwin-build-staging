"""Local static checks for the single-target workflow; not Windows build evidence."""
import json
import re
import unittest
from pathlib import Path

def suite(pins_text, workflow, probe, baseline_build):
    pins = json.loads(pins_text)
    class Contract(unittest.TestCase):
        def test_major_choices(self):
            self.assertEqual(set(pins["sdk"]), {"15", "16", "17", "18", "19"})
            self.assertIn("options: ['18']", workflow)
            self.assertIn("ValidateSet('18')", probe)
            self.assertNotIn("matrix:", workflow)
            self.assertNotIn("pull_request:", workflow)
            self.assertNotIn("push:", workflow)

        def test_baseline_identity(self):
            self.assertEqual(pins["baseline"], {"pr": 1780, "head": "d39473055534863176cbf9ebbf4b31ad9d625166", "run": 52316716307, "pgMajor": 18})
            self.assertIn("merge-base --is-ancestor", probe)
            self.assertIn("diff --quiet $pins.baseline.head $head -- extensions/pg_jieba", probe)
            self.assertIn("diff --quiet HEAD -- extensions/pg_jieba", probe)

        def test_immutable_sources(self):
            for key in ("commit", "tree", "submoduleCommit"):
                self.assertRegex(pins["upstream"][key], r"^[0-9a-f]{40}$")
                self.assertIn(pins["upstream"][key], baseline_build)
            self.assertIn("submodule','update','--init','--recursive'", probe)
            self.assertIn("'adapter.ps1'", probe)
            self.assertIn("git apply --check", baseline_build)
            self.assertIn("ts_parse_jieba=", baseline_build)

        def test_sdk_pins(self):
            expect = {
                "15": ("15.20", "1", "6fbe06a1c3d63494baa7a76ad6426968fa5b6cfdd37fbfd5c2febd3be748eb09", 1788, 52323973985),
                "16": ("16.16", "1", "5c0d06f3d26a929ecb36dd931409f1e51a4181355794a259b90aae8bffc57a9f", 1787, 52323516529),
                "17": ("17.12", "4", "a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08", 1783, 52321614021),
                "18": ("18.7", "4", "c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347", 1785, 52322250222),
                "19": ("19.0", "1", "bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff", 1786, 52323062198),
            }
            for major, (ver, rev, digest, pr, run) in expect.items():
                self.assertEqual(pins["sdk"][major], {"version": ver, "file": f"postgresql-{ver}-{rev}-windows-x64-binaries.zip", "sha256": digest, "sourcePr": pr, "sourceRun": run})
            self.assertLess(probe.index("$actualSha -cne $sdk.sha256"), probe.index("Expand-Archive"))
            self.assertIn("$version -cne ('PostgreSQL ' + $sdk.version)", probe)
            self.assertIn("StartsWith($pgPrefix", probe)

        def test_bound_dispatch(self):
            self.assertIn("expected_commit:", workflow)
            self.assertIn("contents: read", workflow)
            self.assertEqual(len(re.findall(r"\buses:", workflow)), 2)
            for action in re.findall(r"uses:\s+([^\s]+)", workflow):
                self.assertRegex(action, r"@[0-9a-f]{40}$")
            self.assertIn("$head -cne $ExpectedCommit", probe)
            self.assertIn("$head -cne $env:GITHUB_SHA", probe)

        def test_no_raw_upload(self):
            self.assertIn("path: ${{ runner.temp }}/pg-jieba-cross-pg-receipt.json", workflow)
            self.assertNotIn("dist/*.zip", workflow)
            self.assertNotIn("smoke-output.txt", workflow)
            self.assertIs(pins["rawUpload"], False)
            self.assertIs(pins["formalRedistribution"], False)
            self.assertIn("originalUpload=$false", probe)

        def test_actual_smoke_and_package(self):
            self.assertIn("'build-smoke-package'", probe)
            self.assertIn("$info.smokeChecksPassed -ne 11", probe)
            self.assertIn("$info.exportsVerified -ne 13", probe)
            self.assertIn("$hash -cne $info.zipSha256", probe)
            self.assertIn("Compress-Archive", baseline_build)
            self.assertIn("psql.exe", baseline_build)

        def test_existing_functional_contract_connection(self):
            self.assertEqual(pins["functionalSource"]["pr"], 1877)
            self.assertEqual(len(pins["functionalSource"]["files"]), 3)
            self.assertIn("functional-contract", probe)
            self.assertIn("CREATE DATABASE pg_jieba_contract", probe)
            self.assertIn("functional-smoke", probe)
            self.assertIn("functionalChecksPassed = 9", probe)
            self.assertIn("functional-stop", probe)
            self.assertIn("central-static-verify.ps1", probe)
            self.assertIn("validate-test-contract.py", workflow)
            self.assertFalse(pins["functionalSource"]["centralFormalReady"])

        def test_cleanup_and_unapproved_scope(self):
            self.assertIn("[Guid]::NewGuid()", probe)
            self.assertIn("$proc.WaitForExit", probe)
            self.assertIn("postmaster.pid", probe)
            self.assertIn("Remove-Item -LiteralPath $root", probe)
            self.assertIn("if (-not $receipt.cleanup)", probe)
            self.assertEqual(pins["dictionaryRedistributionDecision"], "unchanged-pending")
            self.assertFalse(pins["upstream"]["formalSupportClaim"])

    return unittest.defaultTestLoader.loadTestsFromTestCase(Contract)

if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    repo = folder.parents[1]
    result = unittest.TextTestRunner(verbosity=2).run(suite(
        (folder/"pins.json").read_text(encoding="utf-8"),
        (repo/".github/workflows/pg_jieba-candidate.yml").read_text(encoding="utf-8"),
        (folder/"probe.ps1").read_text(encoding="utf-8"),
        (repo/"extensions/pg_jieba/build-candidate.ps1").read_text(encoding="utf-8-sig"),
    ))
    raise SystemExit(not result.wasSuccessful())
