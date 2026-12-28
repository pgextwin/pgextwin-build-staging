import json
import hashlib
import re
import unittest
from pathlib import Path

def canonical_patch(patch_bytes):
    normalized=patch_bytes.replace(b"\r\n",b"\n")
    header=f"blob {len(normalized)}\0".encode("ascii")
    if hashlib.sha1(header+normalized).hexdigest()!="e776510ab3f0d5857c4f4fae94dd3a936feb20b8":
        raise ValueError("Original win32 patch blob mismatch")
    return normalized

def suite(pins_text, workflow, probe, patch_bytes):
    p = json.loads(pins_text)
    class Contract(unittest.TestCase):
        def test_bound_single_frame(self):
            self.assertEqual(p["sdk"]["pgMajor"], 19)
            self.assertIn("options: ['19']", workflow)
            self.assertIn("ValidateSet('19')", probe)
            self.assertIn("$head -cne $ExpectedCommit", probe)
            self.assertIn("$head -cne $env:GITHUB_SHA", probe)
            for event in ("push:", "pull_request:", "matrix:"):
                self.assertNotIn(event, workflow)
        def test_fixed_sources(self):
            self.assertEqual(p["baseline"], {"pr":1766,"head":"c6255f57646dd13b01b44bdadbe5b0b37707ebaf","run":52314614712,"pgMajor":17})
            self.assertEqual(p["directInput"]["pr"],1764)
            self.assertEqual(p["followOnBaseline"], {"pr":1814,"head":"b3e45f12a0e80eb05cf048a776316313a65e3009","run":52355614211,"pgMajor":18})
            self.assertIn(p["followOnBaseline"]["head"],probe)
            self.assertIn("PG18 success candidate baseline changed",probe)
            self.assertEqual(p["latestSuccessfulBaseline"], {"pr":1819,"head":"164e2e1e3345c2556fc755a03b0b603ec324f58b","run":52357899477,"pgMajor":16})
            self.assertIn(p["latestSuccessfulBaseline"]["head"],probe)
            self.assertIn("PG16 success candidate baseline changed",probe)
            self.assertEqual(p["finalFollowOnBaseline"], {"pr":1826,"head":"f177a8907d1b0f2864fb043a4f9fb4434b242eed","run":52359575888,"pgMajor":15})
            self.assertIn(p["finalFollowOnBaseline"]["head"],probe)
            self.assertIn("PG15 success candidate baseline changed",probe)
            self.assertIn(19,p["remainingFrameSource"]["declaredFrames"])
            self.assertEqual(p["sdk"]["sourcePr"],1791)
            self.assertEqual(p["sdk"]["sourceRun"],52338106660)
            self.assertIn(19,p["upstream"]["supportedMajor"])
            for key in ["commit","licenseBlob"]:
                self.assertIn(p["upstream"][key],probe)
                for dep in p["dependencies"]:
                    self.assertIn(dep[key],probe)
            self.assertIn(p["dependencies"][0]["noticesBlob"],probe)
            self.assertIn("hash-object --no-filters",probe)
            self.assertLess(probe.index("config core.eol lf"),probe.index("checkout --detach"))
            self.assertIn("candidate/mongo_fdw-win32",probe)
            self.assertIn("git -C $up apply --check",probe)
        def test_windows_patch_checkout_eol(self):
            canonical=canonical_patch(patch_bytes)
            self.assertNotIn(b"\r\n",canonical)
            self.assertEqual(canonical_patch(canonical.replace(b"\n",b"\r\n")),canonical)
            with self.assertRaises(ValueError):
                canonical_patch(canonical+b"mutation")
            self.assertIn('.Replace("`r`n","`n")',probe)
            self.assertIn("e776510ab3f0d5857c4f4fae94dd3a936feb20b8",probe)
            self.assertIn("hash-object --no-filters $patchPath",probe)
            self.assertIn("git -C $up apply --check $patchPath",probe)
            self.assertNotIn("--ignore-whitespace",probe)
            self.assertNotIn("--ignore-space-change",probe)
        def test_sdk(self):
            self.assertEqual(p["sdk"]["sha256"],"bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff")
            self.assertIn(p["sdk"]["file"],probe)
            self.assertIn(p["sdk"]["sha256"],probe)
            self.assertLess(probe.index("$got -cne $sha"),probe.index("Expand-Archive"))
            self.assertIn("PostgreSQL 19.0",probe)
        def test_dynamic_schannel(self):
            for text in ["-DBUILD_SHARED_LIBS=ON","-DENABLE_SSL=WINDOWS","-DENABLE_STATIC=OFF","$receipt.dynamicDependencies=$true","$receipt.tlsMode='Schannel'","mongoc-1.0.dll","bson-1.0.dll","json-c.dll","Secur32.dll","CRYPT32.dll","Unexpected OpenSSL DLL dependency"]:
                self.assertIn(text,probe)
        def test_smoke_and_package(self):
            for text in ["CREATE EXTENSION mongo_fdw;","LOAD 'mongo_fdw';","mongo_fdw 1.1","Compress-Archive","Scratch package member inventory mismatch","Archive member hash mismatch","licenses/mongo-c-driver-THIRD_PARTY_NOTICES","licenses/mongo_fdw-LICENSE","licenses/json-c-COPYING"]:
                self.assertIn(text,probe)
            self.assertFalse(p["liveMongoConnectionTested"])
        def test_receipt_cleanup(self):
            self.assertIn("contents: read",workflow)
            self.assertEqual(len(re.findall(r"\buses:",workflow)),2)
            for action in re.findall(r"uses:\s+([^\s]+)",workflow):
                self.assertRegex(action,r"@[0-9a-f]{40}$")
            self.assertIn("mongo-fdw-pg19-receipt.json",workflow)
            self.assertNotIn("*.zip",workflow)
            for text in ["originalUpload=$false","formalRedistribution=$false","Remove-Item -LiteralPath $root","if(-not $receipt.cleanup)","Where-Object {$_.Path -eq $postgresPath}"]:
                self.assertIn(text,probe)
            self.assertFalse(p["originalUpload"])
            self.assertFalse(p["formalRedistribution"])
    return unittest.defaultTestLoader.loadTestsFromTestCase(Contract)

if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    repo=folder.parents[1]
    results=unittest.TextTestRunner(verbosity=2).run(suite(
        (folder/"pins.json").read_text(),
        (repo/".github/workflows/mongo_fdw-win32-probe.yml").read_text(),
        (folder/"probe.ps1").read_text(),
        (repo/"candidate/mongo_fdw-win32/win32-port.patch").read_bytes()))
    raise SystemExit(not results.wasSuccessful())
