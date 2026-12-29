#!/usr/bin/env python3
"""Exercise the real pinned Python loopback fixture and offline candidate inputs."""
import argparse
import importlib.util
import json
import hashlib
import re
import runpy
import socketserver
import ssl
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
TESTS=ROOT/"tests"
SQL=(TESTS/"smoke.sql").read_text(encoding="utf-8")
CONFIG=json.loads((ROOT/"input.json").read_text(encoding="utf-8"))
PROBE=(ROOT/"probe.ps1").read_text(encoding="utf-8")
IDS=json.loads((TESTS/"functional-cases.json").read_text(encoding="utf-8"))
PINS={
    "wrappers/src/stats.rs":"c348432a8ce606f0b7a49869e23d5b1b39bf01ca",
    "supabase-wrappers/src/options.rs":"1a361e6481dd750bc2c17efb1d7fa1b1e4636e68",
    "wrappers/src/lib.rs":"d5526a910a28a1ee518ec9d88121367299018e76",
    "wrappers/src/fdw/auth0_fdw/auth0_fdw.rs":"b954968bb25e25f11c47ab69e01fb0a159371aac",
    "wrappers/src/fdw/auth0_fdw/auth0_client/mod.rs":"f78b7db9e858088a2bac7a6767cb84884923acb9",
    "wrappers/src/fdw/auth0_fdw/auth0_client/rows_iterator.rs":"4481111cb03ab08508293ab4b6f4c1d0c8caee0a",
    "wrappers/src/fdw/auth0_fdw/auth0_client/row.rs":"b94192149442b61914fae9b3983a71b826d8d5c5",
    "wrappers/sql/bootstrap.sql":"c4a929ea64ecc1c9a95afd4beff038c3ec2227cc",
    "wrappers/sql/finalize.sql":"a305bbcb64bea6bb84078f4785269e3b0e435c69",
    "wrappers/dockerfiles/auth0/server.py":"3280ee672fa64bd2b9b76970b6a9bfda86ebd327",
    "wrappers/src/fdw/auth0_fdw/tests.rs":"6bdca70a427588baa182916c6a332fd7fc19f08f",
    "Cargo.lock":"1f955750795758aa191e42d12e248fdb85c7ec24",
}
UPSTREAM=None

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

class StaticChecks(unittest.TestCase):
    def test_identity_scope(self):
        self.assertEqual(CONFIG["commit"],"1f5b3f6905bd5b2c5d0299957c374994297cf373")
        self.assertEqual(CONFIG["features"],["pg18","auth0_fdw"])
        self.assertEqual(CONFIG["lockGitBlob"],PINS["Cargo.lock"])
        self.assertEqual(CONFIG["expectedLockPackages"],1010)
        self.assertEqual(CONFIG["probeFeature"],"auth0_fdw")
        self.assertFalse(CONFIG["formalFeatureScopeSelected"])
        self.assertEqual(CONFIG["outputPolicy"]["artifact"],"receipt JSON only")

    def test_markers_transaction(self):
        markers=re.findall(r"pg_temp\.w_(?:assert|reject)\('([a-z0-9-]+)'",SQL)
        self.assertEqual(sorted(markers),IDS)
        self.assertEqual(len(markers),len(set(markers)))
        self.assertTrue(SQL.rstrip().endswith("ROLLBACK;"))
        self.assertIn("GET STACKED DIAGNOSTICS got_state=RETURNED_SQLSTATE",SQL)
        self.assertTrue("IF ok IS DISTINCT FROM TRUE" in SQL)
        self.assertIn("to_jsonb(fetched)",SQL)
        self.assertIn("WITH fetched AS MATERIALIZED",SQL)
        self.assertIn("count(DISTINCT user_id)=51",SQL)

    def test_scope_and_error_contract(self):
        # All server URLs in the test are fixed loopback or deliberate malformed URL.
        urls=re.findall(r"url '([^']+)'",SQL)
        self.assertTrue(urls)
        self.assertTrue(all(u.startswith(("http://127.0.0.1:3796/","https://127.0.0.1:3796/")) or u=="not-a-url" for u in urls))
        self.assertIn("'HV00J','required option'",SQL)
        self.assertNotIn("'HV00D','required option'",SQL)
        self.assertIn("'HV000','exactly one'",SQL)
        self.assertIn("'HV000','401'",SQL)
        self.assertIn("'HV000','decod'",SQL)
        self.assertIn("https-to-http-rejected",SQL)
        self.assertIn("position('fixture-only' in coalesce(got_message,''))=0",SQL)
        self.assertIn("stats-create-times",SQL)

    def test_probe_order_and_guard(self):
        a=PROBE.index("$r.representativeSqlPassed=$true")
        b=PROBE.index("$r.stage='functional-guarantee'",a)
        c=PROBE.index("$r.functional.serverStopped=$true",b)
        d=PROBE.index("$r.stage='zip'",c)
        e=PROBE.index("$r.functional.fixtureStopped=$true",d)
        self.assertLess(a,b)
        self.assertLess(b,c)
        self.assertLess(c,d)
        self.assertLess(d,e)
        self.assertIn("'--features',$features",PROBE)
        self.assertIn("uploaded=$false",PROBE)
        helper=(TESTS/"smoke-test.ps1").read_text(encoding="utf-8")
        self.assertIn("SHOW data_directory",helper)
        self.assertIn("bounded-probe-wrappers/data",helper)
        self.assertIn("-v ON_ERROR_STOP=1 -h 127.0.0.1",helper)

class RealFixtureChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if UPSTREAM is None: raise unittest.SkipTest("Provide exact upstream checkout with --upstream")
        spec=importlib.util.spec_from_file_location("candidate_fixture_server",ROOT/"fixture_server.py")
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        original=runpy.run_path(str(UPSTREAM/"wrappers/dockerfiles/auth0/server.py"),run_name="pinned_upstream_fixture")
        handler=mod.functional_handler(original["MockServerHandler"])
        # Same handler class and actual socket on an ephemeral, loopback-only port.
        cls.server=socketserver.TCPServer(("127.0.0.1",0),handler)
        cls.port=cls.server.server_address[1]
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)
        if cls.thread.is_alive(): raise RuntimeError("local fixture not stopped")
    def get(self,path,token=True):
        headers={"Authorization":"Bearer fixture-only"} if token else {}
        return self.opener.open(urllib.request.Request(f"http://127.0.0.1:{self.port}{path}",headers=headers),timeout=4)
    def test_real_upstream_21_column_response(self):
        literal=re.search(r"\$fixture\$(.*?)\$fixture\$::jsonb",SQL).group(1)
        with self.get("/") as response:
            data=json.load(response)
        self.assertEqual(len(data["users"]),1)
        self.assertEqual(len(data["users"][0]),21)
        self.assertEqual(data["users"][0],json.loads(literal))
    def test_real_two_pages_and_authorization(self):
        rows=[]
        for page,expected in ((0,50),(1,1)):
            with self.get(f"/candidate/paged?page={page}&per_page=50&include_totals=true") as res:
                data=json.load(res)
                self.assertEqual(data["total"],51)
                self.assertEqual(len(data["users"]),expected)
                rows.extend(data["users"])
        self.assertEqual(len({r["user_id"] for r in rows}),51)
        self.assertEqual(sum(r["logins_count"] for r in rows),1326)
        self.assertEqual(rows[-1]["user_id"],"candidate|051")
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.get("/candidate/paged?page=0&per_page=50&include_totals=true",token=False)
        self.assertEqual(error.exception.code,401)
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.get("/candidate/paged?page=2&per_page=50&include_totals=true")
        self.assertEqual(error.exception.code,400)
    def test_real_401_and_malformed_json(self):
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.get("/candidate/denied?page=0&per_page=50&include_totals=true")
        self.assertEqual(error.exception.code,401)
        with self.get("/candidate/malformed?page=0&per_page=50&include_totals=true") as res:
            self.assertEqual(res.status,200)
            with self.assertRaises(json.JSONDecodeError):
                json.load(res)
    def test_real_negative_tls_protocol(self):
        # No trust change, certificate generation, or remote service: the
        # Python reference client must reject TLS against the plain HTTP fixture.
        with self.assertRaises((urllib.error.URLError,ssl.SSLError,OSError)):
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
            opener.open(f"https://127.0.0.1:{self.port}/",timeout=4)
        with self.get("/") as response:
            self.assertEqual(response.status,200)

def verify_upstream(path):
    head=subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()
    if head!=CONFIG["commit"]: raise ValueError("Wrong upstream commit")
    for rel,expected in PINS.items():
        if git_blob((path/rel).read_bytes())!=expected: raise ValueError("Pinned upstream blob differs: "+rel)
    print(f"Fixed upstream public files {len(PINS)}/{len(PINS)} exact")

def validate_contract(build):
    files=((build/"scripts/validate-test-contract.py","9ec17b66993a6cc581b46669ef5b7ade8a2072dc"),(build/"schema/test-contract.schema.json","dcd60a4a9e94978ca0714314b38b603e4a1d8da1"))
    for path,expected in files:
        if git_blob(path.read_bytes())!=expected: raise ValueError("Existing schema/validator changed")
    with tempfile.TemporaryDirectory() as tmp:
        manifest=Path(tmp)/"candidate-identity.json"
        manifest.write_text(json.dumps({"name":"wrappers"}),encoding="utf-8")
        subprocess.run(["python3",str(files[0][0]),"--schema",str(files[1][0]),"--contract",str(TESTS/"test-contract.json"),"--extension-config",str(manifest),"--repository-root",str(ROOT)],check=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--upstream",type=Path)
    parser.add_argument("--build-checkout",type=Path)
    args=parser.parse_args()
    if args.upstream:
        UPSTREAM=args.upstream.resolve()
        verify_upstream(UPSTREAM)
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(StaticChecks),unittest.defaultTestLoader.loadTestsFromTestCase(RealFixtureChecks)])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful(): raise SystemExit(1)
    if args.build_checkout: validate_contract(args.build_checkout.resolve())
