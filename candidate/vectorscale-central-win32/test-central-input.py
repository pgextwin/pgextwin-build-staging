#!/usr/bin/env python3
"""Candidate-only static source, adapter linkage and exact provided K4 reference tests."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import run_central_boundary_candidate as driver

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE = HERE.parent / "vectorscale-win32"
INPUT = json.loads((HERE / "candidate-input.json").read_bytes())
CFG = json.loads((BASE / "input.json").read_bytes())
TEMPLATE = json.loads((HERE / "extension.template.json").read_bytes())
ADAPTER = (HERE / "adapter.ps1").read_text(encoding="utf-8")
PACKAGE = (HERE / "central-package.ps1").read_text(encoding="utf-8")
PROBE = (BASE / "probe.ps1").read_text(encoding="utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


class CentralInput(unittest.TestCase):
    def test_fixed_lock_and_toolchain(self):
        self.assertEqual(INPUT["lockSource"]["packages"], CFG["expectedLockPackages"])
        self.assertEqual(INPUT["lockSource"]["bytes"], CFG["expectedGeneratedLockBytes"])
        self.assertEqual(INPUT["lockSource"]["sha256"], CFG["expectedGeneratedLockSha256"])
        self.assertEqual(CFG["tools"]["rust"], "1.96.0")
        self.assertEqual(CFG["pgrxVersion"], "0.16.1")
        self.assertEqual(CFG["tools"]["cargoAbout"], "0.9.3")
        self.assertEqual(CFG["tools"]["cargoDeny"], "0.22.3")
        install="N rustup @('toolchain','install',$c.tools.rust,'--profile','minimal','--target',$c.target)"
        self.assertEqual(PROBE.count(install),1)
        self.assertLess(PROBE.index(install),PROBE.index("'--phase','adapter'"))
        self.assertNotIn(install,ADAPTER)
        self.assertIn("$env:CARGO_HOME=Join-Path $root 'cargo';$env:PGRX_HOME=Join-Path $root 'pgrx'",ADAPTER)
        self.assertIn("$env:RUSTUP_TOOLCHAIN=$c.tools.rust",ADAPTER)
        self.assertIn("Pinned Rust toolchain unavailable inside isolated adapter",ADAPTER)
        self.assertLess(ADAPTER.index("cargo @('generate-lockfile')"),
                        ADAPTER.index("$lock -cne $c.expectedGeneratedLockSha256"))
        self.assertLess(ADAPTER.index("$lock -cne $c.expectedGeneratedLockSha256"),
                        ADAPTER.index("cargo @('fetch','--locked')"))
        self.assertIn("CARGO_NET_OFFLINE='true'", ADAPTER)
        self.assertIn("lock changed after license inspection", ADAPTER)

    def test_narrow_historical_lock_recovery(self):
        before="7ec185fb4bfcefa28b01c48c7b3f6b4960348c6b3e7ef7adaa1995667d70cc91"
        after="d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e"
        self.assertEqual(CFG["expectedGeneratedLockSha256"],after)
        self.assertEqual(INPUT["lockSource"]["sha256"],after)
        self.assertEqual(CFG["expectedGeneratedLockBytes"],72935)
        self.assertEqual(CFG["expectedLockPackages"],306)
        self.assertIn("$lock -ceq '"+before+"'",ADAPTER)
        correction="cargo @('update','--offline','-p','bitflags@2.13.3','--precise','2.13.2')"
        self.assertEqual(ADAPTER.count(correction),1)
        self.assertLess(ADAPTER.index("$lock -ceq '"+before+"'"),ADAPTER.index(correction))
        self.assertLess(ADAPTER.index(correction),ADAPTER.index("$lock -cne $c.expectedGeneratedLockSha256"))
        self.assertLess(ADAPTER.index("$lock -cne $c.expectedGeneratedLockSha256"),ADAPTER.index("cargo @('fetch','--locked')"))
        self.assertIn("initialSha256=$initialLockSha256;historicalBitflagsRestored=$historicalBitflagsRestored",ADAPTER)

    def test_exact_cast_and_local_license_operations(self):
        self.assertIn("9a23c392bb70b177393b80ef559aa3f12a154223", ADAPTER)
        self.assertIn("Count -ne 6", ADAPTER)
        self.assertIn("RELOPT_KIND_TSV as pg_sys::bits32", ADAPTER)
        self.assertIn("reloption patch inverse mismatch", ADAPTER)
        for name in ("pgvectorscale/LICENSE", "pgvectorscale/pgvectorscale_derive/LICENSE"):
            self.assertIn(name, ADAPTER)
        self.assertIn('license = "PostgreSQL"', ADAPTER)
        self.assertIn("local license metadata changed the lock", ADAPTER)

    def test_exact_public_reference_bytes(self):
        refs = INPUT["persistentRefsSource"]["references"]
        self.assertEqual([r["name"] for r in refs], ["LICENSE", "NOTICE"])
        for r in refs:
            data = (HERE / "licenses" / r["name"]).read_bytes()
            self.assertEqual((sha(data), blob(data), len(data)), (r["sha256"], r["gitBlob"], r["bytes"]))
        meta = json.loads((HERE / "notice-supply-evidence.json").read_bytes())
        ref = INPUT["persistentAggregateReference"]
        body = (HERE / ref["repositoryPath"]).read_bytes()
        self.assertEqual((sha(body), blob(body), len(body)), (ref["sha256"], ref["gitBlob"], ref["bytes"]))
        self.assertEqual(meta["noticeSha256"], ref["sha256"])
        self.assertEqual(meta["head"], ref["runHead"])
        self.assertEqual(meta["runId"], ref["runId"])
        self.assertEqual(TEMPLATE["license"]["files"], [
            {"repositoryPath": "licenses/LICENSE", "upstreamPath": "LICENSE"},
            {"repositoryPath": "licenses/NOTICE", "upstreamPath": "NOTICE"},
            meta["licenseReference"],
        ])
        self.assertEqual(TEMPLATE["packaging"]["files"].count(meta["packagePlacement"]), 1)
        self.assertTrue(INPUT["persistentAggregateSupplied"])
        self.assertTrue(TEMPLATE["license"]["persistentAggregateSupplied"])
        self.assertFalse(TEMPLATE["license"]["aggregateCandidateRuntimeOnly"])
        self.assertFalse(meta["formalRedistribution"])

    def test_real_central_installs_and_versioned_dll(self):
        rows = TEMPLATE["packaging"]["files"]
        self.assertIn({"source": "buildOutput", "path": "Release/lib/vectorscale-0.9.1.dll",
                       "destination": "lib/vectorscale-0.9.1.dll", "targets": ["install", "zip"]}, rows)
        self.assertIn("Resolve-WindowsPackage $map", PACKAGE)
        self.assertIn("Copy-PackageFiles $plan $PgRoot install", PACKAGE)
        self.assertIn("Write-WindowsPackageStage $plan", PACKAGE)
        self.assertIn("existingK4=$true", PACKAGE)
        self.assertIn("verify-license-bytes.py", PACKAGE)
        self.assertIn("generatedSource='buildOutput'", PACKAGE)
        self.assertIn("persistentAggregateSupplied=$true", PACKAGE)
        self.assertIn("sourceTextExported=$false", PACKAGE)
        self.assertIn("zipCrcPassed=$true", PACKAGE)
        self.assertIn("Packaged update SQL differs from upstream", ADAPTER)

    def test_native_fixture_and_prerequisite_binding(self):
        for name, expected in INPUT["fixture"]["files"].items():
            self.assertEqual(blob((BASE/"tests"/name).read_bytes()), expected)
            self.assertEqual(blob((HERE/"tests"/name).read_bytes()), expected)
        self.assertEqual((HERE/"adapter-input.json").read_bytes(), (BASE/"input.json").read_bytes())
        self.assertEqual(TEMPLATE["tests"], {"contract":"tests/test-contract.json", "smokeTest":"tests/smoke-test.ps1"})
        self.assertEqual(TEMPLATE["candidateRuntimeMap"]["usesExistingFunctionalContract"], "tests/test-contract.json")
        self.assertIn("New-Item -ItemType Directory -Path $buildOutput", PROBE)
        self.assertIn("Candidate build output must be an ordinary empty directory", ADAPTER)
        wrapper=(HERE/"tests/central-smoke-entry.ps1").read_text(encoding="utf-8")
        self.assertIn("(Join-Path $PSScriptRoot 'smoke-test.ps1') -PgRoot $PgRoot -PgPort $PgPort -PostgreSqlMajor $PostgreSqlMajor", wrapper)
        self.assertIn("'--phase','smoke','--owned-root'", PROBE)
        self.assertEqual(PROBE.count("N python.exe @('-X','utf8','-B',$driver,"),2)
        self.assertNotIn("-ExistingProbeServer -ExistingProbeDataDir $data", PROBE)
        self.assertEqual(CFG["vectorDependency"]["scope"], "local smoke prerequisite only; not bundled")
        self.assertEqual(CFG["vectorDependency"]["assetId"], 956109957)
        self.assertIn("Download $c.vectorDependency.url $vZip $c.vectorDependency.sha256", PROBE)
        self.assertIn("vector bytes mismatch", PROBE)
        self.assertLess(PROBE.index("'--phase','adapter'"), PROBE.index("Download $c.vectorDependency.url"))
        self.assertLess(PROBE.index("Download $c.vectorDependency.url"), PROBE.index("'central-package.ps1'"))
        self.assertLess(PROBE.index("'central-package.ps1'"), PROBE.index("'functional-guarantee'"))
        self.assertIn("prerequisiteBundled=$false", PACKAGE)
        workflow=(REPO/".github/workflows/vectorscale-win32-probe.yml").read_text()
        self.assertIn("expected_commit", workflow)
        self.assertIn("path: ${{ runner.temp }}/candidate-probe-receipt.json", workflow)
        self.assertNotIn("push:", workflow)
        self.assertIn("zipUploaded=$false", PACKAGE)
        self.assertFalse(INPUT["formalPackageReady"])


    def test_actual_common_boundary_and_owned_arguments(self):
        boundary, adapter, smoke = driver.validate_layout()
        self.assertEqual(boundary.adapter_script_kind(adapter,HERE)[0],"adapter")
        self.assertEqual(boundary.adapter_script_kind(smoke,HERE)[0],"test")
        self.assertIn("Initialize-MsvcEnvironment", ADAPTER)
        self.assertIn("PGEXTWIN_VECTORSCALE_RESULT_PROTOCOL", ADAPTER)
        self.assertNotIn("$adapterResult=& (Join-Path $central 'adapter.ps1')", PROBE)
        self.assertNotIn("$r.functional = & (Join-Path $central 'tests/smoke-test.ps1')", PROBE)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp).resolve()
            pg=root/"pg";src=root/"source";build=root/"build";rustup=root/"rustup"
            for path in (pg,src,build,rustup):path.mkdir()
            args=driver.adapter_args(pg,src,build,root)
            self.assertEqual(args,["-PgRoot",str(pg),"-UpstreamDir",str(src),"-BuildOutputDir",str(build),"-PostgreSqlMajor","18"])
            self.assertEqual(driver.smoke_args(pg,55439,root),["-PgRoot",str(pg),"-PgPort","55439","-PostgreSqlMajor","18"])
            self.assertEqual(set(driver.toolchain_extras(rustup)),{"RUSTUP_HOME","PGEXTWIN_VECTORSCALE_RESULT_PROTOCOL"})
            (build/"stale").write_text("fixture")
            with self.assertRaises(ValueError):driver.adapter_args(pg,src,build,root)
            with self.assertRaises(ValueError):driver.smoke_args(pg,55440,root)
            with self.assertRaises(ValueError):driver.owned_path(root.parent,root)

    def test_common_host_strips_credentials_and_preserves_utf8_exit(self):
        # The actual helper is exercised on a small non-native child solely
        # for the execution-boundary behavior, not as a vectorscale result.
        script = r"""
import importlib, json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0,sys.argv[1])
boundary=importlib.import_module("central-package")
base={k:v for k,v in os.environ.items() if k.upper() in boundary.ADAPTER_ENV_ALLOWLIST}
base.update(GITHUB_TOKEN="fixture",PUBLISHER_TOKEN="fixture",HOME="fixture-home")
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp); entry=root/"adapter.ps1"
    entry.write_text(
        "import os,sys,json\n"
        "assert 'GITHUB_TOKEN' not in os.environ and 'PUBLISHER_TOKEN' not in os.environ\n"
        "assert os.environ['HOME'] != 'fixture-home'\n"
        "assert os.environ['PGEXTWIN_VECTORSCALE_RESULT_PROTOCOL']=='json-v1'\n"
        "os.write(1,b'BOUNDARY_OK\\n')\n"
        "os.write(2,('UTF8 '+chr(0x2041)+'\\n').encode('utf-8'))\n"
        "sys.exit(23)\n",encoding="utf-8")
    r=boundary.run_adapter_script(entry,extension_root=root,base_env=base,
        extra_values={"PGEXTWIN_VECTORSCALE_RESULT_PROTOCOL":"json-v1"},
        executable=sys.executable,timeout=30)
    assert r.stdout=="BOUNDARY_OK\n" and r.stderr=="UTF8 "+chr(0x2041)+"\n" and r.returncode==23,r
"""
        subprocess.run([sys.executable,"-X","utf8","-B","-c",script,str(REPO/"scripts")],
                       check=True,capture_output=True,encoding="utf-8")

    def test_isolated_result_handoff_has_single_exact_case_roster(self):
        names=json.loads((HERE/"tests/functional-cases.json").read_bytes())
        value={"count":len(names),"passed":len(names),"caseIds":names,
               "sqlSha256":sha((HERE/"tests/smoke.sql").read_bytes()),"loopbackOnly":True,
               "usedExistingProbeServer":False,"serverStopped":True,"txRolledBack":True,
               "supportedHost":{"processArchitecture":"X64","avx2":True,"fma":True}}
        line=driver.PREFIX+json.dumps(value)
        self.assertEqual(driver.observed_result("diagnostic\n"+line+"\n","smoke"),value)
        for invalid in ("missing",line+"\n"+line,
                        driver.PREFIX+json.dumps(dict(value,passed=0)),
                        driver.PREFIX+json.dumps(dict(value,usedExistingProbeServer=True))):
            with self.assertRaises(ValueError):driver.observed_result(invalid,"smoke")

    def test_exact_fixtures_with_windows_autocrlf(self):
        # Reproduce the failure from Run52429666400 using actual fixed fixture
        # bytes and a local Git checkout; never normalize the asserted inputs.
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp); repo=tmp/"source"; repo.mkdir()
            def git(root,*args):
                return subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True)
            git(repo,"init","-q"); git(repo,"config","user.name","fixture")
            git(repo,"config","user.email","fixture@example.invalid")
            git(repo,"config","core.autocrlf","false")
            roots=[("vectorscale-win32",BASE),("vectorscale-central-win32",HERE)]
            for folder,root in roots:
                out=repo/folder/"tests"; out.mkdir(parents=True)
                for name,expected in INPUT["fixture"]["files"].items():
                    raw=(root/"tests"/name).read_bytes()
                    self.assertEqual(blob(raw),expected)
                    (out/name).write_bytes(raw)
                input_name="input.json" if folder=="vectorscale-win32" else "adapter-input.json"
                raw=(root/input_name).read_bytes()
                self.assertEqual(blob(raw),"66fc50d51c405df5235490a482e31279fbdac710")
                (out.parent/input_name).write_bytes(raw)
            git(repo,"add","."); git(repo,"commit","-qm","Pinned fixture baseline")
            def checkout(name):
                dest=tmp/name
                git(tmp,"clone","-q","--no-checkout",str(repo),str(dest))
                git(dest,"config","core.autocrlf","true")
                git(dest,"checkout","-q","--force","HEAD")
                return dest
            before=checkout("before")
            self.assertEqual(blob((before/"vectorscale-win32/tests/smoke.sql").read_bytes()),"1e535eefaf9c9026a3da39f5bcb683fe5093b052")
            for folder,root in roots:
                (repo/folder/".gitattributes").write_bytes((root/".gitattributes").read_bytes())
            git(repo,"add","."); git(repo,"commit","-qm","Keep pinned test files byte-exact")
            after=checkout("after")
            for folder,root in roots:
                for name,expected in INPUT["fixture"]["files"].items():
                    rel=folder+"/tests/"+name
                    self.assertEqual(blob((after/rel).read_bytes()),expected)
                    self.assertEqual((after/rel).read_bytes(),(root/"tests"/name).read_bytes())
                input_name="input.json" if folder=="vectorscale-win32" else "adapter-input.json"
                self.assertEqual(blob((after/folder/input_name).read_bytes()),"66fc50d51c405df5235490a482e31279fbdac710")

def verify_fixed_upstream(source):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(source), *args], text=True).strip()
    if git("rev-parse", "HEAD") != CFG["commit"]:
        raise ValueError("wrong upstream")
    options=(source/"pgvectorscale/src/access_method/options.rs").read_bytes()
    assert blob(options)=="9a23c392bb70b177393b80ef559aa3f12a154223"
    pattern=rb"(pg_sys::add_(?:string|int|real)_reloption\(\r?\n[ \t]*)RELOPT_KIND_TSV,"
    patched,n=re.subn(pattern,rb"\g<1>RELOPT_KIND_TSV as pg_sys::bits32,",options)
    assert n==6 and patched.replace(b"RELOPT_KIND_TSV as pg_sys::bits32,",b"RELOPT_KIND_TSV,")==options
    assert sha(patched)=="e04863b779eb1daaafdd122a192089777d16add705a3e97a64f861618471cbfa"
    for name,expected in (("pgvectorscale/Cargo.toml",CFG["manifestGitBlob"]),
                          ("pgvectorscale/pgvectorscale_derive/Cargo.toml","7887db3e7236e6626ae30863bec194aa8ba3d799")):
        original=(source/name).read_bytes()
        assert blob(original)==expected and not re.search(rb"(?m)^license\s*=",original)
        meta,n=re.subn(rb"(?m)^\[package\](\r?\n)",rb'[package]\g<1>license = "PostgreSQL"\g<1>',original)
        assert n==1 and re.sub(rb'(?m)^license = "PostgreSQL"\r?\n',b'',meta)==original
    for r in INPUT["persistentRefsSource"]["references"]:
        data=(source/r["name"]).read_bytes()
        assert data==(HERE/"licenses"/r["name"]).read_bytes()
        assert blob(data)==r["gitBlob"] and sha(data)==r["sha256"]
    assert not (source/"Cargo.lock").exists()
    print("Actual fixed upstream: 6 cast inverse/postSHA, 2 manifest inverse, 2 exact root license refs; no upstream lock")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--upstream",type=Path)
    a=p.parse_args()
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CentralInput))
    if not r.wasSuccessful():
        raise SystemExit(1)
    if a.upstream:
        verify_fixed_upstream(a.upstream)
