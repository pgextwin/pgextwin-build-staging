"""Local static contract tests; PG19 Windows results require the actual runner."""
import json
import hashlib
import re
import unittest
from pathlib import Path

def suite(pins_text,workflow,probe,patch_bytes):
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
            self.assertEqual(p["baseline"],{"pr":1767,"head":"c59048b36508ab7add82d486deb5fff70ad673c1","run":52312855048,"pgMajor":17})
            self.assertEqual(p["directInput"]["pr"],1764)
            self.assertEqual(p["directInput"]["pgMajor"],18)
            self.assertEqual(p["previousSuccessful"],{"pr":1820,"head":"c2aa081037f58669bbc5cac9928017915591c541","run":52358425245,"pgMajor":15})
            self.assertEqual(p["existingRemainingScope"],{"pr":1767,"head":"c59048b36508ab7add82d486deb5fff70ad673c1","path":"candidate/mysql_fdw-win32/README.md","remainingFrames":[15,16,18,19],"selected":19})
            self.assertIn("candidate/mysql_fdw-pg18",probe)
            self.assertIn("candidate/mysql_fdw-pg16",probe)
            self.assertIn("candidate/mysql_fdw-pg15",probe)
            self.assertEqual(p["precedingSuccessful"],{"pr":1818,"head":"9800fcdb85228909ab3dc1ccb7dd818673920fd0","run":52357500151,"pgMajor":16})
            self.assertEqual(p["earlierSuccessful"],{"pr":1815,"head":"b1ff04d369fa17da8da4a80080c013c3bd6070f8","run":52355845785,"pgMajor":18})
            for key in ["previousSuccessful","upstream","mariaDb"]:
                field="head" if key=="previousSuccessful" else "commit"
                self.assertIn(p[key][field],probe)
            self.assertIn(p["upstream"]["licenseBlob"],probe)
            self.assertIn(p["mariaDb"]["licenseBlob"],probe)
            self.assertIn("14, 15, 16, 17, 18, and 19",p["upstream"]["pgSupportEvidence"])
            self.assertIn("git -C $up apply --check",probe)
            self.assertIn("candidate/mysql_fdw-win32",probe)
        def test_source_checkout_lf_for_text_attributes(self):
            self.assertIn("-c core.autocrlf=false -c core.eol=lf clone",probe)
            self.assertLess(probe.index("config core.eol lf"),
                            probe.index("checkout --detach"))
            self.assertIn("hash-object --no-filters COPYING.LIB",probe)
            self.assertEqual(p["mariaDb"]["licenseBlob"],
                             "4362b49151d7b34ef83b3067a8f9c9f877d72a0e")
            self.assertIn("MariaDB license blob mismatch",probe)
        def test_sdk(self):
            self.assertEqual(p["sdk"],{"pgMajor":19,"version":"19.0","file":"postgresql-19.0-1-windows-x64-binaries.zip","sha256":"bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff","sourcePr":1786,"sourceRun":52323062198})
            self.assertIn(p["sdk"]["file"],probe)
            self.assertIn(p["sdk"]["sha256"],probe)
            self.assertLess(probe.index("$got -cne $sha"),probe.index("Expand-Archive"))
            self.assertIn("PostgreSQL 19.0",probe)
        def test_mariadb_dynamic_schannel_profile(self):
            self.assertIn("-DWITH_SSL=SCHANNEL",probe)
            self.assertIn("libmariadb.dll",probe)
            self.assertIn("Unexpected OpenSSL or Oracle MySQL DLL dependency",probe)
            self.assertIn("$receipt.schannelDynamic=$true",probe)
            self.assertIn("secur32",probe)
            self.assertFalse(p["liveMySqlConnectionTested"])
        def test_original_patch_transport_and_runtime_loader(self):
            normalized=patch_bytes.replace(b"\r\n",b"\n")
            digest=hashlib.sha1(f"blob {len(normalized)}\0".encode()+normalized).hexdigest()
            self.assertEqual(digest,p["patchBlob"])
            self.assertIn(p["patchBlob"],probe)
            self.assertIn("hash-object --no-filters $patchPath",probe)
            self.assertNotIn("--ignore-whitespace",probe)
            self.assertIn(b"LoadLibrary",normalized)
            self.assertIn(b"GetProcAddress",normalized)
            self.assertIn("libmariadb.dll",probe)
        def test_real_smoke_and_scratch_package(self):
            self.assertIn("LOAD 'mysql_fdw';",probe)
            self.assertIn("CREATE EXTENSION mysql_fdw;",probe)
            self.assertIn("mysql_fdw 1.2",probe)
            self.assertIn("Compress-Archive",probe)
            self.assertIn("Scratch package member inventory mismatch",probe)
            self.assertIn("THIRD-PARTY-NOTICES.txt",probe)
            self.assertIn("licenses/mysql_fdw-LICENSE",probe)
            self.assertIn("licenses/MariaDB-COPYING.LIB",probe)
            self.assertIn("$expected.Count -ne 12",probe)
        def test_bound_dispatch_and_receipt_only(self):
            self.assertIn("expected_commit:",workflow)
            self.assertIn("contents: read",workflow)
            self.assertIn("$head -cne $ExpectedCommit",probe)
            self.assertIn("$head -cne $env:GITHUB_SHA",probe)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("mysql-fdw-pg19-receipt.json",workflow)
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
        (repo/".github/workflows/mysql_fdw-win32-probe.yml").read_text(),
        (folder/"probe.ps1").read_text(),
        (repo/"candidate/mysql_fdw-win32/win32-port.patch").read_bytes()))
    raise SystemExit(not result.wasSuccessful())
