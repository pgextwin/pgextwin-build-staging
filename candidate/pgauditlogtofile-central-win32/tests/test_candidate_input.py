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
            if m["name"] not in {"LICENSE","COPYING","NOTICE.md","THIRD-PARTY-NOTICES.md","licenses/LZ4-LIB-LICENSE.txt","licenses/LZ4-LICENSE.txt","licenses/ZLIB-LICENSE.txt","licenses/ZSTD-LICENSE.txt"}:
                continue
            raw=((ROOT/"extensions/pgauditlogtofile/licenses" if m["name"] in {"LICENSE","COPYING"} else HERE/"licenses")/pathlib.PurePosixPath(m["name"]).name).read_bytes()
            self.assertEqual(len(raw),m["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),m["sha256"])
        notice=next(x for x in M["license"]["files"] if x["repositoryPath"]=="licenses/THIRD-PARTY-NOTICES.md")
        self.assertEqual(notice["sha256"],P["generatedNoticeSha256"])
        for filename in ("LZ4-LIB-LICENSE.txt","LZ4-LICENSE.txt","ZLIB-LICENSE.txt","ZSTD-LICENSE.txt"):
            old=(ROOT/"extensions/pgauditlogtofile/licenses"/filename).read_bytes()
            new=(HERE/"licenses"/filename).read_bytes()
            self.assertEqual(old.replace(b"\r\n",b"\n"),new.replace(b"\r\n",b"\n"))
    def test_exact_existing_install_and_package_roster(self):
        rows=M["packaging"]["files"]
        self.assertEqual([r["destination"] for r in rows if "install" in r["targets"]],P["installDestinations"])
        self.assertEqual(len(P["installDestinations"]),10)
        self.assertEqual(len(rows)+2,P["expectedCentralZipMembers"])
        self.assertEqual(P["previous"]["zipMembers"]+1,P["expectedCentralZipMembers"])
        self.assertEqual(len(M["license"]["files"]),P["expectedLicenseReferences"])
    def test_existing_functional_scope(self):
        sql=(ROOT/"extensions/pgauditlogtofile/tests/smoke.sql").read_text()
        self.assertEqual([r["id"] for r in C["functionalScenarios"]],P["functionalAssertions"])
        self.assertEqual([r["description"] for r in C["functionalScenarios"]],P["smokeMarkers"])
        self.assertEqual(len(P["smokeMarkers"]),11)
        for marker in P["smokeMarkers"]:
            if not marker.startswith("compression_"): self.assertIn(marker.split("=")[0]+"=",sql)
        self.assertEqual(M["postgresql"]["majors"],[18])
        self.assertFalse(P["formalInclusion"])
        self.assertFalse(P["formalRedistribution"])
    def test_existing_finalizer_fields_preload_and_nonredistribution(self):
        values={"version":M["upstream"]["version"],"upstreamRepository":M["upstream"]["repository"],"upstreamRef":P["upstreamRef"],"upstreamCommit":P["sourceCommit"],"pgMajor":18,"pgTested":P["postgresql"],"architecture":"Windows x64"}
        text="\n".join(x.format_map(values) for x in M["packaging"]["packageInfo"])
        for label,token in {"Upstream repository":"upstreamRepository","Upstream ref":"upstreamRef","Upstream commit":"upstreamCommit","PostgreSQL major":"pgMajor","PostgreSQL tested":"pgTested","Architecture":"architecture"}.items():
            self.assertEqual(re.findall(r"(?m)^"+re.escape(label)+r":\s*(.+?)\s*$",text),[str(values[token])])
        self.assertEqual(C["runtimeRequirements"]["preload"],"shared")
        self.assertTrue(C["runtimeRequirements"]["backgroundWorker"])
        self.assertEqual(C["coverage"]["backgroundWorker"],"not-covered")
        self.assertFalse(P["realPgAuditCombined"])
        self.assertFalse(P["compression"]["redistributed"])
        self.assertEqual({x["destination"] for x in M["packaging"]["files"] if x["destination"].endswith(".dll")},{"lib/pgauditlogtofile.dll"})
    def test_existing_notice_templates_exact(self):
        original=(ROOT/"extensions/pgauditlogtofile/build-candidate.ps1").read_text()
        values={"Version":"1.8.7","ControlVersion":"1.8","ExpectedCommit":P["sourceCommit"],"ExpectedTree":P["sourceTree"],"pgVersion":"PostgreSQL 18.7","PgMajor":"18","zlibDll":"zlib1.dll","lz4Dll":"liblz4.dll","zstdDll":"libzstd.dll"}
        for variable,filename in [("notice","NOTICE.md"),("thirdParty","THIRD-PARTY-NOTICES.md")]:
            body=re.search(rf'\${variable} = @"\n(.*?)\n"@',original,re.S).group(1)
            text=re.sub(r'\$([A-Za-z][A-Za-z0-9]*)',lambda match:values[match.group(1)],body)
            self.assertEqual(text.replace("\n","\r\n").encode(),(HERE/"licenses"/filename).read_bytes())
    def test_existing_build_only_patch_and_single_frame(self):
        patch=(HERE/"build-only.patch").read_text()
        self.assertIn("CentralBuildOnly",patch)
        self.assertIn("return",patch)
        self.assertIn("common Build owns install",patch)
        flow=(ROOT/".github/workflows/pgauditlogtofile-central-win32-probe.yml").read_text()
        self.assertIn("workflow_dispatch:",flow)
        self.assertNotIn("pull_request:",flow)
        self.assertIn("options: ['18']",flow)
        self.assertIn("scripts/invoke-central-build.ps1",flow)
        self.assertEqual(flow.count("pgauditlogtofile-v1.8.7-pg18-windows-x64.zip"),2)
        self.assertIn("path: ${{ runner.temp }}/pgauditlogtofile-central-receipt.json",flow)
        self.assertNotIn("path: build-overlay/dist",flow)

if __name__=="__main__":
    unittest.main(verbosity=2)
