import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

root = Path(__file__).resolve().parents[1]
pins = json.loads((root / "input.json").read_text())
manifest = json.loads((root / "extension.json").read_text())
contract = json.loads((root / "tests/test-contract.json").read_text())
spec = importlib.util.spec_from_file_location("make_notice", root / "make-notice.py")
notice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notice)

class CandidateInputs(unittest.TestCase):
    def test_exact_prior_patch(self):
        data = (root / "win32-port.patch").read_bytes()
        self.assertEqual(len(data), pins["patch"]["bytes"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), pins["patch"]["sha256"])
        self.assertEqual(hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(), pins["patch"]["gitBlob"])
    def test_license_originals(self):
        for pin in pins["licenses"]:
            with self.subTest(name=pin["name"]):
                notice.checked(root / "licenses" / pin["name"], pin)
    def test_notice_candidate_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            bases = {key: Path(tmp) / key for key in ("upstream", "mariadb")}
            for pin in pins["licenses"]:
                path = bases[pin["source"]] / pin["path"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((root / "licenses" / pin["name"]).read_bytes())
            self.assertEqual(notice.build_notice(bases["upstream"], bases["mariadb"], pins), (root / "licenses/THIRD-PARTY-NOTICES.txt").read_bytes())
            (bases["mariadb"] / "COPYING.LIB").write_bytes(b"not the pinned LGPL text")
            with self.assertRaises(ValueError):
                notice.build_notice(bases["upstream"], bases["mariadb"], pins)
    def test_exact_install_and_zip(self):
        rows = manifest["packaging"]["files"]
        install = [x["destination"] for x in rows if "install" in x["targets"]]
        zip_paths = [x["destination"] for x in rows if "zip" in x["targets"]] + ["PACKAGE-INFO.txt","PACKAGE-INFO.json"]
        self.assertCountEqual(install, ["lib/mysql_fdw.dll","lib/libmariadb.dll"] + ["share/extension/" + x["name"] for x in pins["upstreamFiles"]])
        self.assertEqual(len(set(install)), 9)
        self.assertEqual(len(set(zip_paths)), len(zip_paths))
        self.assertEqual(len(zip_paths), 15)
        self.assertEqual(set(zip_paths)-set(install), {"licenses/mysql_fdw-LICENSE","licenses/MariaDB-COPYING.LIB","licenses/zlib-LICENSE","THIRD-PARTY-NOTICES.txt","PACKAGE-INFO.txt","PACKAGE-INFO.json"})
    def test_existing_k4_reference_shapes(self):
        licenses = manifest["license"]["files"]
        self.assertEqual(licenses[0], {"repositoryPath":"licenses/mysql_fdw-LICENSE","upstreamPath":"LICENSE"})
        self.assertEqual(len(licenses), 4)
        for lic in licenses[1:]:
            self.assertEqual(lic["origin"], "build")
            self.assertEqual(lic["generatedSource"], "buildOutput")
            self.assertEqual(lic["generatedPath"], lic["repositoryPath"])
            self.assertEqual(hashlib.sha256((root / lic["repositoryPath"]).read_bytes()).hexdigest(), lic["sha256"])
    def test_fixed_upstream_ref_zip_name_readback_and_cleanup(self):
        # Common Build Get-WindowsPackageAssetName uses upstreamRef, not version.
        expected = f'{manifest["name"]}-{manifest["upstream"]["ref"]}-pg{pins["pgMajor"]}-windows-x64.zip'
        self.assertEqual(expected, "mysql_fdw-REL-2_10_0-pg18-windows-x64.zip")
        workflow = (root.parents[1] / ".github/workflows/mysql_fdw-win32-probe.yml").read_text()
        paths = re.findall(r"(?m)^\s*\$zip=Join-Path [^\r\n]+?['\"](?:build-overlay/)?dist/([^'\"]+\.zip)['\"]\s*$", workflow)
        self.assertEqual(paths, [expected, expected])
    def test_native_sql_markers(self):
        sql = (root / "tests/fixture.sql").read_text()
        self.assertEqual(re.findall(r"SELECT 'MYSQL_ASSERT:([a-z0-9-]+)'", sql), pins["functionalAssertions"])
        self.assertEqual([x["id"] for x in contract["functionalScenarios"]], pins["functionalAssertions"])
        self.assertNotRegex(sql, r"(?i)SELECT\s+.*?\s+FROM\s+mysql_fixture_table")
        self.assertIn("SQLSTATE 'HV00D'", sql)
        self.assertIn("WHEN syntax_error", sql)
        self.assertIn("ALTER EXTENSION mysql_fdw UPDATE TO '1.2'", sql)
    def test_single_candidate_scope(self):
        self.assertEqual(manifest["postgresql"]["majors"], [18])
        self.assertEqual(manifest["upstream"]["commit"], pins["sourceCommit"])
        self.assertEqual(manifest["packaging"]["sqlVersion"], "1.2")
        for k in ("formalRedistribution","originalUpload","liveMySqlConnectionTested","authPluginsTested","tlsHandshakeTested"):
            self.assertIs(pins[k], False)
    def test_prior_mariadb_recipe(self):
        ps = (root / "adapter.ps1").read_text()
        for tok in ("-DWITH_SSL=SCHANNEL","-DWITH_EXTERNAL_ZLIB=OFF","-DWITH_CURL=OFF","-DWITH_SIGNCODE=OFF","-DCLIENT_PLUGIN_REMOTE_IO=OFF","ZSTD_LIBRARIES-NOTFOUND","runtimeLoadedMariaDb=$true","git @('-C',$up,'apply','--check',$patch)"):
            self.assertIn(tok, ps)
        self.assertNotIn("libmariadb.lib", ps)

if __name__ == "__main__":
    unittest.main(verbosity=2)
