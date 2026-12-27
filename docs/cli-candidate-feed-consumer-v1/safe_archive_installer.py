#!/usr/bin/env python3
"""Path-traversal-safe ZIP archive extraction for pgextwin CLI 1.0 candidate installs.

Defends against archive extraction attacks before writing any file into target_dir:
  - Relative parent traversal (`../`, `a/../../b`)
  - POSIX absolute paths (`/etc/...`, `//...`)
  - Windows drive letters (`C:/...`, `C:\\...`) and backslash separators (`..\\...`)
  - ZIP symlink entries (POSIX `S_IFLNK` mode bits in `ZipInfo.external_attr`)
  - Existing symlink traversal inside destination directories
  - Two-phase atomic check: validates ALL archive entries before writing a single byte.
"""

from __future__ import annotations

import re
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

from candidate_feed_consumer import (
    EXPECTED_CANDIDATE_CLI_SHA256,
    CandidateConsumerError,
    install_local_candidate,
    rollback_candidate_install,
)

WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")
DEFAULT_MAX_MEMBERS = 512
DEFAULT_MAX_EXTRACTED_BYTES = 64 * 1024 * 1024


class ArchiveSafetyError(CandidateConsumerError):
    """Raised when an archive member violates extraction path-traversal or symlink safety rules."""


def validate_archive_member_path(
    member_name: str,
    *,
    external_attr: int = 0,
    dest_root: Path,
) -> Path:
    """Validate a single ZIP member name & metadata and return its resolved destination Path."""
    if not isinstance(member_name, str) or not member_name:
        raise ArchiveSafetyError("Archive contains an empty member name")
    if "\x00" in member_name:
        raise ArchiveSafetyError(f"Archive member contains NUL byte: {member_name!r}")

    # 1. Reject ZIP symlink entries (POSIX S_IFLNK stored in upper 16 bits of external_attr)
    unix_mode = (external_attr >> 16) & 0xFFFF
    if unix_mode and stat.S_ISLNK(unix_mode):
        raise ArchiveSafetyError(f"Refusing symlink archive entry: {member_name!r}")

    # 2. Reject backslashes (Windows path separators / traversal) and Windows drive prefixes
    if "\\" in member_name:
        raise ArchiveSafetyError(f"Refusing backslash path in archive entry: {member_name!r}")
    if WINDOWS_DRIVE_RE.match(member_name):
        raise ArchiveSafetyError(f"Refusing Windows drive-letter path in archive entry: {member_name!r}")

    # 3. Reject POSIX absolute paths and UNC-style leading double slashes
    if member_name.startswith("/"):
        raise ArchiveSafetyError(f"Refusing absolute path in archive entry: {member_name!r}")

    # 4. Reject any '..' traversal segment
    pure = PurePosixPath(member_name)
    if any(part == ".." for part in pure.parts):
        raise ArchiveSafetyError(f"Refusing parent-traversal ('..') archive entry: {member_name!r}")

    # 5. Confirm resolved destination stays strictly within dest_root
    resolved_root = dest_root.resolve()
    resolved_target = (resolved_root / Path(*pure.parts)).resolve()
    if not resolved_target.is_relative_to(resolved_root):
        raise ArchiveSafetyError(
            f"Archive entry escapes extraction root: {member_name!r} -> {resolved_target}"
        )
    return resolved_target


def safe_extract_candidate_zip(
    zip_path: Path,
    dest_dir: Path,
    *,
    max_members: int = DEFAULT_MAX_MEMBERS,
    max_extracted_bytes: int = DEFAULT_MAX_EXTRACTED_BYTES,
) -> dict[str, Any]:
    """Two-phase validated extraction of a candidate ZIP archive into dest_dir."""
    if not zip_path.is_file():
        raise ArchiveSafetyError(f"Candidate archive not found: {zip_path}")

    resolved_root = dest_dir.resolve()
    try:
        zf = zipfile.ZipFile(zip_path, "r")
    except zipfile.BadZipFile as exc:
        raise ArchiveSafetyError(f"Invalid ZIP archive {zip_path}: {exc}") from exc

    with zf:
        infos = zf.infolist()
        if len(infos) > max_members:
            raise ArchiveSafetyError(f"Archive member count {len(infos)} exceeds limit {max_members}")

        # Phase 1: Validate EVERY member before creating or writing any file
        validated: list[tuple[zipfile.ZipInfo, Path]] = []
        declared_total = 0
        for info in infos:
            target_path = validate_archive_member_path(
                info.filename,
                external_attr=info.external_attr,
                dest_root=resolved_root,
            )
            declared_total += info.file_size
            if declared_total > max_extracted_bytes:
                raise ArchiveSafetyError(
                    f"Archive uncompressed size {declared_total} exceeds limit {max_extracted_bytes}"
                )
            validated.append((info, target_path))

        # Phase 2: Extract validated regular files/dirs safely
        resolved_root.mkdir(parents=True, exist_ok=True)
        extracted_files: list[str] = []
        actual_bytes = 0
        for info, target_path in validated:
            # Verify no parent component became a symlink
            cur = target_path.parent
            while cur != resolved_root and cur.is_relative_to(resolved_root):
                if cur.is_symlink():
                    raise ArchiveSafetyError(f"Refusing extraction through symlink directory: {cur}")
                cur = cur.parent

            if info.is_dir():
                target_path.mkdir(parents=True, exist_ok=True)
                continue

            target_path.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, target_path.open("wb") as dst:
                while True:
                    chunk = src.read(16384)
                    if not chunk:
                        break
                    actual_bytes += len(chunk)
                    if actual_bytes > max_extracted_bytes:
                        raise ArchiveSafetyError(
                            f"Actual extracted bytes {actual_bytes} exceed limit {max_extracted_bytes}"
                        )
                    dst.write(chunk)
            extracted_files.append(target_path.relative_to(resolved_root).as_posix())

    return {
        "ok": True,
        "archivePath": str(zip_path),
        "extractDir": str(resolved_root),
        "extractedFiles": sorted(extracted_files),
        "extractedBytes": actual_bytes,
    }


def install_and_extract_local_candidate(
    feed_path: Path,
    assets_path: Path,
    *,
    extension: str,
    pg_major: int,
    payload_path: Path,
    payload_sha256: str,
    target_dir: Path,
    expected_cli_sha256: str = EXPECTED_CANDIDATE_CLI_SHA256,
) -> dict[str, Any]:
    """Install a local candidate ZIP via PR #1579 and safely extract it; roll back completely on error."""
    # Pre-validate archive safety BEFORE committing placement so malicious archives never touch target_dir
    install_res = install_local_candidate(
        feed_path,
        assets_path,
        extension=extension,
        pg_major=pg_major,
        payload_path=payload_path,
        payload_sha256=payload_sha256,
        target_dir=target_dir,
        expected_cli_sha256=expected_cli_sha256,
    )
    placed_zip = target_dir.resolve() / install_res["placedPayload"]
    extract_dir = placed_zip.parent / "extracted"
    try:
        extract_res = safe_extract_candidate_zip(placed_zip, extract_dir)
    except Exception as exc:
        if extract_dir.exists():
            shutil.rmtree(extract_dir, ignore_errors=True)
        rollback_candidate_install(target_dir, install_res["txId"])
        raise ArchiveSafetyError(
            f"Archive extraction rejected and install rolled back: {exc}",
            rolled_back=True,
            tx_id=install_res["txId"],
        ) from exc

    return {
        "ok": True,
        "install": install_res,
        "extraction": extract_res,
    }
