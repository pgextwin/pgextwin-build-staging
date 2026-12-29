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
            if m["name"] not in {"LICENSE","THIRD-PARTY-NOTICES.md"}:
                continue
            raw=(ROOT/"extensions/hll/licenses"/m["name"]).read_bytes()
            self.assertEqual(len(raw),m["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),m["sha256"])
        self.assertEqual(M["license"]["files"][1]["sha256"],P["generatedNoticeSha256"])
    def test_exact_existing_install_and_package_roster(self):
        rows=M["packaging"]["files"]
        self.assertEqual([r["destination"] for r in rows if "install" in r["targets"]],P["installDestinations"])
        self.assertEqual(len(P["installDestinations"]),14)
        self.assertEqual(len(rows)+2,P["expectedCentralZipMembers"])
        self.assertEqual(P["previous"]["zipMembers"]+1,P["expectedCentralZipMembers"])
        self.assertEqual(len(M["license"]["files"]),P["expectedLicenseReferences"])
    def test_existing_postgresql_install_chain(self):
        # Existing central windows-package.ps1 accepts the upstream base/update
        # sequence through packaging.sqlInstallPath; hll has no 2.21.sql.
        path=M["packaging"]["sqlInstallPath"]
        self.assertEqual(path,[f"2.{v}" for v in range(10,22)])
        self.assertEqual(path[-1],M["packaging"]["sqlVersion"])
        self.assertEqual(len(path),len(set(path)))
        prefix="share/extension/hll--"
        scripts={prefix+path[0]+".sql"}
        scripts.update(prefix+a+"--"+b+".sql" for a,b in zip(path,path[1:]))
        self.assertEqual(len(scripts),12)
        self.assertEqual(scripts,{x["name"] for x in P["priorTextMembers"] if x["name"].endswith(".sql")})
        rows=M["packaging"]["files"]
        for target in ("install","zip"):
            selected={r["destination"] for r in rows if target in r["targets"]}
            self.assertIn("share/extension/hll.control",selected)
            self.assertEqual(scripts,{x for x in selected if x.endswith(".sql")})
            self.assertNotIn(prefix+"2.21.sql",selected)
    def test_existing_finalizer_compatibility_fields(self):
        # Existing fixed Build: finalize-package.ps1 lines 337-342,
        # Get-PackageTokens/Get-PackageFinalizerInputs in windows-package.ps1.
        tokens={"version":M["upstream"]["version"],"upstreamRepository":M["upstream"]["repository"],
                "upstreamRef":P["upstreamRef"],"upstreamCommit":P["sourceCommit"],
                "pgMajor":P["pgMajor"],"pgTested":P["postgresql"],"architecture":"Windows x64"}
        text="\n".join(x.format_map(tokens) for x in M["packaging"]["packageInfo"])
        fields={"Upstream repository":tokens["upstreamRepository"],"Upstream ref":tokens["upstreamRef"],
                "Upstream commit":tokens["upstreamCommit"],"PostgreSQL major":str(tokens["pgMajor"]),
                "PostgreSQL tested":tokens["pgTested"],"Architecture":tokens["architecture"]}
        for label, expected in fields.items():
            found=re.findall(r"(?m)^"+re.escape(label)+r":\s*(.+?)\s*$",text)
            self.assertEqual(found,[expected],label)
    def test_existing_functional_scope(self):
        sql=(ROOT/"extensions/hll/tests/smoke.sql").read_text()
        self.assertEqual([r["id"] for r in C["functionalScenarios"]],P["functionalAssertions"])
        self.assertEqual([r["description"] for r in C["functionalScenarios"]],P["smokeMarkers"])
        self.assertEqual(len(P["smokeMarkers"]),7)
        for marker in P["smokeMarkers"]:
            self.assertIn(marker.split("=")[0]+"=",sql)
        self.assertEqual(M["postgresql"]["majors"],[18])
        self.assertFalse(P["formalInclusion"])
        self.assertFalse(P["formalRedistribution"])
    def test_existing_build_only_patch_and_single_frame(self):
        patch=(HERE/"build-only.patch").read_text()
        self.assertIn("CentralBuildOnly",patch)
        self.assertIn("return",patch)
        self.assertIn("common Build owns install",patch)
        flow=(ROOT/".github/workflows/hll-central-win32-probe.yml").read_text()
        self.assertIn("workflow_dispatch:",flow)
        self.assertNotIn("pull_request:",flow)
        self.assertIn("options: ['18']",flow)
        self.assertIn("scripts/invoke-central-build.ps1",flow)
        self.assertEqual(flow.count("hll-v2.21-pg18-windows-x64.zip"),2)
        self.assertIn("path: ${{ runner.temp }}/hll-central-receipt.json",flow)
        self.assertNotIn("path: build-overlay/dist",flow)

if __name__=="__main__":
    unittest.main(verbosity=2)
