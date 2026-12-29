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
            bases = {key: Path(tmp) / key for key in ("upstream", "curl", "lz4", "zstd")}
            for pin in pins["licenses"]:
                path = bases[pin["source"]] / pin["path"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((root / "licenses" / pin["name"]).read_bytes())
            self.assertEqual(notice.build_notice(bases["upstream"], bases["curl"], bases["lz4"], bases["zstd"], pins), (root / "licenses/THIRD-PARTY-NOTICES.txt").read_bytes())
            (bases["curl"] / "COPYING").write_bytes(b"not the pinned curl license")
            with self.assertRaises(ValueError):
                notice.build_notice(bases["upstream"], bases["curl"], bases["lz4"], bases["zstd"], pins)
    def test_exact_install_and_zip(self):
        rows = manifest["packaging"]["files"]
        install = [x["destination"] for x in rows if "install" in x["targets"]]
        zip_paths = [x["destination"] for x in rows if "zip" in x["targets"]] + ["PACKAGE-INFO.txt","PACKAGE-INFO.json"]
        self.assertCountEqual(install, ["lib/pg_clickhouse.dll","share/extension/pg_clickhouse.control"] + ["share/extension/" + x["name"] for x in pins["sql"]])
        self.assertEqual(len(set(install)), 8)
        self.assertEqual(len(set(zip_paths)), len(zip_paths))
        self.assertEqual(len(zip_paths), 17)
        self.assertEqual(set(zip_paths)-set(install), {"licenses/" + x["name"] for x in pins["licenses"]} | {"THIRD-PARTY-NOTICES.txt","PACKAGE-INFO.txt","PACKAGE-INFO.json"})
    def test_existing_k4_reference_shapes(self):
        licenses = manifest["license"]["files"]
        self.assertEqual(licenses[0], {"repositoryPath":"licenses/pg_clickhouse-LICENSE.md","upstreamPath":"LICENSE.md"})
        self.assertEqual(len(licenses), 7)
        for lic in licenses[1:]:
            self.assertEqual(lic["origin"], "build")
            self.assertEqual(lic["generatedSource"], "buildOutput")
            self.assertEqual(lic["generatedPath"], lic["repositoryPath"])
            self.assertEqual(hashlib.sha256((root / lic["repositoryPath"]).read_bytes()).hexdigest(), lic["sha256"])
    def test_native_sql_markers(self):
        sql = (root / "tests/fixture.sql").read_text()
        self.assertEqual(re.findall(r"SELECT 'CLICK_ASSERT:([a-z0-9-]+)'", sql), pins["functionalAssertions"])
        self.assertEqual([x["id"] for x in contract["functionalScenarios"]], pins["functionalAssertions"])
        self.assertNotRegex(sql, r"(?i)SELECT\s+.*?\s+FROM\s+click_fixture_table")
        self.assertIn("SQLSTATE 'HV00D'", sql)
        self.assertIn("SQLSTATE 'HV00A'", sql)
        self.assertIn("SQLSTATE 'HV000'", sql)
    def test_single_candidate_scope(self):
        self.assertEqual(manifest["postgresql"]["majors"], [18])
        self.assertEqual(manifest["upstream"]["commit"], pins["sourceCommit"])
        self.assertEqual(manifest["packaging"]["sqlVersion"], "0.11")
        for k in ("formalRedistribution","originalUpload","liveClickHouseConnectionTested","nativeDriverTlsSupported","nativeTlsFallback","httpTlsHandshakeTested"):
            self.assertIs(pins[k], False)
    def test_prior_static_recipe(self):
        ps = (root / "adapter.ps1").read_text()
        for tok in ("-DCURL_USE_SCHANNEL=ON","-DCURL_USE_OPENSSL=OFF","-DBUILD_SHARED_LIBS=OFF","-DZSTD_BUILD_SHARED=OFF","-DCURL_ZLIB=OFF","staticNoOpenSsl=$true","git -C $up apply --check $patchPath","nativeTlsFallback=$false"):
            self.assertIn(tok, ps)
        self.assertIn("libssl|libcrypto|openssl|libcurl|lz4|zstd", ps)

if __name__ == "__main__":
    unittest.main(verbosity=2)
