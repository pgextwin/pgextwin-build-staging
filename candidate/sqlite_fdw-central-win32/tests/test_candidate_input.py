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
            if m["name"] not in {"License","licenses/SQLite-PUBLIC-DOMAIN.txt","THIRD-PARTY-NOTICES.md"}:
                continue
            raw=((HERE/"licenses" if m["name"] in {"THIRD-PARTY-NOTICES.md","licenses/SQLite-PUBLIC-DOMAIN.txt"} else ROOT/"extensions/sqlite_fdw/licenses")/pathlib.PurePosixPath(m["name"]).name).read_bytes()
            self.assertEqual(len(raw),m["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),m["sha256"])
        self.assertEqual(M["license"]["files"][2]["sha256"],P["generatedNoticeSha256"])
        old=(ROOT/"extensions/sqlite_fdw/licenses/SQLite-PUBLIC-DOMAIN.txt").read_bytes()
        actual=(HERE/"licenses/SQLite-PUBLIC-DOMAIN.txt").read_bytes()
        self.assertEqual(old.replace(b"\r\n",b"\n"),actual.replace(b"\r\n",b"\n"))
    def test_exact_existing_install_and_package_roster(self):
        rows=M["packaging"]["files"]
        self.assertEqual([r["destination"] for r in rows if "install" in r["targets"]],P["installDestinations"])
        self.assertEqual(len(P["installDestinations"]),4)
        self.assertEqual(len(rows)+2,P["expectedCentralZipMembers"])
        self.assertEqual(P["previous"]["zipMembers"]+1,P["expectedCentralZipMembers"])
        self.assertEqual(len(M["license"]["files"]),P["expectedLicenseReferences"])
    def test_existing_functional_scope(self):
        sql=(ROOT/"extensions/sqlite_fdw/tests/smoke.sql").read_text()
        self.assertEqual([r["id"] for r in C["functionalScenarios"]],P["functionalAssertions"])
        self.assertEqual([r["description"] for r in C["functionalScenarios"]],P["smokeMarkers"])
        self.assertEqual(len(P["smokeMarkers"]),8)
        for marker in P["smokeMarkers"]:
            self.assertIn(marker.split("=")[0]+"=",sql)
        self.assertEqual(M["postgresql"]["majors"],[18])
        self.assertFalse(P["formalInclusion"])
        self.assertFalse(P["formalRedistribution"])
    def test_existing_chain_static_link_and_source_zip_scope(self):
        self.assertEqual(M["packaging"]["sqlInstallPath"],["1.0","1.1"])
        rows=M["packaging"]["files"]
        for target in ("install","zip"):
            names={x["destination"] for x in rows if target in x["targets"]}
            self.assertTrue({"share/extension/sqlite_fdw.control","share/extension/sqlite_fdw--1.0.sql","share/extension/sqlite_fdw--1.0--1.1.sql"}<=names)
            self.assertEqual({x for x in names if x.lower().endswith((".exe",".dll"))},{"lib/sqlite_fdw.dll"})
        self.assertEqual({x["destination"] for x in rows if x["destination"].startswith("source/")},{"source/sqlite_fdw-2.5.0-source.zip","source/sqlite-amalgamation-3460000.zip"})
        self.assertTrue(P["sqlite"]["staticLink"])
        self.assertFalse(P["upstreamDeclaredPg18Support"])
        self.assertFalse(P["formalLinkModeApproved"])
    def test_existing_finalizer_fields(self):
        values={"version":M["upstream"]["version"],"upstreamRepository":M["upstream"]["repository"],"upstreamRef":P["upstreamRef"],"upstreamCommit":P["sourceCommit"],"pgMajor":18,"pgTested":P["postgresql"],"architecture":"Windows x64"}
        text="\n".join(x.format_map(values) for x in M["packaging"]["packageInfo"])
        for label, token in {"Upstream repository":"upstreamRepository","Upstream ref":"upstreamRef","Upstream commit":"upstreamCommit","PostgreSQL major":"pgMajor","PostgreSQL tested":"pgTested","Architecture":"architecture"}.items():
            self.assertEqual(re.findall(r"(?m)^"+re.escape(label)+r":\s*(.+?)\s*$",text),[str(values[token])])
    def test_historical_notice_regeneration(self):
        original=(ROOT/"extensions/sqlite_fdw/build-candidate.ps1").read_text()
        body=re.search(r'\$notice = @"\n(.*?)\n"@',original,re.S).group(1)
        values={"Version":"2.5.0","ExpectedCommit":P["sourceCommit"],"ExpectedTree":P["sourceTree"],"pgVersion":"PostgreSQL 18.7","SqliteVersion":"3.46.0","SqliteUrl":P["sqlite"]["amalgamationUrl"],"SqliteZipSha256":P["sqlite"]["sha256"]}
        text=re.sub(r'\$([A-Za-z][A-Za-z0-9]*)',lambda m:values[m.group(1)],body)
        self.assertEqual(text.replace("\n","\r\n").encode(),(HERE/"licenses/THIRD-PARTY-NOTICES.md").read_bytes())
    def test_existing_build_only_patch_and_single_frame(self):
        patch=(HERE/"build-only.patch").read_text()
        self.assertIn("CentralBuildOnly",patch)
        self.assertIn("return",patch)
        self.assertIn("common Build owns install",patch)
        flow=(ROOT/".github/workflows/sqlite-fdw-central-win32-probe.yml").read_text()
        self.assertIn("workflow_dispatch:",flow)
        self.assertNotIn("pull_request:",flow)
        self.assertIn("options: ['18']",flow)
        self.assertIn("scripts/invoke-central-build.ps1",flow)
        self.assertEqual(flow.count("sqlite_fdw-v2.5.0-pg18-windows-x64.zip"),2)
        self.assertIn("path: ${{ runner.temp }}/sqlite_fdw-central-receipt.json",flow)
        self.assertNotIn("path: build-overlay/dist",flow)

if __name__=="__main__":
    unittest.main(verbosity=2)
