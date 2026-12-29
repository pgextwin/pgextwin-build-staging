#!/usr/bin/env python3
"""Verify the actual central driver interface and candidate-only partial projection."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import prepare_central_entry as prep

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CFG = json.loads((HERE / "central-entry-input.json").read_bytes())


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def suite(source, build):
    sys.path.insert(0, str(build / "scripts"))
    package = importlib.import_module("central-package")
    class Entry(unittest.TestCase):
        def test_actual_interface_pins(self):
            self.assertEqual(git(build, "rev-parse", "HEAD"), CFG["actualBuildHead"])
            for path, expected in CFG["buildInterfaceBlobs"].items():
                self.assertEqual(git(build, "rev-parse", "HEAD:" + path), expected)
            for path in ("scripts/central-package.py", "scripts/msvc-direct-build.ps1",
                         "scripts/windows-package.ps1", "scripts/verify-license-bytes.py"):
                self.assertEqual(git(REPO, "rev-parse", "HEAD:" + path), CFG["buildInterfaceBlobs"][path])

        def test_existing_script_classification_and_declaration(self):
            self.assertEqual(package.adapter_script_kind(HERE/"adapter.ps1", HERE)[0], "adapter")
            self.assertEqual(package.adapter_script_kind(HERE/"tests/smoke-test.ps1", HERE)[0], "test")
            model = json.loads((HERE/"extension.template.json").read_bytes())
            self.assertEqual(model["adapter"]["path"], "adapter.ps1")
            self.assertEqual(model["tests"], {"contract": "tests/test-contract.json", "smokeTest": "tests/smoke-test.ps1"})

        def test_actual_persistent_reference_projection(self):
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp)/"partial.json"
                prep.prepare(source, out)
                d = json.loads(out.read_bytes())
                rows = d["license"]["files"]
                self.assertEqual(len(rows), 13)
                self.assertEqual(sum(r.get("origin") == "build" for r in rows), 12)
                self.assertTrue(all(r["repositoryPath"].startswith("static-license-references/") for r in rows))
                self.assertFalse(any("THIRD_PARTY_NOTICES" in r["repositoryPath"] for r in rows))
                self.assertEqual(len(d["packaging"]["files"]), 16)
                self.assertFalse(CFG["persistentAggregateSupplied"])
                self.assertFalse(CFG["formalPackageReady"])
                self.assertFalse(CFG["realCentralFinalizeEnabled"])
                with self.assertRaises(FileExistsError):
                    prep.prepare(source, out)

        def test_boundary_utf8_diagnostics_and_exit_status(self):
            # The Windows failure was in the parent text decoder, after the
            # actual adapter had emitted a diagnostic containing byte 0x81.
            check = r"""
import importlib
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, sys.argv[1])
package = importlib.import_module("central-package")
expected = "Rust diagnostic " + chr(0x2041) + "\n"
encoded = expected.encode("utf-8")
assert b"\x81" in encoded
try:
    encoded.decode("cp1252")
except UnicodeDecodeError:
    pass
else:
    raise AssertionError("fixture did not reproduce Windows locale decode failure")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    script = root / "adapter.ps1"
    script.write_text(
        "import os, sys\n"
        "os.write(1, b'LICENSES_OK\\n')\n"
        "os.write(2, " + repr(encoded) + ")\n"
        "sys.exit(23)\n", encoding="utf-8")
    result = package.run_adapter_script(script, extension_root=root,
                                        executable=sys.executable, timeout=30)
    assert result.stdout == "LICENSES_OK\n", repr(result.stdout)
    assert result.stderr == expected, repr(result.stderr)
    assert result.returncode == 23, result.returncode
"""
            subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", check,
                            str(build / "scripts")], check=True,
                           capture_output=True, encoding="utf-8")

        def test_adapter_and_smoke_actual_boundary_wiring(self):
            probe = (HERE.parent/"pg_graphql-win32/probe.ps1").read_text()
            adapter = (HERE/"adapter.ps1").read_text()
            entry = (HERE/"central-entry.ps1").read_text()
            placement = (HERE/"central-placement.ps1").read_text()
            runner = (HERE/"invoke-boundary.py").read_text()
            self.assertIn("package.run_adapter_script(", runner)
            self.assertIn("if not sys.flags.utf8_mode:", runner)
            self.assertIn("if result.stdout is None or result.stderr is None:", runner)
            self.assertEqual(probe.count("N python.exe @('-X','utf8','-B',$runner,"), 2)
            self.assertIn("Initialize-MsvcEnvironment", adapter)
            self.assertIn("cargo @('about','generate','--locked','--offline'", adapter)
            self.assertIn("cargo @('deny'", adapter)
            self.assertIn("notice-observation", adapter)
            self.assertIn("New-Item -ItemType Directory -Path $payload", probe)
            self.assertIn("$entry.infraScripts,$extraPath", probe)
            self.assertIn("$entry.infraScripts,'-',(Join-Path $central 'tests/smoke-test.ps1')", probe)
            self.assertIn("Resolve-WindowsPackage", entry)
            self.assertIn("Invoke-PackageLicenseVerification", entry)
            self.assertIn("resolve-matrix.ps1", entry)
            self.assertIn("Write-WindowsPackageStage", placement)
            self.assertIn("sameRunnerReferences=14", probe)
            self.assertIn("sourceTextExported=$false; persistentAggregateSupplied=$false", probe)

    return unittest.defaultTestLoader.loadTestsFromTestCase(Entry)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--build", required=True, type=Path)
    a = p.parse_args()
    r = unittest.TextTestRunner(verbosity=2).run(suite(a.source.resolve(), a.build.resolve()))
    if not r.wasSuccessful():
        raise SystemExit(1)
