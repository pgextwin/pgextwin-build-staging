import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / "input.json").read_text(encoding="utf-8"))
WORKFLOW = ROOT.parents[1] / ".github/workflows/parquet_fdw-pg17-win32-probe.yml"


class CandidateInputs(unittest.TestCase):
    def test_exact_source_and_patch(self):
        patch = (ROOT / "windows-port.patch").read_bytes()
        self.assertEqual(hashlib.sha256(patch).hexdigest(), SPEC["patch"]["sha256"])
        names = re.findall(rb"^diff --git a/(\S+) b/\1$", patch, re.M)
        self.assertEqual({n.decode() for n in names}, set(SPEC["patch"]["postSha256"]))
        self.assertEqual(SPEC["upstreamCommit"], "086e567bdb0f2ce33602e9d290172c93e5053988")
        self.assertEqual(len(SPEC["source"]["blobs"]), 14)
        self.assertTrue(all(re.fullmatch("[0-9a-f]{40}", v) for v in SPEC["source"]["blobs"].values()))

    def test_patch_commands_preserve_pinned_lf(self):
        script = (ROOT / "probe.ps1").read_text(encoding="utf-8")
        calls = [line.strip() for line in script.splitlines()
                 if "Invoke-Checked 'git'" in line and "'apply'" in line]
        self.assertEqual(len(calls), 3)
        for line in calls:
            self.assertIn("'core.autocrlf=false'", line)
            self.assertIn("'core.eol=lf'", line)
        self.assertIn("Match-Sha256 (Join-Path $src $entry.Name) $entry.Value", script)

    def test_upstream_patch_license(self):
        body = (ROOT / "UPSTREAM-PATCH-LICENSE.txt").read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
        self.assertEqual(blob, SPEC["source"]["blobs"]["LICENSE.md"])

    def test_fixed_sdk(self):
        self.assertEqual(SPEC["sdk"]["version"], "17.12")
        self.assertEqual(SPEC["sdk"]["peMachine"], "0x8664")
        self.assertEqual(len(SPEC["sdk"]["members"]), 5)
        self.assertTrue(all(re.fullmatch("[0-9a-f]{64}", h) for h in SPEC["sdk"]["members"].values()))

    def test_fixed_vcpkg_plan(self):
        registry = SPEC["registry"]
        self.assertEqual(registry["commit"], "3508985146f1b1d248c67ead13f8f54be5b4f5da")
        self.assertEqual(registry["installSpec"], "arrow[core,parquet,filesystem]:x64-windows")
        self.assertEqual(registry["crtLinkage"], "dynamic")
        self.assertEqual(registry["libraryLinkage"], "dynamic")
        by_name = {p["name"]: p for p in registry["ports"]}
        self.assertEqual(len(by_name), len(registry["ports"]))
        self.assertEqual(len(by_name), 80)
        self.assertEqual(by_name["arrow"]["version"], "17.0.0")
        self.assertTrue(all(re.fullmatch("[0-9a-f]{64}", p["manifestSha256"]) for p in by_name.values()))
        self.assertEqual([p["name"] for p in by_name.values() if not p["license"]], ["snappy"])
        self.assertEqual(by_name["snappy"]["supplementaryOriginalLicense"]["designation"], "BSD-3-Clause")

    def test_host_pkgconfig_is_separately_pinned(self):
        host = SPEC["registry"]["hostPkgConfig"]
        self.assertEqual(host["originalUnavailable"]["run"], 52410447151)
        self.assertEqual(host["replacement"]["version"], "2.3.0")
        self.assertEqual(host["replacement"]["bytes"], 87800)
        self.assertEqual(host["replacement"]["machine"], "0x8664")
        self.assertRegex(host["originalUnavailable"]["sha512"], "^[0-9a-f]{128}$")
        self.assertRegex(host["replacement"]["sha512"], "^[0-9a-f]{128}$")
        self.assertNotEqual(host["originalUnavailable"]["sha512"], host["replacement"]["sha512"])
        self.assertEqual(len(SPEC["registry"]["ports"]), 80)
        self.assertNotIn("pkgconf", [p["name"] for p in SPEC["registry"]["ports"]])
        script = (ROOT / "probe.ps1").read_text(encoding="utf-8")
        self.assertIn("Download-Pinned $hostPin $hostArchive 'SHA512'", script)
        self.assertIn("$env:PKG_CONFIG", script)
        self.assertIn("$env:VCPKG_KEEP_ENV_VARS", script)
        self.assertIn("Match-Sha256 (Join-Path $hostRoot $entry.Name) $entry.Value", script)

    def test_native_build_definition(self):
        cm = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
        for f in ("common.cpp", "reader.cpp", "exec_state.cpp", "parquet_impl.cpp", "parquet_fdw.c"):
            self.assertIn("/src/" + f, cm)
        self.assertIn("Arrow::arrow_shared", cm)
        self.assertIn("Parquet::parquet_shared", cm)
        self.assertIn("MultiThreadedDLL", cm)
        self.assertIn("postgres.lib", cm)

    def test_read_only_workflow(self):
        wf = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", wf)
        self.assertIn("expected_commit:", wf)
        self.assertIn("contents: read", wf)
        self.assertNotIn("\n  push:", wf)
        actions = re.findall(r"uses:\s+([^\s]+)", wf)
        self.assertEqual(len(actions), 2)
        self.assertTrue(all(re.fullmatch(r"[^@]+@[0-9a-f]{40}", a) for a in actions))
        self.assertIn("parquet-fdw-pg17-receipt.json", wf)

    def test_no_formal_claim(self):
        self.assertIs(SPEC["candidateOnly"], True)
        for name in ("formalDependencySelection", "redistributionNoticeComplete", "originalUpload"):
            self.assertIs(SPEC[name], False)
        self.assertIsNone(SPEC["localCheck"]["windowsRun"])
        self.assertEqual(SPEC["localCheck"]["candidateSyntaxPass"], 5)
        self.assertEqual(SPEC["localCheck"]["fixtureRows"], 2)


if __name__ == "__main__":
    unittest.main()
