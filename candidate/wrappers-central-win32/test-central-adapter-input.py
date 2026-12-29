#!/usr/bin/env python3
"""Actual fixed input and unchanged Build-interface tests; no Windows claim."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, re, subprocess, sys, tempfile, unittest
ROOT=Path(__file__).resolve().parent
M=json.loads((ROOT/"extension.template.json").read_text())
I=json.loads((ROOT/"adapter-input.json").read_text())
K=json.loads((ROOT/"k4-auth0-pg18-input.json").read_text())
A=(ROOT/"adapter.ps1").read_text()
D=(ROOT/"central-probe.ps1").read_text()
S=(ROOT/"tests/smoke-test.ps1").read_text()
B=U=None
def git(r,*args): return subprocess.check_output(["git","-C",str(r),*args])
def blob(x): return hashlib.sha1(f"blob {len(x)}\0".encode()+x).hexdigest()
def sha(x): return hashlib.sha256(x).hexdigest()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec)
    sys.modules[name]=mod; spec.loader.exec_module(mod); return mod

class Tests(unittest.TestCase):
    def test_actual_build_pins(self):
        self.assertEqual(git(B,"rev-parse","HEAD").decode().strip(),K["existingK4"]["buildBase"])
        for p,h in [
            ("scripts/central-package.py","6c85c00d5ae879c0b7b33841d3126a5dd0839c31"),
            ("scripts/pgrx-build.ps1","53f041982d61b289f373c4adc612f03ff9b0a1c4"),
            ("scripts/resolve-matrix.ps1",K["existingK4"]["resolverBlob"]),
            ("scripts/windows-package.ps1",K["existingK4"]["packageResolverBlob"]),
            ("scripts/verify-license-bytes.py",K["existingK4"]["verifierBlob"]),
            ("metadata/postgresql.json","062ef4d2fea0e0641e89a36cfaa8ef438b66242d")]:
            self.assertEqual(blob(git(B,"show","HEAD:"+p)),h)
            self.assertEqual(blob((B/p).read_bytes()),h)
    def test_source_lock_and_toolchain(self):
        self.assertEqual(git(U,"rev-parse","HEAD").decode().strip(),I["commit"])
        lock=git(U,"show","HEAD:Cargo.lock")
        self.assertEqual(blob(lock),I["lockGitBlob"])
        self.assertEqual(sha(lock),K["source"]["lockSha256"])
        self.assertEqual(len(re.findall(rb"(?m)^\[\[package\]\]$",lock)),1010)
        for p,h in [(I["manifestPath"],I["manifestGitBlob"]),("Cargo.toml",I["rootManifestGitBlob"]),(I["controlPath"],I["controlGitBlob"]),(I["fixture"]["sourcePath"],I["fixture"]["sourceGitBlob"]),(I["fixture"]["upstreamTestPath"],I["fixture"]["upstreamTestBlob"])]+[(e["path"],e["gitBlob"]) for e in I["localManifests"]]:
            self.assertEqual(blob(git(U,"show","HEAD:"+p)),h)
        self.assertEqual(M["build"]["toolchain"],{"kind":"pgrx","pgrxVersion":I["pgrxVersion"],"rustToolchain":I["tools"]["rust"]})
    def test_four_exact_casts(self):
        edits=re.findall(r"@\{before='([^']+)';after='([^']+)'\}",A)
        self.assertEqual(len(edits),4)
        for p,subset,pre,post in [
            ("supabase-wrappers/src/import_foreign_schema.rs",edits[:3],"a3f7b31a538b11c8d9d12ffe06a6fb39a012596b","7d47c55495522c226632414ff8218553d9750f4dc87f307decbaa59629910f27"),
            ("supabase-wrappers/src/sort.rs",edits[3:],"6d008ddb0b93cacb0d9ddea4a5a7c3a32a6f0bf2","3ec22c95f6d63904eaeb034458d976b1ef224353a2aaaeed31ff892b80fe6c5c")]:
            original=git(U,"show","HEAD:"+p); self.assertEqual(blob(original),pre); data=original.decode()
            for before,after in subset:
                self.assertEqual(data.count(before),1); data=data.replace(before,after)
            self.assertEqual(sha(data.encode()),post)
            for before,after in reversed(subset):
                self.assertEqual(data.count(after),1); data=data.replace(after,before)
            self.assertEqual(data.encode(),original)
    def test_k4_source_projection(self):
        mod=load("materializer",ROOT/"materialize-k4.py")
        with tempfile.TemporaryDirectory() as p:
            out=Path(p)/"out"; result=mod.materialize(U,out)
            self.assertEqual(result["sourceLicensesMaterialized"],3)
            self.assertEqual(json.loads((out/"source-license-files.json").read_text()),M["license"]["files"])
            self.assertEqual(json.loads((out/"source-package-license-rows.json").read_text()),[e for e in M["packaging"]["files"] if e["source"]=="license"])
            self.assertFalse((out/"candidate-license-files.json").exists()); self.assertFalse(result["noticeOriginalSupplied"])
        self.assertFalse(M["aggregateNoticeOriginalSupplied"]); self.assertFalse(M["centralRuntimeReady"])
    def test_native_map_and_notice_separation(self):
        files=[e for e in M["packaging"]["files"] if "install" in e["targets"]]
        self.assertEqual({e["path"] for e in files},{"Release/wrappers-0.6.4.dll","Release/wrappers.control","Release/wrappers--0.6.4.sql"})
        self.assertEqual({e["destination"] for e in files},{"lib/wrappers-0.6.4.dll","share/extension/wrappers.control","share/extension/wrappers--0.6.4.sql"})
        self.assertFalse(any("THIRD-PARTY" in e["path"] or "THIRD_PARTY" in e["path"] for e in M["packaging"]["files"]))
        for v in ("THIRD_PARTY_NOTICES.txt","'deny','--manifest-path'","licenseJsonSha256","matchesPriorObservation"):
            self.assertIn(v,A)
        self.assertIn("Resolve-WindowsPackage",D); self.assertNotIn("Write-WindowsPackageStage",D)
        self.assertNotIn("Compress-Archive",D); self.assertIn("completeCentralPackageVerified=$false",D)
    def test_exact_smoke_and_fixture(self):
        for p,h in [("tests/smoke.sql","6f66331c1eb8aba942367d7ab230a58c5d08b441"),("fixture_server.py","0eb10f2ebba6a8857f32a1eedaa76f2569ee2118"),("tests/functional-cases.json","6c89d20855a16f85789b23f2c9339f90894a626c")]:
            self.assertEqual(blob((ROOT/p).read_bytes()),h)
        self.assertEqual(len(set(json.loads((ROOT/"tests/functional-cases.json").read_text()))),21)
        self.assertIn("HV00J",(ROOT/"tests/smoke.sql").read_text()); self.assertNotIn("HV00D",(ROOT/"tests/smoke.sql").read_text())
        self.assertIn("build/fixture/auth0-source.py",S); self.assertIn("auth0-source.py",A)
        self.assertIn(I["fixture"]["sourceGitBlob"],S); self.assertIn("WRAPPERS_SMOKE_RECEIPT:",S)
        self.assertIn("-PgRoot $pgHome -PgPort $row.testPort -PostgreSqlMajor 18",D)
    def test_actual_build_entry_shapes(self):
        mod=load("fixed_central_package",B/"scripts/central-package.py")
        self.assertEqual(mod.adapter_script_kind(ROOT/"adapter.ps1",ROOT)[0],"adapter")
        self.assertEqual(mod.adapter_script_kind(ROOT/"tests/smoke-test.ps1",ROOT)[0],"test")
        mod.assert_adapter_script_encoding(ROOT/"adapter.ps1"); mod.assert_adapter_script_encoding(ROOT/"tests/smoke-test.ps1")
        subprocess.run([sys.executable,str(B/"scripts/validate-test-contract.py"),"--schema",str(B/"schema/test-contract.schema.json"),"--contract",str(ROOT/"tests/test-contract.json"),"--extension-config",str(ROOT/"extension.template.json"),"--repository-root",str(ROOT)],check=True)
        self.assertIn("package.run_adapter_script",(ROOT/"invoke-boundary.py").read_text())
        self.assertIn("Invoke-PackageLicenseVerification",D)
    def test_windows_autocrlf_exact_k4_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp); repo=tmp/"source"; repo.mkdir()
            def run(root,*args):
                return subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True)
            run(repo,"init","-q")
            run(repo,"config","user.name","K4 fixture")
            run(repo,"config","user.email","fixture@example.invalid")
            run(repo,"config","core.autocrlf","false")
            expected={}
            for entry in K["sourceLicensePins"]:
                rel=Path(entry["repositoryPath"])
                raw=git(U,"show","HEAD:"+entry["upstreamPath"])
                self.assertEqual(blob(raw),entry["gitBlob"])
                self.assertEqual(sha(raw),entry["sha256"])
                f=repo/rel; f.parent.mkdir(exist_ok=True,parents=True); f.write_bytes(raw)
                expected[rel]=raw
            run(repo,"add","."); run(repo,"commit","-qm","Exact prior source license blobs")
            def windows_checkout(name):
                dest=tmp/name
                run(tmp,"clone","-q","--no-checkout",str(repo),str(dest))
                run(dest,"config","core.autocrlf","true")
                run(dest,"checkout","-q","--force","HEAD")
                return dest
            before=windows_checkout("before")
            for rel,raw in expected.items():
                self.assertNotEqual((before/rel).read_bytes(),raw)
                self.assertEqual((before/rel).read_bytes(),raw.replace(b"\n",b"\r\n"))
            (repo/".gitattributes").write_bytes((ROOT/".gitattributes").read_bytes())
            run(repo,"add",".gitattributes"); run(repo,"commit","-qm","Keep exactly three K4 worktree files byte-exact")
            after=windows_checkout("after")
            for rel,raw in expected.items():
                self.assertEqual((after/rel).read_bytes(),raw)
                self.assertEqual(blob((after/rel).read_bytes()),blob(raw))
                self.assertEqual(git(after,"show","HEAD:"+rel.as_posix()),raw)
    def test_provisioned_toolchain_map_boundary(self):
        # Actual existing boundary reproduces Run52431690297 if native
        # stdout and the returned map are serialized into a JSON list.
        central=load("fixed_central_package_map",B/"scripts/central-package.py")
        caller=load("candidate_boundary",ROOT/"invoke-boundary.py")
        fixed={"CARGO_HOME":r"C:\fixture\cargo","RUSTUP_HOME":r"C:\fixture\rustup",
               "LIBCLANG_PATH":r"C:\fixture\llvm","RUSTUP_TOOLCHAIN":I["tools"]["rust"]}
        bad=["native tool diagnostic",fixed]
        with self.assertRaises(AttributeError):
            central.build_adapter_environment({},bad)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"extra.json"
            path.write_text(json.dumps(bad),encoding="utf-8")
            with self.assertRaises(ValueError):
                caller.load_extra_values(path)
            path.write_text(json.dumps(fixed),encoding="utf-8")
            actual=caller.load_extra_values(path)
            self.assertEqual(actual,fixed)
            self.assertEqual(central.build_adapter_environment({},actual),fixed)
        self.assertIsNone(caller.load_extra_values("-"))
        self.assertIn("$toolchainMaps=@($toolchainOutput | Where-Object { $_ -is [System.Collections.IDictionary] })",D)
        self.assertIn("if ($toolchainMaps.Count -ne 1)",D)
        self.assertIn("ConvertTo-Json -InputObject $extra -Depth 4",D)

    def test_existing_boundary_utf8_diagnostic_pipe(self):
        # The prior Windows native run produced stderr byte 0x81; cp1252
        # rejects it. Exercise the actual fixed Build capture using its
        # existing executable seam, not a mock adapter success.
        raw=bytes.fromhex("e38182")
        with self.assertRaises(UnicodeDecodeError):
            raw.decode("cp1252")
        code="""import importlib.util,pathlib,sys,tempfile
build=pathlib.Path(sys.argv[1])
spec=importlib.util.spec_from_file_location('fixed_build',build/'scripts/central-package.py')
mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
assert sys.flags.utf8_mode==1
with tempfile.TemporaryDirectory() as folder:
    root=pathlib.Path(folder)
    script=root/'adapter.ps1'
    script.write_text("import sys; sys.stdout.buffer.write(b'output'); sys.stderr.buffer.write(bytes.fromhex('e38182')); sys.exit(9)\\n",encoding='utf-8')
    result=mod.run_adapter_script(script,extension_root=root,base_env={},executable=sys.executable,pg_major=18,timeout=10)
    assert result.stdout=='output' and result.stderr==chr(0x3042)
    assert result.returncode==9
"""
        subprocess.run([sys.executable,"-X","utf8","-B","-c",code,str(B)],check=True)
        self.assertIn("N python @('-X','utf8',$runner,$infra,$extraPath",D)
        self.assertIn("$smokeOut=@(& python -X utf8 $runner",D)

    def test_same_run_partial_zip_boundaries(self):
        z=json.loads((ROOT/"candidate-zip-input.json").read_text())
        script=(ROOT/"central-candidate-zip.ps1").read_text()
        self.assertEqual(z["priorCentralRun"]["head"],"0b2930e007e4d82bd720716aad4f597cdbcde524")
        self.assertEqual(z["priorCentralRun"]["noticeSha256"],"68fb4e0347b169ed22cc1f9b460a1cc4ebcc181f0c617da7e194aa45f7c4db64")
        self.assertEqual(z["historicalNotice"]["sha256"],K["noticeObservation"]["sha256"])
        self.assertNotEqual(z["priorCentralRun"]["noticeSha256"],z["historicalNotice"]["sha256"])
        self.assertFalse(z["priorNoticeHashesEqual"])
        self.assertFalse(z["persistentAggregateSupplied"])
        self.assertFalse(z["completeCentralPackageVerified"])
        self.assertIn("same-run generated aggregate differs from adapter observation",script)
        self.assertIn("generatedPath=$noticeRel;sha256=$noticeSha",script)
        self.assertIn("verify-license-bytes.py",script)
        self.assertIn("Resolve-WindowsPackage",script)
        self.assertIn("Write-WindowsPackageStage",script)
        self.assertIn("Compress-Archive",script)
        self.assertIn("Get-FileHash -InputStream",script)
        self.assertIn("z.testzip() is None",script)
        self.assertIn("partialCandidateZip=$true; completeCentralPackageVerified=$false",script)
        self.assertIn("persistentAggregateSupplied=$false; aggregateNoticeOriginalSupplied=$false",script)
        self.assertIn("zipUploaded=$false",script)
        self.assertNotIn("finalize-package",script)
        self.assertLess(D.index("$r.adapterConnectionPassed=$true"),D.index("central-candidate-zip.ps1"))
        self.assertLess(D.index("central-candidate-zip.ps1"),D.index("$r.stage='complete'"))

    def test_existing_same_run_verifier_with_test_only_aggregate(self):
        # Existing K4 execution, solely an explicit synthetic unit-test
        # value; never a substitute for either observed NOTICE original.
        mod=load("wrappers_same_run_materializer",ROOT/"materialize-k4.py")
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp); pack=t/"pack"; mod.materialize(U,pack)
            synthetic=b"TEST ONLY synthetic same-run verifier input; no actual license approval\n"
            generated="Release/THIRD_PARTY_NOTICES.txt"
            ref="licenses/THIRD-PARTY-NOTICES.md"
            (pack/ref).write_bytes(synthetic)
            (pack/".gitattributes").write_text("* -text\n")
            git(pack,"init","-q");git(pack,"config","core.autocrlf","false")
            git(pack,"add","licenses",".gitattributes")
            git(pack,"-c","user.name=fixture","-c","user.email=fixture@example.invalid",
                "-c","commit.gpgsign=false","commit","-qm","Temporary verifier fixture, no distribution")
            pins=json.loads((pack/"source-license-files.json").read_text())+[
                {"origin":"build","repositoryPath":ref,"generatedSource":"buildOutput",
                 "generatedPath":generated,"sha256":sha(synthetic)}]
            pp=t/"pins.json";pp.write_text(json.dumps(pins))
            verifier=[sys.executable,"-B",str(B/"scripts/verify-license-bytes.py"),
                     "--license-files",str(pp),"--upstream-dir",str(U),"--packaging-dir",str(pack),
                     "--stage-dir",str(t/"stage"),"--verified-list",str(t/"verified.json")]
            subprocess.run(verifier,check=True,capture_output=True)
            rows=json.loads((t/"verified.json").read_text())["licenses"]
            self.assertEqual(len(rows),4)
            self.assertEqual((t/"stage"/ref).read_bytes(),synthetic)
            self.assertEqual(rows[-1]["sha256"],sha(synthetic))
            self.assertEqual(rows[-1]["generatedPath"],generated)
            pins[-1]["sha256"]="0"*64
            pp.write_text(json.dumps(pins))
            rejected=subprocess.run(verifier,capture_output=True)
            self.assertNotEqual(rejected.returncode,0)
            self.assertFalse((ROOT/ref).exists())

    def test_manual_receipt_only(self):
        w=(ROOT.parents[1]/".github/workflows/wrappers-win32-probe.yml").read_text()
        for v in ("workflow_dispatch:","expected_commit:","probe_feature:","persist-credentials: false","contents: read","/wrappers-central-receipt.json"):
            self.assertIn(v,w)
        self.assertEqual(w.count("uses: actions/upload-artifact@"),1)
        self.assertNotIn("dist/*.zip",w); self.assertNotIn("id-token: write",w)
        self.assertIn("$ownBuildOutput=$true",D)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--build-root",type=Path,required=True); p.add_argument("--upstream",type=Path,required=True); a=p.parse_args()
    B=a.build_root.resolve(); U=a.upstream.resolve()
    unittest.main(argv=[sys.argv[0]],verbosity=2)
