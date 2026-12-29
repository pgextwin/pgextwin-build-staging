#!/usr/bin/env python3
"""Static checks of the actual common central boundary and exact candidate inputs. No native invocation."""
import json
import hashlib
import pathlib
import subprocess
import tempfile
import unittest
import run_central_driver_candidate as driver

class Tests(unittest.TestCase):
    def test_actual_common_boundary_and_existing_contract(self):
        boundary, adapter, smoke = driver.validate_layout()
        self.assertEqual(boundary.adapter_script_kind(adapter,driver.HERE)[0],"adapter")
        self.assertEqual(boundary.adapter_script_kind(smoke,driver.HERE)[0],"test")
        subprocess.run(["python","-B",str(driver.ROOT/"scripts/validate-test-contract.py"),"--schema",
                        str(driver.ROOT/"schema/test-contract.schema.json"),"--contract",str(driver.HERE/driver.CFG["tests"]["contract"]),
                        "--extension-config",str(driver.HERE/"extension.template.json"),"--repository-root",str(driver.HERE)],check=True)

    def test_driver_precreates_build_and_passes_exact_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp).resolve()
            (root/"pg").mkdir();(root/"source").mkdir()
            build=root/"build"
            args=driver.adapter_args(root/"pg",root/"source",build,root)
            self.assertTrue(build.is_dir())
            self.assertEqual(args,["-PgRoot",str(root/"pg"),"-UpstreamDir",str(root/"source"),"-BuildOutputDir",str(build),"-PostgreSqlMajor","18"])
            self.assertEqual(driver.smoke_args(root/"pg",55439,root),
                             ["-PgRoot",str(root/"pg"),"-PgPort","55439","-PostgreSqlMajor","18"])
            with self.assertRaises(ValueError):
                driver.smoke_args(root,55439,root)

    def test_explicit_workflow_uses_one_isolated_native_frame(self):
        workflow=(driver.ROOT/".github/workflows/pg_jsonschema-win32-probe.yml").read_text()
        probe=(driver.ROOT/"candidate/pg_jsonschema-win32/probe.ps1").read_text()
        self.assertEqual(workflow.count(" -IsolatedCentralDriver"),1)
        self.assertEqual(probe.count("'--phase','adapter'"),1)
        self.assertEqual(probe.count("'--phase','smoke'"),1)
        self.assertIn("--toolchain-env-json",probe)
        self.assertIn("$r.isolatedCentralAdapter=$true",probe)
        self.assertIn("$r.isolatedCentralSmoke=$true",probe)
        self.assertIn("path: ${{ runner.temp }}/candidate-probe-receipt.json",workflow)
        wrapper=(driver.HERE/driver.CFG["tests"]["executionEntry"]).read_text()
        self.assertIn(" -PgRoot $PgRoot -PgPort $PgPort -PostgreSqlMajor $PostgreSqlMajor",wrapper)
        self.assertNotIn("ExistingProbeServer",wrapper)
        self.assertIn("PGEXTWIN_CENTRAL_RESULT=",wrapper)
        self.assertIn("server still running",probe)
        self.assertLess(probe.index("$running=$false\n if ($IsolatedCentralDriver)"),probe.index("'--phase','smoke'"))

    def test_result_serialization_requires_actual_and_complete_native_results(self):
        pin=json.loads((driver.HERE/"central-input.json").read_bytes())
        adapter={"lock":{"sha256":pin["lockSha256"],"packages":269,"bytes":pin["lockBytes"],"mode":"upstream-lock"},
                 "adapterOutputMembers":3,"adapterOutputExact":3,"adapterDllX64":True}
        names=json.loads((driver.HERE/"tests/functional-cases.json").read_bytes())
        smoke={"count":30,"passed":30,"caseIds":names,"sqlSha256":hashlib.sha256((driver.HERE/"tests/smoke.sql").read_bytes()).hexdigest(),
               "loopbackOnly":True,"usedExistingProbeServer":False,"serverStopped":True,"txRolledBack":True}
        for phase,actual in (("adapter",adapter),("smoke",smoke)):
            encoded=driver.RESULT_PREFIX+json.dumps(actual)
            self.assertEqual(driver.observed_result("log\n"+encoded+"\n",phase),actual)
            for malformed in ("log only",encoded+"\n"+encoded,driver.RESULT_PREFIX+"null"):
                with self.assertRaises(ValueError):driver.observed_result(malformed,phase)
        with self.assertRaises(ValueError):driver.observed_result(driver.RESULT_PREFIX+json.dumps({**adapter,"adapterOutputExact":2}),"adapter")
        for k,v in (("passed",29),("serverStopped",False),("txRolledBack",False),("usedExistingProbeServer",True)):
            with self.assertRaises(ValueError):driver.observed_result(driver.RESULT_PREFIX+json.dumps({**smoke,k:v}),"smoke")

    def test_direct_notice_tool_checks_preserved(self):
        src=(driver.HERE/"adapter.ps1").read_text()
        self.assertIn("if ($directProbeContext) { $tools['about']=$c.cargoAbout; $tools['deny']=$c.cargoDeny }",src)
        self.assertIn("$env:PGRX_HOME=Join-Path $work 'pgrx-home'",src)
        self.assertIn("$env:PGRX_HOME=$oldPgrx",src)
        self.assertIn("Initialize-MsvcEnvironment",src)
        self.assertIn("N cargo @('fetch','--locked')",src)
        self.assertIn("lock changed after package",src)
        self.assertFalse(driver.CFG["formalPackageReady"])
        self.assertFalse(driver.CFG["persistentAggregateSupplied"])
        self.assertEqual(driver.CFG["build"]["toolchain"],{"kind":"pgrx","pgrxVersion":"0.16.1","rustToolchain":"1.96.0"})

if __name__=="__main__":
    unittest.main()
