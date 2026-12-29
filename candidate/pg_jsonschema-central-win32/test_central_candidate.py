#!/usr/bin/env python3
"""Static actual-input checks; Windows package and SQL execution remain the manual probe."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PROBE = ROOT / "candidate/pg_jsonschema-win32"
C = json.loads((HERE/"central-input.json").read_bytes())
DECL = json.loads((HERE/"extension.template.json").read_bytes())
A = (HERE/"adapter.ps1").read_text()
P = (HERE/"central-placement.ps1").read_text()
NATIVE = (PROBE/"probe.ps1").read_text()

def digest(data): return hashlib.sha256(data).hexdigest()
def blob(data): return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

class Tests(unittest.TestCase):
    def test_fixed_input_and_template(self):
        i=json.loads((PROBE/"input.json").read_bytes())
        self.assertEqual(i["commit"],C["sourceCommit"])
        self.assertEqual(i["lockGitBlob"],C["lockBlob"])
        self.assertEqual(i["expectedLockPackages"],269)
        self.assertEqual(i["tools"]["rust"],C["rust"])
        self.assertEqual(i["pgrxVersion"],C["pgrx"])
        self.assertEqual(blob((HERE/"extension.template.json").read_bytes()),C["templateBlob"])
        self.assertEqual(blob((HERE/"upstream-reference/LICENSE").read_bytes()),C["rootLicenseBlob"])
        self.assertEqual(digest((HERE/"upstream-reference/LICENSE").read_bytes()),C["rootLicenseSha256"])
        self.assertFalse(C["notice"]["persistentBodySupplied"])
        self.assertFalse(C["notice"]["distributionPolicyApproved"])
        self.assertFalse(C["formalPackageReady"])

    def test_adapter_reuses_exact_native_route(self):
        for arg in ("$PgRoot","$UpstreamDir","$BuildOutputDir","$PostgreSqlMajor"):
            self.assertIn(arg,A)
        self.assertLess(A.index("N cargo @('fetch','--locked')"),A.index("CARGO_NET_OFFLINE='true'"))
        self.assertIn("fixed lock SHA/count/bytes mismatch",A)
        self.assertIn("lock changed after fetch",A)
        self.assertIn("lock changed after package",A)
        self.assertIn("'--no-default-features','--features','pg18'",A)
        self.assertIn("8664 machine [(]x64[)]",A)
        self.assertIn("Release",A)
        self.assertIn("central-adapter",NATIVE)
        self.assertNotIn("N cargo @('pgrx','package'",NATIVE)

    def test_original_and_template_placements(self):
        rows=[r for r in DECL["packaging"]["files"] if r["source"]=="buildOutput"]
        self.assertEqual(len(rows),3)
        self.assertEqual({r["destination"] for r in rows},set(C["oldPaths"]))
        self.assertTrue(all(r["targets"]==["install","zip"] and r["path"].startswith("Release/") for r in rows))
        self.assertEqual(C["priorNative"]["zipMembers"],C["priorNative"]["installMembers"]+C["priorNative"]["licenseMembers"])
        self.assertEqual(len(C["inventory"]["possibleNamedPins"]),14)
        self.assertEqual(len({p["name"] for p in C["inventory"]["possibleNamedPins"]}),14)
        self.assertIn("THIRD_PARTY_NOTICES.txt",P)
        self.assertIn("licenses/UPSTREAM-LICENSE",P)
        self.assertIn("historical candidate layout changed",P)
        self.assertIn("persistentAggregateSupplied=$false",P)

    def test_real_k4_and_resolver_connected(self):
        self.assertIn("scripts/verify-license-bytes.py",P)
        self.assertIn("scripts/windows-package.ps1",P)
        self.assertIn("Resolve-WindowsPackage",P)
        self.assertIn("Copy-PackageFiles $plan $PgRoot install",P)
        self.assertIn("Copy-PackageFiles $plan $zipStage zip",P)
        self.assertIn("sameRunnerAggregateSha256",P)
        self.assertLess(NATIVE.index("$r.stage='central-k4-placement'"),NATIVE.index("$r.stage='functional-guarantee'"))
        self.assertIn("-ExistingProbeServer -ExistingProbeDataDir $data",NATIVE)
        self.assertIn("uploaded=$false",NATIVE)
        self.assertIn("cargo @('about','generate','--locked','--offline','--fail'",NATIVE)
        self.assertIn("cargo metadata --locked --offline",NATIVE)
        self.assertIn("lock changed after license inspection",NATIVE)

    def test_existing_contract_validator(self):
        paths={"scripts/verify-license-bytes.py":"k4Blob","scripts/windows-package.ps1":"packageBlob",
               "scripts/validate-test-contract.py":"validatorBlob","schema/test-contract.schema.json":"schemaBlob"}
        for p,k in paths.items():
            self.assertEqual(blob((ROOT/p).read_bytes()),C["existingCommon"][k])
        subprocess.run(["python","-B",str(ROOT/"scripts/validate-test-contract.py"),"--schema",
                        str(ROOT/"schema/test-contract.schema.json"),"--contract",str(PROBE/"tests/test-contract.json"),
                        "--extension-config",str(HERE/"extension.template.json"),"--repository-root",str(PROBE)],check=True)

def measured_upstream(src):
    def git(*argv): return subprocess.check_output(["git","-C",str(src),*argv])
    assert git("rev-parse","HEAD").decode().strip()==C["sourceCommit"]
    data=git("cat-file","blob","HEAD:Cargo.lock")
    assert blob(data)==C["lockBlob"] and digest(data)==C["lockSha256"] and len(data)==C["lockBytes"]
    packages=tomllib.loads(data.decode())["package"]
    assert len(packages)==C["lockPackages"]
    hashes={(p["name"],p["version"]):p.get("checksum") for p in packages}
    for p in C["inventory"]["possibleNamedPins"]:
        name,ver=p["source"].removeprefix("registry:").split("@")
        assert hashes[(name,ver)]==p["archiveSha256"]
    assert git("cat-file","blob","HEAD:LICENSE")== (HERE/"upstream-reference/LICENSE").read_bytes()
    print("Exact fixed lock 269/269, named archive pins 14/14, upstream LICENSE 1/1")
    # Exercise the unchanged K4 verifier using the exact supplied root license (not a generated aggregate).
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);pack=root/"packaging";pack.mkdir();(pack/"licenses").mkdir()
        (pack/"licenses/LICENSE").write_bytes((HERE/"upstream-reference/LICENSE").read_bytes())
        subprocess.run(["git","-C",str(pack),"init","-q"],check=True)
        subprocess.run(["git","-C",str(pack),"config","core.autocrlf","false"],check=True)
        subprocess.run(["git","-C",str(pack),"add","licenses"],check=True)
        subprocess.run(["git","-C",str(pack),"-c","user.name=candidate fixture","-c","user.email=candidate@example.invalid",
                        "-c","commit.gpgsign=false","commit","-qm","Temporary public reference"],check=True)
        pins=root/"pins.json";pins.write_text(json.dumps([{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]))
        result=root/"verified.json"
        subprocess.run(["python","-B",str(ROOT/"scripts/verify-license-bytes.py"),"--license-files",str(pins),
                        "--upstream-dir",str(src),"--packaging-dir",str(pack),"--stage-dir",str(root/"stage"),
                        "--verified-list",str(result)],check=True)
        verified=json.loads(result.read_bytes())
        assert verified["upstreamCommit"]==C["sourceCommit"] and len(verified["licenses"])==1
        assert verified["licenses"][0]["sha256"]==C["rootLicenseSha256"]
        assert (root/"stage/licenses/LICENSE").read_bytes()==(HERE/"upstream-reference/LICENSE").read_bytes()
        print("Existing K4 upstream reference 1/1; aggregate remains same-run only")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--upstream",type=Path)
    a=p.parse_args()
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not result.wasSuccessful(): raise SystemExit(1)
    if a.upstream: measured_upstream(a.upstream.resolve())
