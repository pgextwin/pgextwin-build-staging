import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

CANDIDATE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CANDIDATE_DIR.parents[1]

EXPECTED_SDK_PINS = {
    "15": (
        "postgresql-15.20-1-windows-x64-binaries.zip",
        "6fbe06a1c3d63494baa7a76ad6426968fa5b6cfdd37fbfd5c2febd3be748eb09",
    ),
    "16": (
        "postgresql-16.16-1-windows-x64-binaries.zip",
        "5c0d06f3d26a929ecb36dd931409f1e51a4181355794a259b90aae8bffc57a9f",
    ),
    "17": (
        "postgresql-17.12-4-windows-x64-binaries.zip",
        "a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08",
    ),
    "18": (
        "postgresql-18.7-4-windows-x64-binaries.zip",
        "c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347",
    ),
    "19": (
        "postgresql-19.0-1-windows-x64-binaries.zip",
        "bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff",
    ),
}

NEW_PG_SLOTS = (15, 16, 18, 19)


class PgsodiumKeyMgmtTceStaticTest(unittest.TestCase):
    def test_validate_test_contract_v2(self):
        script = REPO_ROOT / "scripts" / "validate-test-contract.py"
        contract = CANDIDATE_DIR / "tests" / "test-contract.json"
        res = subprocess.run(
            [
                sys.executable,
                str(script),
                "--schema",
                str(REPO_ROOT / "schema" / "test-contract.schema.json"),
                "--contract",
                str(contract),
                "--extension-config",
                str(CANDIDATE_DIR / "extension.template.json"),
                "--repository-root",
                str(CANDIDATE_DIR),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, f"validate-test-contract failed: {res.stdout}\n{res.stderr}")

    def test_extension_template_and_k4_licenses(self):
        tmpl = json.loads((CANDIDATE_DIR / "extension.template.json").read_text(encoding="utf-8"))
        self.assertTrue(tmpl["candidateOnly"])
        self.assertFalse(tmpl["formalPackageReady"])
        self.assertEqual(tmpl["upstream"]["tag"], "v3.1.11")
        self.assertEqual(tmpl["upstream"]["commit"], "a8b8a2739bab1f7a07445b1c911e2bd1abf67784")
        self.assertEqual(tmpl["dependency"]["candidateTag"], "1.0.23-RELEASE")
        self.assertIn("pgMajor={pgMajor}", tmpl["packaging"]["packageInfo"])
        self.assertEqual(len(tmpl["license"]["files"]), 2)
        libsodium_lic = CANDIDATE_DIR / "licenses" / "libsodium-LICENSE"
        pgsodium_lic = CANDIDATE_DIR / "licenses" / "pgsodium-LICENSE"
        self.assertTrue(libsodium_lic.is_file())
        self.assertTrue(pgsodium_lic.is_file())
        self.assertEqual(
            hashlib.sha256(libsodium_lic.read_bytes()).hexdigest(),
            tmpl["license"]["files"][1]["sha256"],
        )

    def test_sql_inventory_count_and_template_parity(self):
        inv = json.loads((CANDIDATE_DIR / "sql-inventory.json").read_text(encoding="utf-8"))
        tmpl = json.loads((CANDIDATE_DIR / "extension.template.json").read_text(encoding="utf-8"))
        self.assertEqual(len(inv), 26)
        install_files = [f for f in tmpl["packaging"]["files"] if "install" in f["targets"]]
        zip_files = [f for f in tmpl["packaging"]["files"] if "zip" in f["targets"]]
        self.assertEqual(len(install_files), 28)
        self.assertEqual(len(zip_files), 30)

    def test_windows_getkey_script_has_no_openssl_and_uses_crlf(self):
        raw = (CANDIDATE_DIR / "getkey" / "pgsodium_getkey.cmd").read_bytes()
        self.assertIn(b"\r\n", raw)
        text = raw.decode("ascii")
        self.assertNotIn("openssl", text.lower())
        self.assertIn("RandomNumberGenerator", text)
        self.assertIn("pgsodium_root.key", text)
        self.assertIn("<nul set /p", text)
        self.assertIn("goto :emit", text)
        self.assertNotIn('if not exist "%PGSODIUM_KEY_FILE%" (', text)
        self.assertEqual(text.strip().splitlines()[-1].strip(), "exit /b 0")

    def test_run_central_wires_preload_getkey_sdk_pins_and_receipt(self):
        ps1 = (CANDIDATE_DIR / "run-central.ps1").read_text(encoding="utf-8")
        self.assertIn("[ValidateSet(15,16,17,18,19)]", ps1)
        for pg_major, (sdk_file, sdk_sha) in EXPECTED_SDK_PINS.items():
            self.assertIn(f"'{pg_major}'=@{{file='{sdk_file}';sha256='{sdk_sha}'}}", ps1)
        self.assertIn("shared_preload_libraries='pgsodium'", ps1)
        self.assertIn("pgsodium.getkey_script='$getkeyConf'", ps1)
        self.assertIn("pgsodium primary server secret key loaded", ps1)
        self.assertIn("keyManagementTested=$true", ps1)
        self.assertIn("tceTested=$true", ps1)
        self.assertIn("getkeyScriptNoOpenssl=$true", ps1)
        self.assertIn("formalRedistribution=$false", ps1)
        self.assertIn("pgsodium-pg$PostgreSqlMajor-central-receipt.json", ps1)

    def test_adapter_smoke_and_boundary_support_pg15_to_19(self):
        adapter = (CANDIDATE_DIR / "adapter.ps1").read_text(encoding="utf-8")
        smoke = (CANDIDATE_DIR / "tests" / "smoke-test.ps1").read_text(encoding="utf-8")
        boundary = (CANDIDATE_DIR / "run_boundary.py").read_text(encoding="utf-8")
        self.assertIn("@(15,16,17,18,19)", adapter)
        self.assertIn("@(15,16,17,18,19)", smoke)
        self.assertIn('{"15", "16", "17", "18", "19"}', boundary)
        res = subprocess.run(
            [
                sys.executable,
                str(CANDIDATE_DIR / "run_boundary.py"),
                "adapter",
                "/tmp",
                "/tmp",
                "/tmp",
                "/tmp",
                "14",
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Unsupported PostgreSQL major: 14", res.stderr)

    def test_smoke_sql_covers_existing_keymgmt_and_tce(self):
        sql = (CANDIDATE_DIR / "tests" / "smoke.sql").read_text(encoding="utf-8")
        for needle in [
            "CREATE EXTENSION pgsodium;",
            "pgsodium.randombytes_buf(32)",
            "pgsodium.crypto_generichash",
            "shared_preload_libraries",
            "pgsodium.getkey_script",
            "pgsodium.create_key('aead-det', 'win32_smoke_key')",
            "pgsodium.crypto_aead_det_encrypt",
            "pgsodium.crypto_aead_det_decrypt",
            "SECURITY LABEL FOR pgsodium ON COLUMN tce_smoke.secrets.secret",
            "tce_smoke.decrypted_secrets",
            "UPDATE tce_smoke.decrypted_secrets SET secret = 'win32-tce-updated'",
        ]:
            self.assertIn(needle, sql)

    def test_four_new_pg_workflow_files_present_and_receipt_only(self):
        for pg in NEW_PG_SLOTS:
            wf_path = REPO_ROOT / ".github" / "workflows" / f"pgsodium-pg{pg}-win32-probe.yml"
            self.assertTrue(wf_path.is_file(), f"Missing workflow: {wf_path}")
            wf = wf_path.read_text(encoding="utf-8")
            self.assertIn("workflow_dispatch:", wf)
            self.assertIn("expected_commit:", wf)
            self.assertIn(f"./candidate/pgsodium-central-win32/run-central.ps1 -PostgreSqlMajor {pg}", wf)
            self.assertIn(f"pgsodium-pg{pg}-central-receipt", wf)
            self.assertIn(f"pgsodium-pg{pg}-central-receipt.json", wf)


if __name__ == "__main__":
    unittest.main()
