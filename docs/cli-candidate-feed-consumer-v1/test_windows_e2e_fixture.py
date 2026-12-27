#!/usr/bin/env python3
"""Windows E2E fixture tests (spaces, backslashes, drive letters, CRLF) through candidate CLI."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from candidate_feed_consumer import sha256_file
from cli_json_contract import EXIT_INSTALL_FAILED, EXIT_OK, main
from windows_e2e_fixture import (
    WindowsFixturePathError,
    build_windows_crlf_candidate_zip,
    create_synthetic_windows_pg_prefix,
    normalize_windows_style_prefix,
    snapshot_directory,
)


class TestWindowsE2eFixture(unittest.TestCase):
    def _run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        so, se = io.StringIO(), io.StringIO()
        with redirect_stdout(so), redirect_stderr(se):
            code = main(argv)
        return code, so.getvalue(), se.getvalue()

    def test_windows_drive_letter_backslash_space_normalization_and_guards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mount = Path(tmp)
            mapped = normalize_windows_style_prefix(r"C:\Program Files\PostgreSQL\18", mount_root=mount)
            self.assertEqual(mapped.relative_to(mount.resolve()).as_posix(), "drive_c/Program Files/PostgreSQL/18")

            for bad_path in (
                r"C:\Windows\System32",
                r"C:\Program Files\..\Windows\System32",
                r"\\fileserver\share\pg18",
                r"C:\\",
                "relative/no/drive",
            ):
                with self.assertRaises(WindowsFixturePathError):
                    normalize_windows_style_prefix(bad_path, mount_root=mount)

    def test_windows_e2e_install_verify_rollback_preserves_crlf_and_spaces(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mount = Path(tmp)
            fx = create_synthetic_windows_pg_prefix(mount, r"C:\Program Files\PostgreSQL\18")
            prefix: Path = fx["mappedPrefix"]
            target_dir = normalize_windows_style_prefix(r"D:\My Staging Area\pgextwin cache", mount_root=mount)
            pkg_path = normalize_windows_style_prefix(
                r"D:\Downloads Folder\vector pg18 candidate.zip", mount_root=mount
            )
            pkg = build_windows_crlf_candidate_zip(pkg_path)

            # 1. verify --json on Windows-style spaced payload path
            code, out, err = self._run_cli([
                "verify", "--json",
                "--payload", str(pkg["zipPath"]),
                "--payload-sha256", pkg["sha256"],
            ])
            self.assertEqual(code, EXIT_OK, msg=err)
            ver_doc = json.loads(out)
            self.assertTrue(ver_doc["ok"])
            self.assertTrue(ver_doc["result"]["payloadVerified"])
            self.assertFalse(ver_doc["result"]["signed"])

            # 2. install --json --apply into `C:\Program Files\PostgreSQL\18` synthetic prefix
            code, out, err = self._run_cli([
                "install", "--json",
                "--extension", "vector",
                "--pg-major", "18",
                "--payload", str(pkg["zipPath"]),
                "--payload-sha256", pkg["sha256"],
                "--target-dir", str(target_dir),
                "--apply",
                "--apply-prefix", str(prefix),
            ])
            self.assertEqual(code, EXIT_OK, msg=err)
            inst_doc = json.loads(out)
            self.assertTrue(inst_doc["ok"])
            self.assertEqual(inst_doc["result"]["apply"]["appliedCount"], 3)

            # Verify CRLF bytes preserved verbatim and unrelated file untouched
            self.assertEqual((prefix / "share" / "extension" / "vector.control").read_bytes(), pkg["controlBytes"])
            self.assertEqual((prefix / "share" / "extension" / "vector--0.8.0.sql").read_bytes(), pkg["sqlBytes"])
            self.assertIn(b"\r\n", (prefix / "share" / "extension" / "vector.control").read_bytes())
            self.assertEqual((prefix / "lib" / "vector.dll").read_bytes(), pkg["dllBytes"])
            self.assertEqual(
                (prefix / "share" / "extension" / "unrelated.control").read_bytes(),
                b"# keep untouched\r\ndefault_version = '1.0.0'\r\n",
            )
            self.assertEqual(list(prefix.rglob("*.tmp")), [])

            # 3. rollback --json restores staging target_dir cleanly
            code, out, err = self._run_cli([
                "rollback", "--json",
                "--target-dir", str(target_dir),
                "--tx-id", inst_doc["result"]["txId"],
            ])
            self.assertEqual(code, EXIT_OK, msg=err)
            rb_doc = json.loads(out)
            self.assertEqual(rb_doc["result"]["status"], "rolled_back")
            self.assertFalse((target_dir / "pg18" / "vector" / pkg_path.name).exists())

    def test_windows_e2e_mid_apply_failure_restores_exact_crlf_pre_install_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mount = Path(tmp)
            fx = create_synthetic_windows_pg_prefix(mount, r"C:\Program Files\PostgreSQL\18")
            prefix: Path = fx["mappedPrefix"]
            before = fx["preSnapshot"]
            target_dir = normalize_windows_style_prefix(r"D:\Staging Dir\pgextwin", mount_root=mount)
            pkg = build_windows_crlf_candidate_zip(
                normalize_windows_style_prefix(r"D:\Downloads\vector-win.zip", mount_root=mount)
            )

            code, out, err = self._run_cli([
                "install", "--json",
                "--extension", "vector",
                "--pg-major", "18",
                "--payload", str(pkg["zipPath"]),
                "--payload-sha256", pkg["sha256"],
                "--target-dir", str(target_dir),
                "--apply",
                "--apply-prefix", str(prefix),
                "--fail-on-replace-file", "share/extension/vector.control",
            ])
            self.assertEqual(code, EXIT_INSTALL_FAILED)
            self.assertIn("[diag]", err)
            err_doc = json.loads(out)
            self.assertFalse(err_doc["ok"])
            self.assertEqual(err_doc["errorCode"], "INSTALL_FAILED")
            self.assertTrue(err_doc["rolledBack"])
            self.assertEqual(snapshot_directory(prefix), before)
            self.assertIn(b"\r\n", (prefix / "share" / "extension" / "vector.control").read_bytes())
            self.assertEqual(list(prefix.rglob("*.tmp")), [])

    def test_windows_backslash_traversal_zip_rejected_against_synthetic_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mount = Path(tmp)
            fx = create_synthetic_windows_pg_prefix(mount, r"C:\Program Files\PostgreSQL\18")
            prefix: Path = fx["mappedPrefix"]
            before = fx["preSnapshot"]
            target_dir = normalize_windows_style_prefix(r"D:\Staging Dir\pgextwin", mount_root=mount)

            evil_zip = normalize_windows_style_prefix(r"D:\Downloads\evil-win.zip", mount_root=mount)
            evil_zip.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(evil_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                info = zipfile.ZipInfo(r"..\bin\evil.dll")
                info.external_attr = 0o100644 << 16
                zf.writestr(info, b"EVIL-BYTES")
            evil_sha = sha256_file(evil_zip)

            code, out, _ = self._run_cli([
                "install", "--json",
                "--extension", "vector",
                "--pg-major", "18",
                "--payload", str(evil_zip),
                "--payload-sha256", evil_sha,
                "--target-dir", str(target_dir),
                "--apply",
                "--apply-prefix", str(prefix),
            ])
            self.assertEqual(code, EXIT_INSTALL_FAILED)
            err_doc = json.loads(out)
            self.assertFalse(err_doc["ok"])
            self.assertTrue(err_doc["rolledBack"])
            self.assertEqual(snapshot_directory(prefix), before)


if __name__ == "__main__":
    unittest.main()
