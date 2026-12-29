#!/usr/bin/env python3
"""Static checks of the actual common central boundary and exact candidate inputs. No native invocation."""
import json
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
