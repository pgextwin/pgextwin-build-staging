import json
import hashlib
import pathlib
import re
import subprocess
import unittest

HERE = pathlib.Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
P = json.loads((HERE / "input.json").read_bytes())
M = json.loads((HERE / "extension.json").read_bytes())
C = json.loads((HERE / "tests/test-contract.json").read_bytes())

class InputTests(unittest.TestCase):
    def test_prior_checkout_byte_pins(self):
        for path, expected in P["priorSourceBlobs"].items():
            raw=(ROOT/path).read_bytes()
            actual=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
            self.assertEqual(actual,expected,path)
        subprocess.run(["git","-C",str(ROOT),"apply","--check",str(HERE/"build-only.patch")],check=True)
    def test_existing_license_bytes(self):
        for m in P["priorTextMembers"]:
            if m["name"] not in {"LICENSE","licenses/hashids.c-LICENSE","THIRD-PARTY-NOTICES.md"}:
                continue
            raw=(ROOT/"extensions/pg_hashids/licenses"/pathlib.PurePosixPath(m["name"]).name).read_bytes()
            self.assertEqual(len(raw),m["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),m["sha256"])
        self.assertEqual(M["license"]["files"][2]["sha256"],P["generatedNoticeSha256"])
    def test_exact_existing_install_and_package_roster(self):
        rows=M["packaging"]["files"]
        self.assertEqual([r["destination"] for r in rows if "install" in r["targets"]],P["installDestinations"])
        self.assertEqual(len(P["installDestinations"]),6)
        self.assertEqual(len(rows)+2,P["expectedCentralZipMembers"])
        self.assertEqual(P["previous"]["zipMembers"]+1,P["expectedCentralZipMembers"])
        self.assertEqual(len(M["license"]["files"]),P["expectedLicenseReferences"])
    def test_existing_functional_scope(self):
        sql=(ROOT/"extensions/pg_hashids/tests/smoke.sql").read_text()
        self.assertEqual([r["id"] for r in C["functionalScenarios"]],P["functionalAssertions"])
        self.assertEqual([r["description"] for r in C["functionalScenarios"]],P["smokeMarkers"])
        self.assertEqual(len(P["smokeMarkers"]),8)
        for marker in P["smokeMarkers"]:
            self.assertIn(marker.split("=")[0]+"=",sql)
        self.assertEqual(M["postgresql"]["majors"],[18])
        self.assertFalse(P["formalInclusion"])
        self.assertFalse(P["formalRedistribution"])
    def test_bundled_license_source_binding(self):
        src=P["bundledLicenseSource"]
        self.assertEqual(src["ref"],"v1.1.3")
        self.assertFalse(src["codeByteIdentical"])
        self.assertEqual(src["comparison"],"word-identical; original line wrapping differs")
        self.assertEqual(M["license"]["files"][1]["sha256"],next(x["sha256"] for x in P["priorTextMembers"] if x["name"]==src["packagePath"]))
        self.assertNotEqual(src["sha256"],M["license"]["files"][1]["sha256"])
    def test_existing_finalizer_compatibility_fields(self):
        values={"version":M["upstream"]["version"],"upstreamRepository":M["upstream"]["repository"],"upstreamRef":P["upstreamRef"],"upstreamCommit":P["sourceCommit"],"pgMajor":P["pgMajor"],"pgTested":P["postgresql"],"architecture":"Windows x64"}
        text="\n".join(x.format_map(values) for x in M["packaging"]["packageInfo"])
        for label,token in {"Upstream repository":"upstreamRepository","Upstream ref":"upstreamRef","Upstream commit":"upstreamCommit","PostgreSQL major":"pgMajor","PostgreSQL tested":"pgTested","Architecture":"architecture"}.items():
            self.assertEqual(re.findall(r"(?m)^"+re.escape(label)+r":\s*(.+?)\s*$",text),[str(values[token])])

    def test_existing_build_only_patch_and_single_frame(self):
        patch=(HERE/"build-only.patch").read_text()
        self.assertIn("CentralBuildOnly",patch)
        self.assertIn("return",patch)
        self.assertIn("common Build owns install",patch)
        flow=(ROOT/".github/workflows/pg_hashids-central-win32-probe.yml").read_text()
        self.assertIn("workflow_dispatch:",flow)
        self.assertNotIn("pull_request:",flow)
        self.assertIn("options: ['18']",flow)
        self.assertIn("scripts/invoke-central-build.ps1",flow)
        self.assertEqual(flow.count("pg_hashids-v1.2.1-pg18-windows-x64.zip"),2)
        self.assertIn("path: ${{ runner.temp }}/pg_hashids-central-receipt.json",flow)
        self.assertNotIn("path: build-overlay/dist",flow)

if __name__=="__main__":
    unittest.main(verbosity=2)
