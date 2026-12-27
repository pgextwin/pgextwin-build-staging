#!/usr/bin/env python3
"""Unit tests for stable CLI exit codes (0/2/3/4/5/6) and `--json` stdout/stderr separation."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from candidate_feed_consumer import sha256_file
from cli_json_contract import (
    CLI_RESULT_SCHEMA_VERSION,
    EXIT_DOWNLOAD_FAILED,
    EXIT_INSTALL_FAILED,
    EXIT_NOT_FOUND,
    EXIT_OK,
    EXIT_USAGE_ERROR,
    EXIT_VERIFICATION_FAILED,
    main,
)

REQUIRED_ENVELOPE_KEYS = {
    "schemaVersion",
    "ok",
    "command",
    "exitCode",
    "errorCode",
    "error",
    "rolledBack",
    "result",
}


def _make_valid_zip(path: Path) -> str:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in (
            ("lib/vector.dll", b"VECTOR-DLL-V2"),
            ("share/extension/vector.control", b"default_version = '0.8.0'\n"),
        ):
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data)
    return sha256_file(path)


class TestCliJsonContract(unittest.TestCase):
    def _run(self, argv: list[str]) -> tuple[int, str, str]:
        so, se = io.StringIO(), io.StringIO()
        with redirect_stdout(so), redirect_stderr(se):
            code = main(argv)
        return code, so.getvalue(), se.getvalue()

    def _parse_json_stdout(self, stdout_text: str) -> dict:
        doc = json.loads(stdout_text)
        self.assertEqual(set(doc.keys()), REQUIRED_ENVELOPE_KEYS)
        self.assertEqual(doc["schemaVersion"], CLI_RESULT_SCHEMA_VERSION)
        return doc

    def test_success_list_and_verify_json_stdout_only_and_diag_on_stderr(self) -> None:
        code, out, err = self._run(["list", "--json", "--extension", "vector"])
        self.assertEqual(code, EXIT_OK)
        self.assertIn("[diag]", err)
        self.assertNotIn("[diag]", out)
        doc = self._parse_json_stdout(out)
        self.assertTrue(doc["ok"])
        self.assertEqual(doc["command"], "list")
        self.assertEqual(doc["exitCode"], EXIT_OK)
        self.assertIsNone(doc["errorCode"])
        self.assertIsNone(doc["error"])
        self.assertEqual(doc["result"]["matchedExtensions"], 1)

        code2, out2, err2 = self._run(["--json", "verify"])
        self.assertEqual(code2, EXIT_OK)
        self.assertIn("[diag]", err2)
        doc2 = self._parse_json_stdout(out2)
        self.assertTrue(doc2["ok"])
        self.assertEqual(doc2["result"]["extensionCount"], 63)
        self.assertEqual(doc2["result"]["slotCount"], 296)
        self.assertFalse(doc2["result"]["signed"])

    def test_usage_error_exit_code_2_with_json_envelope(self) -> None:
        code, out, err = self._run(["--json", "nonexistent-subcommand"])
        self.assertEqual(code, EXIT_USAGE_ERROR)
        self.assertIn("[diag]", err)
        doc = self._parse_json_stdout(out)
        self.assertFalse(doc["ok"])
        self.assertEqual(doc["exitCode"], EXIT_USAGE_ERROR)
        self.assertEqual(doc["errorCode"], "USAGE_ERROR")
        self.assertIsNone(doc["result"])

        code2, out2, _ = self._run(["install", "--json"])
        self.assertEqual(code2, EXIT_USAGE_ERROR)
        doc2 = self._parse_json_stdout(out2)
        self.assertEqual(doc2["errorCode"], "USAGE_ERROR")

    def test_not_found_exit_code_3_with_json_envelope(self) -> None:
        # Unknown extension in list
        code, out, err = self._run(["list", "--json", "--extension", "does_not_exist_ext"])
        self.assertEqual(code, EXIT_NOT_FOUND)
        self.assertIn("[diag]", err)
        doc = self._parse_json_stdout(out)
        self.assertFalse(doc["ok"])
        self.assertEqual(doc["exitCode"], EXIT_NOT_FOUND)
        self.assertEqual(doc["errorCode"], "NOT_FOUND")

        # Unsupported PG major slot (pg_bulkload supports only PG 18)
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp) / "pkg.zip"
            pkg_sha = _make_valid_zip(pkg)
            code2, out2, _ = self._run([
                "install", "--json",
                "--extension", "pg_bulkload",
                "--pg-major", "19",
                "--payload", str(pkg),
                "--payload-sha256", pkg_sha,
                "--target-dir", str(Path(tmp) / "target"),
            ])
            self.assertEqual(code2, EXIT_NOT_FOUND)
            self.assertEqual(self._parse_json_stdout(out2)["errorCode"], "NOT_FOUND")

            # Missing rollback txId
            code3, out3, _ = self._run([
                "rollback", "--json",
                "--target-dir", str(Path(tmp) / "target"),
                "--tx-id", "tx-000000000000",
            ])
            self.assertEqual(code3, EXIT_NOT_FOUND)
            self.assertEqual(self._parse_json_stdout(out3)["errorCode"], "NOT_FOUND")

    def test_verification_failure_exit_code_4_with_json_envelope(self) -> None:
        code, out, err = self._run([
            "verify", "--json",
            "--expected-cli-sha256", "a" * 64,
        ])
        self.assertEqual(code, EXIT_VERIFICATION_FAILED)
        self.assertIn("[diag]", err)
        doc = self._parse_json_stdout(out)
        self.assertFalse(doc["ok"])
        self.assertEqual(doc["exitCode"], EXIT_VERIFICATION_FAILED)
        self.assertEqual(doc["errorCode"], "VERIFICATION_FAILED")

    def test_download_failure_exit_code_5_with_json_envelope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, out, err = self._run([
                "download", "--json",
                "--feed-url", "http://example.invalid/feed.json",
                "--assets-url", "http://example.invalid/assets.json",
                "--asset-url", "http://example.invalid/pkg.zip",
                "--asset-sha256", "0" * 64,
                "--output-dir", str(Path(tmp) / "out"),
            ])
            self.assertEqual(code, EXIT_DOWNLOAD_FAILED)
            self.assertIn("[diag]", err)
            doc = self._parse_json_stdout(out)
            self.assertFalse(doc["ok"])
            self.assertEqual(doc["exitCode"], EXIT_DOWNLOAD_FAILED)
            self.assertEqual(doc["errorCode"], "DOWNLOAD_FAILED")

    def test_install_apply_failure_exit_code_6_and_rolled_back_true(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_valid_zip(pkg)
            prefix = root / "pg18-prefix"
            (prefix / "lib").mkdir(parents=True, exist_ok=True)
            (prefix / "lib" / "vector.dll").write_bytes(b"PRE-EXISTING-V1")

            code, out, err = self._run([
                "install", "--json",
                "--extension", "vector",
                "--pg-major", "18",
                "--payload", str(pkg),
                "--payload-sha256", pkg_sha,
                "--target-dir", str(root / "target"),
                "--apply",
                "--apply-prefix", str(prefix),
                "--fail-on-replace-file", "share/extension/vector.control",
            ])
            self.assertEqual(code, EXIT_INSTALL_FAILED)
            self.assertIn("[diag]", err)
            doc = self._parse_json_stdout(out)
            self.assertFalse(doc["ok"])
            self.assertEqual(doc["exitCode"], EXIT_INSTALL_FAILED)
            self.assertEqual(doc["errorCode"], "INSTALL_FAILED")
            self.assertTrue(doc["rolledBack"])
            self.assertEqual((prefix / "lib" / "vector.dll").read_bytes(), b"PRE-EXISTING-V1")

    def test_non_json_mode_preserves_exit_codes_and_stderr_separation(self) -> None:
        code_ok, out_ok, err_ok = self._run(["verify"])
        self.assertEqual(code_ok, EXIT_OK)
        self.assertEqual(out_ok.strip(), "OK (verify)")
        self.assertIn("[diag]", err_ok)

        code_err, out_err, err_err = self._run(["verify", "--expected-cli-sha256", "f" * 64])
        self.assertEqual(code_err, EXIT_VERIFICATION_FAILED)
        self.assertEqual(out_err, "")
        self.assertIn("VERIFICATION_FAILED", err_err)

    def test_full_json_chain_list_verify_install_apply_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_valid_zip(pkg)
            target = root / "target"
            prefix = root / "prefix"

            c1, o1, _ = self._run(["list", "--json", "--extension", "vector"])
            self.assertEqual(c1, EXIT_OK)
            self.assertTrue(self._parse_json_stdout(o1)["ok"])

            c2, o2, _ = self._run(["verify", "--json", "--payload", str(pkg), "--payload-sha256", pkg_sha])
            self.assertEqual(c2, EXIT_OK)
            self.assertTrue(self._parse_json_stdout(o2)["result"]["payloadVerified"])

            c3, o3, _ = self._run([
                "install", "--json",
                "--extension", "vector",
                "--pg-major", "18",
                "--payload", str(pkg),
                "--payload-sha256", pkg_sha,
                "--target-dir", str(target),
                "--apply",
                "--apply-prefix", str(prefix),
            ])
            self.assertEqual(c3, EXIT_OK)
            inst_doc = self._parse_json_stdout(o3)
            self.assertEqual(inst_doc["result"]["apply"]["appliedCount"], 2)

            c4, o4, _ = self._run([
                "rollback", "--json",
                "--target-dir", str(target),
                "--tx-id", inst_doc["result"]["txId"],
            ])
            self.assertEqual(c4, EXIT_OK)
            self.assertEqual(self._parse_json_stdout(o4)["result"]["status"], "rolled_back")


if __name__ == "__main__":
    unittest.main()
