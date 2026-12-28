"""Local static contract tests; PG19 Windows results require the actual runner."""
import json
import re
import unittest
from pathlib import Path

def suite(pins_text,workflow,probe):
    p=json.loads(pins_text)
    class Contract(unittest.TestCase):
        def test_single_frame(self):
            self.assertEqual(p["sdk"]["pgMajor"],19)
            self.assertIn("options: ['19']",workflow)
            self.assertIn("ValidateSet('19')",probe)
            self.assertNotIn("push:",workflow)
            self.assertNotIn("pull_request:",workflow)
            self.assertNotIn("matrix:",workflow)
        def test_fixed_inputs(self):
            self.assertEqual(p["baseline"],{"pr":1765,"head":"cfd7b3ae8d1fafabbca58b463bbac23c2a09eee7","run":52314603337,"pgMajor":17})
            self.assertEqual(p["directInput"]["pr"],1764)
            self.assertEqual(p["followOnBaseline"], {"pr":1811,"head":"63ce0d731db91e33fb88ed44da34f813583aa4cd","run":52356938601,"pgMajor":18})
            self.assertIn(p["followOnBaseline"]["head"],probe)
            self.assertIn("PG18 success candidate baseline changed",probe)
            self.assertEqual(p["latestSuccessfulBaseline"], {"pr":1823,"head":"1d92b17d36d7cb87628fcd85a2dac4eae68787f6","run":52358889067,"pgMajor":16})
            self.assertIn(p["latestSuccessfulBaseline"]["head"],probe)
            self.assertIn("PG16 success candidate baseline changed",probe)
            self.assertEqual(p["finalFollowOnBaseline"], {"pr":1830,"head":"1988bd9bcd5e07c2f56f6e60827272119580e2de","run":52360716666,"pgMajor":15})
            self.assertIn(p["finalFollowOnBaseline"]["head"],probe)
            self.assertIn("PG15 success candidate baseline changed",probe)
            self.assertIn(19,p["remainingFrameSource"]["declaredFrames"])
            for key in ["baseline","upstream","freeTds"]:
                field="head" if key=="baseline" else "commit"
                self.assertIn(p[key][field],probe)
            self.assertIn(p["upstream"]["licenseBlob"],probe)
            self.assertIn(p["freeTds"]["licenseBlob"],probe)
            for scratch in ("upstream", "freetds"):
                cmd = f'git -C "$env:TDS_SCRATCH\\{scratch}" config core.eol lf'
                checkout = f'git -C "$env:TDS_SCRATCH\\{scratch}" checkout --detach'
                self.assertLess(probe.index(cmd),probe.index(checkout))
            self.assertIn("hash-object --no-filters LICENSE",probe)
            self.assertIn("hash-object --no-filters COPYING_LIB.txt",probe)
            self.assertIn("PostgreSQL 19-testing Linux CI",p["upstream"]["pgSupportEvidence"])
            self.assertIn("git -C $up apply --check $patchPath",probe)
            self.assertIn("git -C $up apply $patchPath",probe)
            self.assertIn("440bb1e733c3303d126df3a3fb4a83a1dd4048bc",probe)
            self.assertIn("8078b017fc1e36c13bb4bc62187e7560bc479925",probe)
            self.assertIn("81aac1228217277170618c63fd7bb032fe690567",probe)
            self.assertLess(probe.index("$patchBlob=(& git hash-object --no-filters $patchPath)"),probe.index("git -C $up apply --check $patchPath"))
            self.assertIn("[Text.UTF8Encoding]::new($false,$true)",probe)
            self.assertIn("candidate/tds_fdw-win32",probe)
        def test_sdk(self):
            self.assertEqual(p["sdk"],{"pgMajor":19,"version":"19.0","file":"postgresql-19.0-1-windows-x64-binaries.zip","sha256":"bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff","sourcePr":1791,"sourceRun":52338106660})
            self.assertIn(p["sdk"]["file"],probe)
            self.assertIn(p["sdk"]["sha256"],probe)
            self.assertLess(probe.index("$got -cne $sha"),probe.index("Expand-Archive"))
            self.assertIn("PostgreSQL 19.0",probe)
        def test_dynamic_clients(self):
            self.assertIn("choco install gperf --version=3.1.0",probe)
            self.assertIn("-DWITH_OPENSSL=ON",probe)
            self.assertNotIn("-DWITH_OPENSSL=OFF",probe)
            self.assertIn("edb-libiconv-dynamic",probe)
            self.assertIn("$edbIconvLib=Join-Path $pg 'lib\\libiconv.lib'",probe)
            self.assertIn("$ftIconvLib=Join-Path $ft 'iconv\\lib\\iconv.lib'",probe)
            self.assertIn("$edbIconvDll=Join-Path $pg 'bin\\libiconv-2.dll'",probe)
            self.assertIn("$requiredIconvExports=@('libiconv_open','libiconv','libiconv_close')",probe)
            self.assertLess(probe.index("dumpbin.exe /nologo /exports $edbIconvDll"),probe.index("lib.exe /nologo /machine:x64"))
            self.assertIn("LIBRARY libiconv-2.dll",probe)
            self.assertIn("dumpbin.exe /nologo /linkermember:1 $ftIconvLib",probe)
            self.assertIn("Generated iconv import library missing symbol",probe)
            self.assertIn("iconvGeneratedImportSha256",probe)
            evidence={entry["path"]:entry["sha256"] for entry in p["sdkMemberObservation"]["files"]}
            self.assertEqual(len(evidence),8)
            self.assertIn(evidence["lib/libiconv.lib"],probe)
            self.assertIn(evidence["bin/libiconv-2.dll"],probe)
            self.assertEqual(p["sdkMemberObservation"]["iconvRuntimeExportsVerified"],["libiconv_open","libiconv","libiconv_close"])
            self.assertIn("Expected EDB iconv dynamic dependency absent",probe)
            self.assertIn("sybdb.dll",probe)
            self.assertIn("libssl[^",probe)
            self.assertIn("libcrypto[^",probe)
            self.assertIn("$receipt.dynamicDependencies=$true",probe)
            self.assertFalse(p["liveTdsConnectionTested"])
        def test_real_smoke_and_scratch_package(self):
            self.assertIn("LOAD 'tds_fdw';",probe)
            self.assertIn("CREATE EXTENSION tds_fdw;",probe)
            self.assertIn("tds_fdw 2.0.6",probe)
            self.assertIn("Compress-Archive",probe)
            self.assertIn("Scratch package member inventory mismatch",probe)
            self.assertIn("THIRD-PARTY-NOTICES.txt",probe)
            self.assertIn("licenses/FreeTDS-COPYING_LIB.txt",probe)
        def test_bound_dispatch_and_receipt_only(self):
            self.assertIn("expected_commit:",workflow)
            self.assertIn("contents: read",workflow)
            self.assertIn("$head -cne $ExpectedCommit",probe)
            self.assertIn("$head -cne $env:GITHUB_SHA",probe)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("tds-fdw-pg19-receipt.json",workflow)
            self.assertNotIn("*.zip",workflow)
            self.assertFalse(p["rawUpload"])
            self.assertFalse(p["formalRedistribution"])
            self.assertIn("originalUpload=$false",probe)
            self.assertIn("Remove-Item -LiteralPath $root",probe)
            self.assertIn("if(-not $receipt.cleanup)",probe)
            self.assertIn("Where-Object {$_.Path -eq $postgresPath}",probe)
            self.assertIn("Archive member hash mismatch",probe)
    return unittest.defaultTestLoader.loadTestsFromTestCase(Contract)

if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    repo=folder.parents[1]
    result=unittest.TextTestRunner(verbosity=2).run(suite(
        (folder/"pins.json").read_text(),
        (repo/".github/workflows/tds_fdw-win32-probe.yml").read_text(),
        (folder/"probe.ps1").read_text()))
    raise SystemExit(not result.wasSuccessful())
