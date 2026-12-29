#!/usr/bin/env python3
"""Offline vectorscale candidate fixture checks; Windows SQL remains unexecuted."""
import argparse
import hashlib
import json
import math
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT/"tests"
SQL = (TESTS/"smoke.sql").read_text(encoding="utf-8")
CONFIG = json.loads((ROOT/"input.json").read_text(encoding="utf-8"))
PROBE = (ROOT/"probe.ps1").read_text(encoding="utf-8")
ADAPTER = (ROOT.parent/"vectorscale-central-win32/adapter.ps1").read_text(encoding="utf-8")
IDS = json.loads((TESTS/"functional-cases.json").read_text(encoding="utf-8"))
CONTRACT = json.loads((TESTS/"test-contract.json").read_text(encoding="utf-8"))

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def cosine_distance(a,b):
    return 1-sum(x*y for x,y in zip(a,b))/(math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b)))

def nearest(rows, q, metric):
    return min((i for i in rows if rows[i] is not None), key=lambda i: metric(rows[i],q))

class FunctionalInputTests(unittest.TestCase):
    def test_fixed_source_and_lock(self):
        self.assertEqual(CONFIG["commit"], "9d9851ce9966f01cdbbdc80e510d4938e3cd26bf")
        self.assertEqual(CONFIG["features"], ["pg18"])
        self.assertEqual(CONFIG["pgrxVersion"], "0.16.1")
        self.assertEqual(CONFIG["expectedLockPackages"], 306)
        self.assertEqual(CONFIG["expectedGeneratedLockBytes"], 72935)
        self.assertEqual(CONFIG["expectedGeneratedLockSha256"], "d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e")
        self.assertEqual(CONFIG["vectorDependency"]["sha256"], "7feda4ccbc091ff7def9dbbd53f0e24ecc3c6d4165aac18d089ab5ba5ce9faac")
        self.assertEqual(CONFIG["vectorDependency"]["bytes"],123436)
        self.assertLess(ADAPTER.index("if ($lock -cne $c.expectedGeneratedLockSha256"),
                        ADAPTER.index("N cargo @('fetch','--locked')"))
        self.assertIn("CARGO_NET_OFFLINE='true'",ADAPTER)
        self.assertEqual(CONFIG["vectorDependency"]["scope"], "local smoke prerequisite only; not bundled")

    def test_marker_set_and_transaction(self):
        actual=re.findall(r"pg_temp\.vs_assert\('([a-z0-9-]+)'",SQL)
        self.assertEqual(len(actual),len(set(actual)))
        self.assertEqual(sorted(actual),IDS)
        self.assertIn("IF ok IS DISTINCT FROM TRUE",SQL)
        self.assertIn("SELECT 'FUNCTIONAL_OK:' || id", SQL)
        self.assertTrue(SQL.rstrip().endswith("ROLLBACK;"))
        self.assertIn("EXCEPTION WHEN undefined_object",SQL)
        self.assertIn('required extension "vector" is not installed',SQL)
        self.assertIn("CREATE EXTENSION vectorscale WITH SCHEMA public CASCADE;",SQL)

    def test_reference_cosine_fixture(self):
        raw=re.search(r"INSERT INTO vs_functional\.cosine_rows VALUES\s+([^;]+);",SQL).group(1)
        rows={int(i):json.loads(v) for i,v in re.findall(r"\((\d+),'(\[[^']+\])'\)",raw)}
        self.assertEqual(len(rows),5)
        q=[1,0,0]
        self.assertEqual(nearest(rows,q,cosine_distance),1)
        self.assertTrue(all(0<=cosine_distance(v,q)<=2 for v in rows.values()))
        rows[1]=[-1,0,0]
        self.assertIn("UPDATE vs_functional.cosine_rows SET embedding='[-1,0,0]' WHERE id=1",SQL)
        self.assertEqual(nearest(rows,q,cosine_distance),2)
        del rows[2]
        self.assertIn("DELETE FROM vs_functional.cosine_rows WHERE id=2",SQL)
        self.assertEqual(nearest(rows,q,cosine_distance),3)
        rows[1]=None
        self.assertEqual(nearest(rows,q,cosine_distance),3)
        self.assertEqual((len(rows),sum(v is not None for v in rows.values())),(4,3))

    def test_reference_l2_ip_and_labels(self):
        v=lambda x:[x]+[1]*255
        rows={1:v(1),2:v(9),3:v(-9)}
        dist=lambda a,b:sum((x-y)**2 for x,y in zip(a,b))
        self.assertEqual(nearest(rows,v(1),dist),1)
        rows[1]=v(40)
        self.assertEqual(nearest(rows,v(1),dist),2)
        self.assertIn("generate_series(1,256)",SQL)
        self.assertIn("FROM generate_series(1,256)",SQL)
        self.assertIn("pg_temp.vs_vec256(40) WHERE id=1",SQL)
        raw=re.search(r"INSERT INTO vs_functional\.ip_rows VALUES ([^;]+);",SQL).group(1)
        rows={int(i):json.loads(v) for i,v in re.findall(r"\((\d+),'(\[[^']+\])'\)",raw)}
        self.assertEqual(nearest(rows,[1,0,0],lambda a,b:-sum(x*y for x,y in zip(a,b))),2)
        self.assertIn("vector_ip_ops) WITH(storage_layout=memory_optimized)",SQL)
        raw=re.search(r"INSERT INTO vs_functional\.label_rows VALUES\s+([^;]+);",SQL).group(1)
        rows={int(i):json.loads(v) for i,v,labels in re.findall(r"\((\d+),'(\[[^']+\])',ARRAY\[([0-9,]+)\]::smallint\[\]\)",raw) if 2 in map(int,labels.split(","))}
        self.assertEqual(nearest(rows,[1,0,0],cosine_distance),2)

    def test_actual_index_plan_assertions(self):
        for name,opclass in [("cosine","vector_cosine_ops"),("l2","vector_l2_ops"),("ip","vector_ip_ops"),("label","vector_cosine_ops")]:
            idx="vs_"+name+"_idx"
            self.assertRegex(SQL,r"CREATE INDEX "+idx+r" ON .* USING diskann\(embedding "+opclass)
            self.assertIn('"Index Name": "'+idx+'"',SQL)
        self.assertIn("SET LOCAL enable_seqscan=off",SQL)
        self.assertIn("EXPLAIN (FORMAT JSON, COSTS OFF)",SQL)
        self.assertIn("query-plan",json.dumps(CONTRACT))

    def test_simd_and_upgrade_distinction(self):
        self.assertIn("[System.Runtime.Intrinsics.X86.Avx2]::IsSupported",ADAPTER)
        self.assertIn("[System.Runtime.Intrinsics.X86.Fma]::IsSupported",ADAPTER)
        self.assertIn("unsupportedHostExecuted=$false",ADAPTER)
        self.assertIn("f6319685f750aa81d0b94a3c33d285054a11ff53340b8c71f11a8902ad719de5",ADAPTER)
        self.assertIn("actualOldBinaryUpgrade=$false",ADAPTER)
        self.assertIn("pg_extension_update_paths('vectorscale')",SQL)
        self.assertEqual(CONTRACT["coverage"]["upgrade"],"not-covered")

    def test_probe_order_and_output(self):
        a=PROBE.index("$r.stage='functional-guarantee'")
        b=PROBE.index("'-f',$smoke",a)
        c=PROBE.index("probe server still running",b)
        d=PROBE.index("$r.stage='zip'",c)
        self.assertLess(a,b)
        self.assertLess(b,c)
        self.assertLess(c,d)
        self.assertIn("'--phase','smoke','--owned-root'",PROBE)
        wrapper=(ROOT.parent/"vectorscale-central-win32/tests/central-smoke-entry.ps1").read_text(encoding="utf-8")
        self.assertIn("(Join-Path $PSScriptRoot 'smoke-test.ps1') -PgRoot $PgRoot -PgPort $PgPort -PostgreSqlMajor $PostgreSqlMajor",wrapper)
        self.assertIn("$r.isolatedCentralSmoke=$true",PROBE)
        self.assertIn("-not $r.functional.serverStopped",PROBE)
        self.assertNotIn("-ExistingProbeServer -ExistingProbeDataDir $data",PROBE)
        self.assertIn("uploaded=$false",PROBE)
        self.assertIn("if ('lib/vector.dll' -in $entries)",PROBE)
        self.assertIn("candidatePolicyOnly=$true",ADAPTER)
        helper=(TESTS/"smoke-test.ps1").read_text(encoding="utf-8")
        self.assertIn("SHOW data_directory",helper)
        self.assertIn("bounded-probe-vectorscale/data",helper)
        self.assertIn("-v ON_ERROR_STOP=1 -h 127.0.0.1",helper)

def verify_upstream(root):
    head=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    if head != CONFIG["commit"]: raise ValueError("Wrong upstream commit")
    pins={
      "tests/test_basic_operations.py":"f6128e731387448e887ccb87c324f30050f6db1c",
      "pgvectorscale/src/access_method/upgrade_test.rs":"72a4b25438d64c34f55248d777b78f2054c1a672",
      "pgvectorscale/src/access_method/distance/mod.rs":"e4fb41054c4a649cc4eea874d72d67afc12b65ed",
      "pgvectorscale/src/access_method/distance/distance_x86.rs":"00a0dbd7f9127fdd9cdbd660877c0bd0b4cf39b9",
      "pgvectorscale/sql/vectorscale--0.9.0--0.9.1.sql":"7afc9520c46c4684284eccc90ce4ee4c78ad6ec8",
      "README.md":"d32c1f97acfa2b8b7f01e0b1cabffa222be3b812",
      ".cargo/config.toml":"335fd839b36396b934f9d4d29073f2f6032efcbd",
      "pgvectorscale/src/access_method/plain/tests.rs":"116311103a0e1fabcee2b269b889e0903845205a",
      "pgvectorscale/src/access_method/sbq/tests.rs":"65c0def03565469598c77ba7a4c14c8e22ec89b5"}
    for path,expected in pins.items():
        if git_blob((root/path).read_bytes())!=expected: raise ValueError("Upstream blob mismatch: "+path)
    data=(root/"pgvectorscale/sql/vectorscale--0.9.0--0.9.1.sql").read_bytes()
    if len(data)!=9080 or hashlib.sha256(data).hexdigest()!="f6319685f750aa81d0b94a3c33d285054a11ff53340b8c71f11a8902ad719de5":
        raise ValueError("Update script bytes differ")
    print("Fixed public upstream inputs 9/9 exact; upgrade SQL 9080 bytes / SHA matched")

def validate_existing_contract(build):
    pins=((build/"scripts/validate-test-contract.py","9ec17b66993a6cc581b46669ef5b7ade8a2072dc"),(build/"schema/test-contract.schema.json","dcd60a4a9e94978ca0714314b38b603e4a1d8da1"))
    for p,expected in pins:
        if git_blob(p.read_bytes())!=expected: raise ValueError("Existing validator/schema changed")
    with tempfile.TemporaryDirectory() as tmp:
        manifest=Path(tmp)/"candidate-identity.json"
        manifest.write_text(json.dumps({"name":"vectorscale"}),encoding="utf-8")
        subprocess.run(["python3",str(pins[0][0]),"--schema",str(pins[1][0]),
                        "--contract",str(TESTS/"test-contract.json"),"--extension-config",str(manifest),
                        "--repository-root",str(ROOT)],check=True)

if __name__=="__main__":
    arg=argparse.ArgumentParser()
    arg.add_argument("--build-checkout",type=Path)
    arg.add_argument("--upstream",type=Path)
    args=arg.parse_args()
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FunctionalInputTests))
    if not result.wasSuccessful(): raise SystemExit(1)
    if args.upstream: verify_upstream(args.upstream)
    if args.build_checkout: validate_existing_contract(args.build_checkout)
