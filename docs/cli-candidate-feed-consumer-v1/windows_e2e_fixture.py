#!/usr/bin/env python3
"""Synthetic Windows PostgreSQL prefix E2E fixture helpers for CLI 1.0 candidate tests.

Models Windows-specific installation conditions deterministically across OSes:
  - Drive-letter prefixes (`C:\\Program Files\\PostgreSQL\\18`, `D:\\PG Staging\\...`)
  - Backslash separators and whitespace in directory/file names
  - CRLF (`\\r\\n`) line endings in `.control` and `.sql` extension files
  - Rejection of Windows system roots (`C:\\Windows`, `C:\\Windows\\System32`), UNC paths, and `..` traversal
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from typing import Any

from candidate_feed_consumer import CandidateConsumerError, sha256_file

WINDOWS_DRIVE_PREFIX_RE = re.compile(r"^([A-Za-z]):[\\/](.*)$")
FORBIDDEN_WINDOWS_ROOTS = frozenset({"windows", "system32", "syswow64"})


class WindowsFixturePathError(CandidateConsumerError):
    """Raised when a Windows-style path is malformed, unsafe, or attempts traversal."""


def normalize_windows_style_prefix(raw_windows_path: str, *, mount_root: Path) -> Path:
    """Validate a Windows drive-letter path and map it safely beneath mount_root."""
    if not isinstance(raw_windows_path, str) or not raw_windows_path.strip():
        raise WindowsFixturePathError("Windows path must be a non-empty string")
    if raw_windows_path.startswith("\\\\") or raw_windows_path.startswith("//"):
        raise WindowsFixturePathError(f"Refusing UNC network path: {raw_windows_path!r}")
    if "\x00" in raw_windows_path:
        raise WindowsFixturePathError("Refusing NUL byte in Windows path")

    m = WINDOWS_DRIVE_PREFIX_RE.match(raw_windows_path)
    if not m:
        raise WindowsFixturePathError(
            f"Expected Windows drive-letter path (e.g. C:\\Program Files\\PostgreSQL\\18), got {raw_windows_path!r}"
        )

    drive_letter = m.group(1).lower()
    remainder = m.group(2).replace("\\", "/")
    raw_parts = [p for p in remainder.split("/") if p not in ("", ".")]
    if not raw_parts:
        raise WindowsFixturePathError(f"Refusing bare drive root: {raw_windows_path!r}")
    if any(p == ".." for p in raw_parts):
        raise WindowsFixturePathError(f"Refusing parent traversal ('..') in Windows path: {raw_windows_path!r}")
    if raw_parts[0].lower() in FORBIDDEN_WINDOWS_ROOTS:
        raise WindowsFixturePathError(f"Refusing Windows system directory target: {raw_windows_path!r}")

    resolved_mount = mount_root.resolve()
    mapped = (resolved_mount / f"drive_{drive_letter}" / Path(*raw_parts)).resolve()
    if not mapped.is_relative_to(resolved_mount):
        raise WindowsFixturePathError(f"Mapped path escaped mount root: {mapped}")
    return mapped


def snapshot_directory(root: Path) -> dict[str, str]:
    """Return deterministic {relative_posix: sha256} map for all files under root."""
    if not root.exists():
        return {}
    return {
        p.relative_to(root).as_posix(): sha256_file(p)
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def create_synthetic_windows_pg_prefix(
    mount_root: Path,
    windows_prefix: str = r"C:\Program Files\PostgreSQL\18",
) -> dict[str, Any]:
    """Create a synthetic Windows PostgreSQL prefix with spaces and CRLF files."""
    mapped_prefix = normalize_windows_style_prefix(windows_prefix, mount_root=mount_root)
    (mapped_prefix / "bin").mkdir(parents=True, exist_ok=True)
    (mapped_prefix / "lib").mkdir(parents=True, exist_ok=True)
    (mapped_prefix / "share" / "extension").mkdir(parents=True, exist_ok=True)

    # Seed realistic pre-existing files including CRLF control files
    (mapped_prefix / "bin" / "postgres.exe").write_bytes(b"MZ-SYNTHETIC-PG18-STUB")
    (mapped_prefix / "lib" / "vector.dll").write_bytes(b"MZ-OLD-VECTOR-DLL-0.7.0")
    (mapped_prefix / "share" / "extension" / "vector.control").write_bytes(
        b"# vector extension\r\ncomment = 'vector data type'\r\ndefault_version = '0.7.0'\r\n"
    )
    (mapped_prefix / "share" / "extension" / "unrelated.control").write_bytes(
        b"# keep untouched\r\ndefault_version = '1.0.0'\r\n"
    )

    return {
        "windowsPrefix": windows_prefix,
        "mappedPrefix": mapped_prefix,
        "preSnapshot": snapshot_directory(mapped_prefix),
    }


def build_windows_crlf_candidate_zip(zip_path: Path) -> dict[str, Any]:
    """Build a valid candidate ZIP with Windows CRLF `.control` and `.sql` payloads."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    control_crlf = b"# vector extension\r\ncomment = 'vector data type'\r\ndefault_version = '0.8.0'\r\n"
    sql_crlf = b"-- pgextwin Windows candidate SQL\r\nCREATE TYPE vector;\r\n"
    dll_bytes = b"MZ-NEW-VECTOR-DLL-0.8.0-WIN-X64"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in (
            ("lib/vector.dll", dll_bytes),
            ("share/extension/vector--0.8.0.sql", sql_crlf),
            ("share/extension/vector.control", control_crlf),
        ):
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data)

    return {
        "zipPath": zip_path,
        "sha256": sha256_file(zip_path),
        "controlBytes": control_crlf,
        "sqlBytes": sql_crlf,
        "dllBytes": dll_bytes,
    }
