import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

CANDIDATE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CANDIDATE_DIR.parents[1]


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
        self.assertNotIn("if not exist \"%PGSODIUM_KEY_FILE%\" (", text)
        self.assertEqual(text.strip().splitlines()[-1].strip(), "exit /b 0")

    def test_run_central_wires_preload_getkey_and_receipt(self):
        ps1 = (CANDIDATE_DIR / "run-central.ps1").read_text(encoding="utf-8")
        self.assertIn("shared_preload_libraries='pgsodium'", ps1)
        self.assertIn("pgsodium.getkey_script='$getkeyConf'", ps1)
        self.assertIn("pgsodium primary server secret key loaded", ps1)
        self.assertIn("keyManagementTested=$true", ps1)
        self.assertIn("tceTested=$true", ps1)
        self.assertIn("getkeyScriptNoOpenssl=$true", ps1)
        self.assertIn("formalRedistribution=$false", ps1)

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

    def test_workflow_file_present_and_receipt_only(self):
        wf = (REPO_ROOT / ".github" / "workflows" / "pgsodium-win32-probe.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", wf)
        self.assertIn("expected_commit:", wf)
        self.assertIn("./candidate/pgsodium-central-win32/run-central.ps1", wf)
        self.assertIn("pgsodium-pg17-central-receipt", wf)


if __name__ == "__main__":
    unittest.main()
