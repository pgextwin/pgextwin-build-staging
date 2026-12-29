#!/usr/bin/env python3
"""Local fixture checks for the new transport only; never emit a native result or upload."""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("production_probe", HERE / "production-probe.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

def tests(build):
    ext=build/"extensions/pg_graphql"
    decl=probe.readj(ext/"extension.json")
    matrix_rows=probe.readj(build/"metadata/postgresql.json")["postgresql"]
    overlay=probe.git(build,"rev-parse","HEAD").decode().strip()
    def matrix(major):
        return dict(next(r for r in matrix_rows if r["major"]==major),upstreamCommit=probe.SPEC["sourceCommit"])
    class Test(unittest.TestCase):
        def fixture(self,root,major,alter=None):
            m=matrix(major)
            pg=root/"pg"
            files={}
            for row in decl["packaging"]["files"]:
                n=row["destination"]
                if row["source"]=="license":files[n]=(ext/row["path"]).read_bytes()
                else:
                    files[n]=("UNIT FIXTURE ONLY "+n).encode()
                    path=pg/n
                    path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_bytes(files[n])
            meta={"buildMode":"normal","package":{"name":"pg_graphql","platform":"windows","architecture":"x64"},
                "upstream":decl["upstream"],"source":{"packagingRepository":probe.REPOSITORY,"packagingCommit":overlay},
                "buildInfrastructure":{"repository":probe.REPOSITORY,"commit":overlay,"workflow":probe.WORKFLOW},
                "postgresql":{"major":major,"testedVersion":m["minor"],"installation":{"packageManager":"chocolatey","package":m["chocolateyPackage"],"packageVersion":m["chocolateyVersion"]}},
                "workflowRun":{"id":1,"event":"workflow_dispatch"}}
            files["PACKAGE-INFO.json"]=json.dumps(meta).encode()
            fields={"Upstream repository":decl["upstream"]["repository"],"Upstream ref":decl["upstream"]["ref"],
                "Upstream commit":probe.SPEC["sourceCommit"],"PostgreSQL major":str(major),"PostgreSQL tested":m["minor"],"Architecture":"Windows x64"}
            files["PACKAGE-INFO.txt"]=("\r\n".join(k+": "+v for k,v in fields.items())+"\r\n").encode()
            if alter: alter(files)
            archive=root/"fixture.zip"
            with zipfile.ZipFile(archive,"w") as z:
                for n,body in files.items():z.writestr(n,body)
            return archive,pg,m
        def test_all_approved_single_slots(self):
            for major in (15,16,17,18):
                with self.subTest(major=major),tempfile.TemporaryDirectory() as t:
                    archive,pg,m=self.fixture(Path(t),major)
                    r=probe.verify_archive(archive,ext,pg,major,1,overlay,m)
                    self.assertEqual((r["zipCount"],r["installCount"],r["k4LicenseCount"],r["packageInfoFields"]),(19,3,14,6))
                    self.assertEqual(r["noticeSha256"],probe.SPEC["noticeSha256"])
                    self.assertEqual(len(r["members"]),19)
        def test_modified_notice_rejected(self):
            with tempfile.TemporaryDirectory() as t:
                archive,pg,m=self.fixture(Path(t),15,lambda f:f.update({"licenses/THIRD_PARTY_NOTICES.txt":b"UNIT ALTERED"}))
                with self.assertRaisesRegex(ValueError,"fixed K4 member"):probe.verify_archive(archive,ext,pg,15,1,overlay,m)
        def test_wrong_install_bytes_rejected(self):
            with tempfile.TemporaryDirectory() as t:
                archive,pg,m=self.fixture(Path(t),15,lambda f:f.update({"lib/pg_graphql.dll":b"UNIT ALTERED"}))
                with self.assertRaisesRegex(ValueError,"installed member differs"):probe.verify_archive(archive,ext,pg,15,1,overlay,m)
        def test_wrong_pg_metadata_rejected(self):
            def alter(f):
                obj=json.loads(f["PACKAGE-INFO.json"]);obj["postgresql"]["major"]=18
                f["PACKAGE-INFO.json"]=json.dumps(obj).encode()
            with tempfile.TemporaryDirectory() as t:
                archive,pg,m=self.fixture(Path(t),15,alter)
                with self.assertRaisesRegex(ValueError,"host metadata differs"):probe.verify_archive(archive,ext,pg,15,1,overlay,m)
        def test_wrong_compatibility_field_rejected(self):
            with tempfile.TemporaryDirectory() as t:
                archive,pg,m=self.fixture(Path(t),15,lambda f:f.update({"PACKAGE-INFO.txt":f["PACKAGE-INFO.txt"].replace(b"PostgreSQL major: 15",b"PostgreSQL major: 18")}))
                with self.assertRaisesRegex(ValueError,"compatibility field"):probe.verify_archive(archive,ext,pg,15,1,overlay,m)
        def test_unexpected_member_rejected(self):
            with tempfile.TemporaryDirectory() as t:
                archive,pg,m=self.fixture(Path(t),15,lambda f:f.update({"fixture-extra.txt":b"NOT ALLOWED"}))
                with self.assertRaisesRegex(ValueError,"ZIP roster"):probe.verify_archive(archive,ext,pg,15,1,overlay,m)
    return unittest.defaultTestLoader.loadTestsFromTestCase(Test)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--build",type=Path,required=True)
    result=unittest.TextTestRunner(verbosity=2).run(tests(p.parse_args().build.resolve()))
    raise SystemExit(not result.wasSuccessful())
