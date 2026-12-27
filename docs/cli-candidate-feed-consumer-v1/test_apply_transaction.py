#!/usr/bin/env python3
"""Fault-injection tests for transactional `install --apply` rollback & zero partial-apply residue."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from apply_transaction import ApplyRollbackError, install_with_apply, main
from candidate_feed_consumer import DEFAULT_ASSETS, DEFAULT_FEED, sha256_file


def _snapshot_tree(root: Path) -> dict[str, str]:
    """Return {relative_posix_path: sha256} for every file under root."""
    if not root.exists():
        return {}
    return {
        p.relative_to(root).as_posix(): sha256_file(p)
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def _make_candidate_zip(path: Path) -> str:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in (
            ("lib/vector.dll", b"NEW-VECTOR-DLL-V2"),
            ("share/extension/vector--0.8.0.sql", b"CREATE TYPE vector;\n"),
            ("share/extension/vector.control", b"default_version = '0.8.0'\n"),
        ):
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data)
    return sha256_file(path)


def _seed_existing_install(prefix: Path) -> dict[str, str]:
    (prefix / "lib").mkdir(parents=True, exist_ok=True)
    (prefix / "share" / "extension").mkdir(parents=True, exist_ok=True)
    (prefix / "lib" / "vector.dll").write_bytes(b"OLD-VECTOR-DLL-V1")
    (prefix / "share" / "extension" / "vector.control").write_bytes(b"default_version = '0.7.0'\n")
    (prefix / "share" / "extension" / "unrelated.control").write_bytes(b"keep-me = true\n")
    return _snapshot_tree(prefix)


class TestApplyTransactionRollback(unittest.TestCase):
    def test_normal_multifile_apply_commits_with_zero_tmp_residue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_candidate_zip(pkg)
            prefix = root / "pg18-prefix"
            _seed_existing_install(prefix)
            target = root / "stage-target"

            res = install_with_apply(
                DEFAULT_FEED,
                DEFAULT_ASSETS,
                extension="vector",
                pg_major=18,
                payload_path=pkg,
                payload_sha256=pkg_sha,
                target_dir=target,
                apply_prefix=prefix,
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["apply"]["appliedCount"], 3)
            self.assertEqual((prefix / "lib" / "vector.dll").read_bytes(), b"NEW-VECTOR-DLL-V2")
            self.assertEqual((prefix / "share" / "extension" / "vector.control").read_bytes(), b"default_version = '0.8.0'\n")
            self.assertTrue((prefix / "share" / "extension" / "vector--0.8.0.sql").is_file())
            self.assertEqual((prefix / "share" / "extension" / "unrelated.control").read_bytes(), b"keep-me = true\n")
            self.assertEqual(list(prefix.rglob("*.tmp")), [])

    def test_fault_injection_mid_write_restores_exact_pre_apply_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_candidate_zip(pkg)
            prefix = root / "pg18-prefix"
            before = _seed_existing_install(prefix)
            target = root / "stage-target"

            # File index 0 (`lib/vector.dll`) is ALREADY replaced; fault hits on file index 1 (`vector--0.8.0.sql`)
            with self.assertRaises(ApplyRollbackError) as ctx:
                install_with_apply(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=pkg,
                    payload_sha256=pkg_sha,
                    target_dir=target,
                    apply_prefix=prefix,
                    fail_on_file_index=1,
                )
            self.assertTrue(ctx.exception.rolled_back)
            self.assertEqual(_snapshot_tree(prefix), before)
            self.assertEqual(list(prefix.rglob("*.tmp")), [])
            self.assertFalse((target / "pg18").exists())

    def test_fault_injection_later_file_verify_restores_exact_pre_apply_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_candidate_zip(pkg)
            prefix = root / "pg18-prefix"
            before = _seed_existing_install(prefix)
            target = root / "stage-target"

            # Fails during post-write verification of the 3rd file after 1st & 2nd files were already placed
            with self.assertRaises(ApplyRollbackError) as ctx:
                install_with_apply(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=pkg,
                    payload_sha256=pkg_sha,
                    target_dir=target,
                    apply_prefix=prefix,
                    fail_on_verify_file="share/extension/vector.control",
                )
            self.assertTrue(ctx.exception.rolled_back)
            self.assertEqual(_snapshot_tree(prefix), before)
            self.assertEqual(list(prefix.rglob("*.tmp")), [])
            self.assertFalse((target / "pg18").exists())

    def test_fault_injection_later_file_replace_restores_exact_pre_apply_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_candidate_zip(pkg)
            prefix = root / "pg18-prefix"
            before = _seed_existing_install(prefix)
            target = root / "stage-target"

            with self.assertRaises(ApplyRollbackError) as ctx:
                install_with_apply(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=pkg,
                    payload_sha256=pkg_sha,
                    target_dir=target,
                    apply_prefix=prefix,
                    fail_on_replace_file="share/extension/vector.control",
                )
            self.assertTrue(ctx.exception.rolled_back)
            self.assertEqual(_snapshot_tree(prefix), before)
            self.assertEqual(list(prefix.rglob("*.tmp")), [])
            self.assertFalse((target / "pg18").exists())

    def test_cli_install_apply_exit_codes_and_zero_partial_residue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_candidate_zip(pkg)
            prefix = root / "pg18-prefix"
            before = _seed_existing_install(prefix)
            target = root / "stage-target"

            # Failure path -> exit code 1, stderr JSON rolledBack=true, exact pre-apply state restored
            so, se = io.StringIO(), io.StringIO()
            with redirect_stdout(so), redirect_stderr(se):
                code = main([
                    "install",
                    "--extension", "vector",
                    "--pg-major", "18",
                    "--payload", str(pkg),
                    "--payload-sha256", pkg_sha,
                    "--target-dir", str(target),
                    "--apply",
                    "--apply-prefix", str(prefix),
                    "--fail-on-replace-file", "share/extension/vector.control",
                ])
            self.assertEqual(code, 1)
            self.assertEqual(so.getvalue(), "")
            err_doc = json.loads(se.getvalue())
            self.assertFalse(err_doc["ok"])
            self.assertTrue(err_doc["rolledBack"])
            self.assertEqual(_snapshot_tree(prefix), before)
            self.assertEqual(list(prefix.rglob("*.tmp")), [])

            # Success path -> exit code 0, all 3 files applied cleanly
            so2, se2 = io.StringIO(), io.StringIO()
            with redirect_stdout(so2), redirect_stderr(se2):
                code2 = main([
                    "install",
                    "--extension", "vector",
                    "--pg-major", "18",
                    "--payload", str(pkg),
                    "--payload-sha256", pkg_sha,
                    "--target-dir", str(target),
                    "--apply",
                    "--apply-prefix", str(prefix),
                ])
            self.assertEqual(code2, 0, msg=se2.getvalue())
            ok_doc = json.loads(so2.getvalue())
            self.assertTrue(ok_doc["ok"])
            self.assertEqual(ok_doc["apply"]["appliedCount"], 3)
            self.assertEqual(list(prefix.rglob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
