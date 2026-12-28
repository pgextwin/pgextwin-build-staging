"""Local static contract tests; PG18 Windows results require the actual runner."""
import json
import hashlib
import re
import unittest
from pathlib import Path

def canonical_patch(patch_bytes):
    normalized=patch_bytes.replace(b"\r\n",b"\n")
    header=f"blob {len(normalized)}\0".encode("ascii")
    if hashlib.sha1(header+normalized).hexdigest()!="ff2f83e46a5b26f323df9a847ff2f065595ae3b7":
        raise ValueError("Original win32 patch blob mismatch")
    return normalized

def suite(pins_text,workflow,probe,patch_bytes):
    p=json.loads(pins_text)
    class Contract(unittest.TestCase):
        def test_single_frame(self):
            self.assertEqual(p["sdk"]["pgMajor"],18)
            self.assertIn("options: ['18']",workflow)
            self.assertIn("ValidateSet('18')",probe)
            self.assertNotIn("push:",workflow)
            self.assertNotIn("pull_request:",workflow)
            self.assertNotIn("matrix:",workflow)
        def test_fixed_inputs(self):
            self.assertEqual(p["baseline"],{"pr":1773,"head":"9b32730c42ae10f055fe3c33d55dd43c70ebd018","run":52306523517,"pgMajor":17})
            self.assertEqual(p["directInput"]["pr"],1764)
            for key in ["baseline","upstream","hiredis"]:
                field="head" if key=="baseline" else "commit"
                self.assertIn(p[key][field],probe)
            self.assertIn(p["upstream"]["licenseBlob"],probe)
            self.assertIn(p["hiredis"]["licenseBlob"],probe)
            self.assertIn("PG_VERSION_NUM >= 180000",p["upstream"]["pgSupportEvidence"])
            self.assertIn("git -C $up apply --check",probe)
            self.assertIn("candidate/redis_fdw-win32",probe)
        def test_windows_patch_checkout_eol(self):
            canonical=canonical_patch(patch_bytes)
            self.assertNotIn(b"\r\n",canonical)
            self.assertEqual(canonical_patch(canonical.replace(b"\n",b"\r\n")),canonical)
            with self.assertRaises(ValueError):
                canonical_patch(canonical.replace(b"WIN32",b"WIN33",1))
            self.assertIn('.Replace("`r`n","`n")',probe)
            self.assertIn("ff2f83e46a5b26f323df9a847ff2f065595ae3b7",probe)
            self.assertIn("hash-object --no-filters $patchPath",probe)
            self.assertIn("git -C $up apply --check $patchPath",probe)
            self.assertNotIn("--ignore-whitespace",probe)
            self.assertNotIn("--ignore-space-change",probe)
        def test_sdk(self):
            self.assertEqual(p["sdk"],{"pgMajor":18,"version":"18.7","file":"postgresql-18.7-4-windows-x64-binaries.zip","sha256":"c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347","sourcePr":1785,"sourceRun":52322250222})
            self.assertIn(p["sdk"]["file"],probe)
            self.assertIn(p["sdk"]["sha256"],probe)
            self.assertLess(probe.index("$got -cne $sha"),probe.index("Expand-Archive"))
            self.assertIn("PostgreSQL 18.7",probe)
        def test_static_non_tls(self):
            self.assertIn("-DBUILD_SHARED_LIBS=OFF -DENABLE_SSL=OFF",probe)
            self.assertIn("libssl|libcrypto|openssl|hiredis",probe)
            self.assertIn("$receipt.nonTlsStaticDependencies=$true",probe)
            self.assertFalse(p["liveRedisConnectionTested"])
        def test_real_smoke_and_scratch_package(self):
            self.assertIn("LOAD 'redis_fdw';",probe)
            self.assertIn("CREATE EXTENSION redis_fdw;",probe)
            self.assertIn("redis_fdw 2.1",probe)
            self.assertIn("3.0.0|2.1|201|10501",probe)
            self.assertIn("Compress-Archive",probe)
            self.assertIn("Scratch package member inventory mismatch",probe)
            self.assertIn("THIRD-PARTY-NOTICES.txt",probe)
            self.assertIn("licenses/hiredis-COPYING",probe)
        def test_bound_dispatch_and_receipt_only(self):
            self.assertIn("expected_commit:",workflow)
            self.assertIn("contents: read",workflow)
            self.assertIn("$head -cne $ExpectedCommit",probe)
            self.assertIn("$head -cne $env:GITHUB_SHA",probe)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("redis-fdw-pg18-receipt.json",workflow)
            self.assertNotIn("*.zip",workflow)
            self.assertFalse(p["rawUpload"])
            self.assertFalse(p["formalRedistribution"])
            self.assertIn("originalUpload=$false",probe)
            self.assertIn("Remove-Item -LiteralPath $root",probe)
            self.assertIn("if(-not $receipt.cleanup)",probe)
    return unittest.defaultTestLoader.loadTestsFromTestCase(Contract)

if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    repo=folder.parents[1]
    result=unittest.TextTestRunner(verbosity=2).run(suite(
        (folder/"pins.json").read_text(),
        (repo/".github/workflows/redis_fdw-win32-probe.yml").read_text(),
        (folder/"probe.ps1").read_text(),
        (repo/"candidate/redis_fdw-win32/win32-port.patch").read_bytes()))
    raise SystemExit(not result.wasSuccessful())
