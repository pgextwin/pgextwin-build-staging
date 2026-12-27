#!/usr/bin/env python3
"""Unit tests for safe_archive_installer.py (archive path-traversal and symlink defense)."""

from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from candidate_feed_consumer import DEFAULT_ASSETS, DEFAULT_FEED, RECEIPT_FILENAME, sha256_file
from safe_archive_installer import (
    ArchiveSafetyError,
    install_and_extract_local_candidate,
    safe_extract_candidate_zip,
)


def _make_zip(path: Path, entries: list[tuple[str, bytes, int]]) -> str:
    """Create a ZIP file with explicit (filename, data, external_attr) tuples and return its SHA-256."""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data, ext_attr in entries:
            info = zipfile.ZipInfo(name)
            info.external_attr = ext_attr
            zf.writestr(info, data)
    return sha256_file(path)


class TestSafeArchiveInstaller(unittest.TestCase):
    def test_valid_candidate_zip_installs_and_extracts_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "vector-pg18.zip"
            pkg_sha = _make_zip(
                pkg,
                [
                    ("lib/vector.dll", b"VALID-DLL-BYTES", 0o100644 << 16),
                    ("share/extension/vector.control", b"default_version = '0.8.0'\n", 0o100644 << 16),
                ],
            )
            target = root / "install-target"
            res = install_and_extract_local_candidate(
                DEFAULT_FEED,
                DEFAULT_ASSETS,
                extension="vector",
                pg_major=18,
                payload_path=pkg,
                payload_sha256=pkg_sha,
                target_dir=target,
            )
            self.assertTrue(res["ok"])
            self.assertEqual(
                res["extraction"]["extractedFiles"],
                ["lib/vector.dll", "share/extension/vector.control"],
            )
            extracted_dll = target / "pg18" / "vector" / "extracted" / "lib" / "vector.dll"
            self.assertEqual(extracted_dll.read_bytes(), b"VALID-DLL-BYTES")
            receipt = json.loads((target / "pg18" / "vector" / RECEIPT_FILENAME).read_text(encoding="utf-8"))
            self.assertTrue(receipt["isCandidateOnly"])
            self.assertFalse(receipt["signed"])
            self.assertIsNone(receipt["officialReleaseTag"])

    def test_rejects_relative_parent_traversal_and_rolls_back(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "evil-rel.zip"
            pkg_sha = _make_zip(
                pkg,
                [
                    ("lib/ok.dll", b"OK", 0o100644 << 16),
                    ("../escaped.txt", b"PWNED", 0o100644 << 16),
                ],
            )
            target = root / "install-target"
            with self.assertRaises(ArchiveSafetyError) as ctx:
                install_and_extract_local_candidate(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=pkg,
                    payload_sha256=pkg_sha,
                    target_dir=target,
                )
            self.assertTrue(ctx.exception.rolled_back)
            self.assertIn("parent-traversal", str(ctx.exception))
            self.assertFalse((root / "escaped.txt").exists())
            self.assertFalse((target / "pg18").exists())

    def test_rejects_absolute_posix_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "evil-abs.zip"
            _make_zip(pkg, [("/etc/evil.conf", b"BAD", 0o100644 << 16)])
            extract_dir = root / "out"
            with self.assertRaisesRegex(ArchiveSafetyError, "Refusing absolute path"):
                safe_extract_candidate_zip(pkg, extract_dir)
            self.assertFalse(extract_dir.exists())

    def test_rejects_windows_drive_and_backslash_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for fname, pattern in (
                ("C:/Windows/System32/evil.dll", "Windows drive-letter"),
                ("C:\\evil.dll", "backslash"),
                ("..\\escaped.dll", "backslash"),
                ("sub\\..\\..\\escaped.dll", "backslash"),
            ):
                pkg = root / "evil-win.zip"
                _make_zip(pkg, [(fname, b"BAD", 0o100644 << 16)])
                extract_dir = root / "out-win"
                with self.assertRaisesRegex(ArchiveSafetyError, pattern):
                    safe_extract_candidate_zip(pkg, extract_dir)
                self.assertFalse(extract_dir.exists())

    def test_rejects_symlink_archive_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "evil-symlink.zip"
            # POSIX symlink mode 0o120777 in upper 16 bits
            _make_zip(pkg, [("lib/link_to_etc", b"/etc/passwd", 0o120777 << 16)])
            extract_dir = root / "out-sym"
            with self.assertRaisesRegex(ArchiveSafetyError, "Refusing symlink archive entry"):
                safe_extract_candidate_zip(pkg, extract_dir)
            self.assertFalse(extract_dir.exists())

    def test_two_phase_validation_leaves_zero_partial_files_on_mixed_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "mixed.zip"
            _make_zip(
                pkg,
                [
                    ("lib/first-valid.dll", b"VALID", 0o100644 << 16),
                    ("nested/../../escape.dll", b"BAD", 0o100644 << 16),
                ],
            )
            extract_dir = root / "out-mixed"
            with self.assertRaises(ArchiveSafetyError):
                safe_extract_candidate_zip(pkg, extract_dir)
            self.assertFalse(extract_dir.exists())


if __name__ == "__main__":
    unittest.main()
