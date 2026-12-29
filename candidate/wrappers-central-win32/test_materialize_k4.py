#!/usr/bin/env python3
"""Actual existing Build K4 verifier tests, no fabricated successful notice."""
import argparse
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("wrappers_k4",ROOT/"materialize-k4.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
PINS=module.PINS
UPSTREAM=None
VERIFY=None

def local_git(root,*args):
    return subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True,text=True)

def commit_packaging(root):
    local_git(root,"init","-q")
    local_git(root,"config","user.name","K4 candidate isolated fixture")
    local_git(root,"config","user.email","candidate-test@example.invalid")
    local_git(root,"config","core.autocrlf","false")
    local_git(root,"add","licenses")
    local_git(root,"commit","-q","--no-gpg-sign","-m","Exact candidate source license blobs only")

class K4MaterializationTests(unittest.TestCase):
    def test_actual_source_only_and_existing_verifier(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);out=p/"packaging"
            result=module.materialize(UPSTREAM,out)
            self.assertEqual(result["sourceLicensesMaterialized"],3)
            self.assertFalse(result["noticeOriginalSupplied"])
            self.assertFalse(result["candidateLicenseFragmentMaterialized"])
            self.assertFalse(result["centralRuntimeReady"])
            self.assertFalse((out/"candidate-license-files.json").exists())
            self.assertFalse((out/module.NOTICE_REPO_PATH).exists())
            entries=json.loads((out/"source-license-files.json").read_text())
            rows=json.loads((out/"source-package-license-rows.json").read_text())
            self.assertEqual(len(entries),3)
            self.assertTrue(all(set(x)=={"repositoryPath","upstreamPath"} for x in entries))
            self.assertEqual(len({x["destination"] for x in rows}),3)
            self.assertTrue(all(x["source"]=="license" and x["targets"]==["zip"] for x in rows))
            commit_packaging(out)
            cmd=["python3",str(VERIFY),"--license-files",str(out/"source-license-files.json"),
                 "--upstream-dir",str(UPSTREAM),"--packaging-dir",str(out),"--stage-dir",str(p/"verified"),"--verified-list",str(p/"verified-list.json")]
            subprocess.run(cmd,check=True)
            verified=json.loads((p/"verified-list.json").read_text())
            self.assertEqual(verified["upstreamCommit"],PINS["source"]["commit"])
            self.assertEqual(len(verified["licenses"]),3)
            for e in verified["licenses"]:
                self.assertEqual(e["sha256"],PINS["sourceLicensePins"][0]["sha256"])
                self.assertEqual(e["size"],11357)
                self.assertEqual((p/"verified"/e["repositoryPath"]).read_bytes(),(out/e["repositoryPath"]).read_bytes())
            # A committed, tampered source-license file must be refused by the
            # unmodified Build verifier. No raw generated notice is invented.
            victim=out/"licenses/LICENSE-supabase-wrappers"
            victim.write_bytes(victim.read_bytes()+b"\n")
            local_git(out,"add","licenses")
            local_git(out,"commit","-q","--no-gpg-sign","-m","Negative fixture: corrupt one license byte")
            cmd[cmd.index("--stage-dir")+1]=str(p/"negative-stage")
            cmd[cmd.index("--verified-list")+1]=str(p/"negative-list.json")
            rejected=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(rejected.returncode,0)
            self.assertFalse((p/"negative-list.json").exists())

    def test_missing_notice_does_not_materialize_full_fragment(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"partial"
            result=module.materialize(UPSTREAM,out)
            self.assertFalse(result["candidateLicenseFragmentMaterialized"])
            self.assertFalse(result["formalDistributedClosureAccepted"])
            self.assertFalse((out/"candidate-package-license-rows.json").exists())
            self.assertFalse((out/module.NOTICE_REPO_PATH).exists())

    def test_bad_notice_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);notice=p/"wrong.txt"
            notice.write_bytes(b"candidate test: intentionally not the measured original")
            with self.assertRaisesRegex(ValueError,"does not match measured"):
                module.materialize(UPSTREAM,p/"rejected",notice)
            self.assertFalse((p/"rejected").exists())

    def test_no_overwrite_existing_directory(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"previous"
            out.mkdir()
            original=out/"kept"
            original.write_bytes(b"candidate fixture")
            with self.assertRaises(FileExistsError):
                module.materialize(UPSTREAM,out)
            self.assertEqual(original.read_bytes(),b"candidate fixture")

    def test_standard_build_origin_requires_actual_bytes(self):
        # Existing Build source, not a new acceptance policy: verify-license-bytes
        # reads the pinned packaging blob even for origin=build; SHA alone fails.
        code=VERIFY.read_text(encoding="utf-8")
        self.assertIn('else {"origin", "repositoryPath", "generatedSource", "generatedPath", "sha256"}',code)
        self.assertIn('packaging = read_blob(packaging_dir, repository_path, "packaging-repository")',code)
        self.assertIn('if digest != expected_sha256:',code)
        self.assertFalse(PINS["noticeObservation"]["originalSupplied"])
        self.assertFalse(PINS["noticeObservation"]["formalDistributedClosureAccepted"])
        self.assertEqual(PINS["noticeObservation"]["sha256"],"819ea788efddc791f6b41f6993a658d31114bf44d2b396c70b2269d53f97ef02")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--upstream",type=Path,required=True)
    p.add_argument("--build-root",type=Path,required=True)
    a=p.parse_args()
    UPSTREAM=a.upstream.resolve()
    build=a.build_root.resolve()
    VERIFY=build/"scripts/verify-license-bytes.py"
    for path,expected in [
        (VERIFY,PINS["existingK4"]["verifierBlob"]),
        (build/"scripts/resolve-matrix.ps1",PINS["existingK4"]["resolverBlob"]),
        (build/"scripts/windows-package.ps1",PINS["existingK4"]["packageResolverBlob"]),
    ]:
        if module.git_blob_id(path.read_bytes())!=expected:
            raise SystemExit("Existing Build file differs: "+path.name)
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(K4MaterializationTests))
    if not r.wasSuccessful():
        raise SystemExit(1)
