"""Local static contract tests; PG18 Windows results require the actual runner."""
import json
import hashlib
import re
import unittest
from pathlib import Path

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
            self.assertEqual(p["baseline"],{"pr":1774,"head":"ed17918f44c7dce2e0e4447c40f53e55b65f86b0","run":52306532457,"pgMajor":17})
            self.assertEqual(p["directInput"]["pr"],1764)
            for key in ["baseline","upstream","lz4","zstd"]:
                field="head" if key=="baseline" else "commit"
                self.assertIn(p[key][field],probe)
            self.assertIn(p["upstream"]["licenseBlob"],probe)
            self.assertIn(p["lz4"]["licenseBlob"],probe)
            for vendor in p["vendored"]:
                self.assertIn(vendor["commit"],probe)
            self.assertIn(p["curl"]["tarSha256"],probe)
            self.assertIn(p["curl"]["copyingSha256"],probe)
            self.assertIn("PG_VERSIONS ?= 19,18,17,16,15,14",p["upstream"]["pgSupportEvidence"])
            self.assertIn("git -C $up apply --check",probe)
            self.assertIn("candidate/pg_clickhouse-win32",probe)
        def test_full_git_pins(self):
            for key in ("upstream","lz4","zstd"):
                self.assertRegex(p[key]["commit"],r"^[0-9a-f]{40}$")
            for vendor in p["vendored"]:
                self.assertRegex(vendor["commit"],r"^[0-9a-f]{40}$")
            # Successful PG17 Run 52306532457 measured this exact full commit.
            self.assertEqual(p["zstd"]["commit"],"916e8e70b33317d469a41ee837e47317807815c8")
            self.assertIn("916e8e70b33317d469a41ee837e47317807815c8",probe)
            self.assertNotIn("916e8e70b33317d469a41ee837e47317815c8",probe)
        def test_sdk(self):
            self.assertEqual(p["sdk"],{"pgMajor":18,"version":"18.7","file":"postgresql-18.7-4-windows-x64-binaries.zip","sha256":"c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347","sourcePr":1785,"sourceRun":52322250222})
            self.assertIn(p["sdk"]["file"],probe)
            self.assertIn(p["sdk"]["sha256"],probe)
            self.assertLess(probe.index("$got -cne $sha"),probe.index("Expand-Archive"))
            self.assertIn("PostgreSQL 18.7",probe)
        def test_static_schannel_profile(self):
            self.assertIn("-DCURL_USE_SCHANNEL=ON",probe)
            self.assertIn("-DCURL_USE_OPENSSL=OFF",probe)
            self.assertIn("-DBUILD_STATIC_LIBS=ON",probe)
            self.assertIn("-DZSTD_BUILD_STATIC=ON",probe)
            self.assertIn("unexpected OpenSSL/curl/lz4/zstd DLL dependency",probe)
            self.assertIn("$receipt.httpSchannelProfile=$true",probe)
            self.assertIn("$receipt.staticNoOpenSsl=$true",probe)
            self.assertFalse(p["nativeDriverTlsSupported"])
            self.assertFalse(p["nativeTlsFallback"])
            self.assertFalse(p["liveClickHouseConnectionTested"])
        def test_original_patch_transport_and_native_tls_boundary(self):
            normalized=patch_bytes.replace(b"\r\n",b"\n")
            digest=hashlib.sha1(f"blob {len(normalized)}\0".encode()+normalized).hexdigest()
            self.assertEqual(digest,p["patchBlob"])
            self.assertIn(p["patchBlob"],probe)
            self.assertIn("hash-object --no-filters $patchPath",probe)
            self.assertNotIn("--ignore-whitespace",probe)
            self.assertIn(b"secure native (binary) connections are not",normalized)
            self.assertIn(b"Use the HTTP driver (libcurl with Windows Schannel) for TLS",normalized)
            self.assertIn(b"a secure native connection to plaintext",normalized)
        def test_real_smoke_and_scratch_package(self):
            self.assertIn("LOAD 'pg_clickhouse';",probe)
            self.assertIn("CREATE EXTENSION pg_clickhouse;",probe)
            self.assertIn("pg_clickhouse 0.11",probe)
            self.assertIn("SELECT pgch_version();",probe)
            self.assertIn("0.11.1",probe)
            self.assertIn("Compress-Archive",probe)
            self.assertIn("Scratch package member inventory mismatch",probe)
            self.assertIn("THIRD-PARTY-NOTICES.txt",probe)
            self.assertIn("licenses/pg_clickhouse-LICENSE.md",probe)
            self.assertIn("licenses/pg-clickhouse-c-LICENSE",probe)
            self.assertIn("licenses/clickhouse-c-LICENSE",probe)
            self.assertIn("licenses/curl-COPYING",probe)
            self.assertIn("licenses/LZ4-LICENSE",probe)
            self.assertIn("licenses/Zstandard-LICENSE",probe)
        def test_bound_dispatch_and_receipt_only(self):
            self.assertIn("expected_commit:",workflow)
            self.assertIn("contents: read",workflow)
            self.assertIn("$head -cne $ExpectedCommit",probe)
            self.assertIn("$head -cne $env:GITHUB_SHA",probe)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("pg-clickhouse-pg18-receipt.json",workflow)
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
        (repo/".github/workflows/pg_clickhouse-win32-probe.yml").read_text(),
        (folder/"probe.ps1").read_text(),
        (repo/"candidate/pg_clickhouse-win32/win32-port.patch").read_bytes()))
    raise SystemExit(not result.wasSuccessful())
