#!/usr/bin/env python3
"""Transactional multi-file `--apply` engine with full rollback & zero partial-apply residue.

Builds directly on PR #1579 (`candidate_feed_consumer.py`) and PR #1584 (`safe_archive_installer.py`)
to apply an extracted candidate package tree into an existing installation prefix atomically:
  - Captures an exact pre-apply backup snapshot in an isolated temporary directory
  - Writes each file via a temp file -> SHA-256 verification -> atomic `os.replace`
  - On ANY mid-apply failure (file write, post-write verify, or later-file replace), automatically:
      1. Removes all transient `.tmp` files
      2. Restores every overwritten pre-existing file byte-for-byte from backup
      3. Removes every newly created file and newly created empty directory
      4. Rolls back the staging install transaction in `target_dir`
  - Reports failure via non-zero CLI exit code (1) and structured JSON stderr.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

from candidate_feed_consumer import (
    DEFAULT_ASSETS,
    DEFAULT_FEED,
    EXPECTED_CANDIDATE_CLI_SHA256,
    CandidateConsumerError,
    _validate_safe_target_dir,
    rollback_candidate_install,
    sha256_file,
)
from safe_archive_installer import install_and_extract_local_candidate


class ApplyRollbackError(CandidateConsumerError):
    """Raised when `--apply` fails mid-way and has been rolled back to pre-apply state."""


def apply_extracted_candidate_tree(
    extracted_dir: Path,
    apply_prefix: Path,
    *,
    tx_id: str,
    fail_on_file_index: int | None = None,
    fail_on_verify_file: str | None = None,
    fail_on_replace_file: str | None = None,
) -> dict[str, Any]:
    """Apply all files from extracted_dir into apply_prefix transactionally with full rollback."""
    safe_prefix = _validate_safe_target_dir(apply_prefix)
    if not extracted_dir.is_dir():
        raise ApplyRollbackError(f"Extracted directory not found: {extracted_dir}", rolled_back=False, tx_id=tx_id)

    source_files = sorted(p for p in extracted_dir.rglob("*") if p.is_file())
    if not source_files:
        raise ApplyRollbackError("No files to apply in extracted candidate directory", rolled_back=False, tx_id=tx_id)

    prefix_existed = safe_prefix.exists()
    safe_prefix.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=f"pgextwin-apply-backup-{tx_id}-") as backup_str:
        backup_root = Path(backup_str)
        created_dirs: list[Path] = []
        touched_records: list[dict[str, Any]] = []
        temp_files_created: list[Path] = []

        # 1. Pre-apply backup snapshot for every target path
        for src in source_files:
            rel = src.relative_to(extracted_dir)
            dest = (safe_prefix / rel).resolve()
            if not dest.is_relative_to(safe_prefix):
                raise ApplyRollbackError(f"Refusing path outside apply_prefix: {rel}", rolled_back=False, tx_id=tx_id)

            # Track directories that do not exist yet
            ancestors: list[Path] = []
            cur = dest.parent
            while cur != safe_prefix and cur.is_relative_to(safe_prefix):
                if not cur.exists() and cur not in created_dirs:
                    ancestors.append(cur)
                cur = cur.parent
            for d in reversed(ancestors):
                if d not in created_dirs:
                    created_dirs.append(d)

            existed = dest.is_file()
            pre_sha = None
            backup_copy = None
            if existed:
                pre_sha = sha256_file(dest)
                backup_copy = backup_root / rel
                backup_copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, backup_copy)

            touched_records.append(
                {
                    "src": src,
                    "rel": rel.as_posix(),
                    "dest": dest,
                    "existedBefore": existed,
                    "preSha256": pre_sha,
                    "backupCopy": backup_copy,
                    "srcSha256": sha256_file(src),
                    "replaced": False,
                }
            )

        # 2. Multi-file transactional write -> verify -> atomic replace
        applied_files: list[str] = []
        try:
            for idx, rec in enumerate(touched_records):
                dest: Path = rec["dest"]
                dest.parent.mkdir(parents=True, exist_ok=True)

                tmp_dest = dest.parent / f".apply.{dest.name}.{tx_id}.tmp"
                temp_files_created.append(tmp_dest)
                shutil.copy2(rec["src"], tmp_dest)

                if fail_on_file_index is not None and idx == fail_on_file_index:
                    raise RuntimeError(f"Injected mid-apply write failure at file index {idx} ({rec['rel']})")

                # Post-write hash verification before replace
                if fail_on_verify_file is not None and rec["rel"] == fail_on_verify_file:
                    raise RuntimeError(f"Injected post-write verification failure on {rec['rel']}")
                if sha256_file(tmp_dest) != rec["srcSha256"]:
                    raise RuntimeError(f"Post-write SHA-256 mismatch on {rec['rel']}")

                if fail_on_replace_file is not None and rec["rel"] == fail_on_replace_file:
                    raise RuntimeError(f"Injected atomic replace failure on {rec['rel']}")

                os.replace(tmp_dest, dest)
                rec["replaced"] = True
                applied_files.append(rec["rel"])

            return {
                "ok": True,
                "txId": tx_id,
                "applyPrefix": str(safe_prefix),
                "appliedFiles": sorted(applied_files),
                "appliedCount": len(applied_files),
            }
        except Exception as exc:
            # 3. Full rollback: remove temp files, restore overwritten files, remove newly added files/dirs
            for tf in temp_files_created:
                if tf.exists():
                    try:
                        tf.unlink()
                    except OSError:
                        pass

            for rec in reversed(touched_records):
                dest = rec["dest"]
                if rec["existedBefore"]:
                    if rec["replaced"] or not dest.exists() or sha256_file(dest) != rec["preSha256"]:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(rec["backupCopy"], dest)
                else:
                    if dest.exists():
                        dest.unlink()

            for d in sorted(created_dirs, key=lambda p: len(p.parts), reverse=True):
                if d.is_dir():
                    try:
                        d.rmdir()
                    except OSError:
                        pass

            if not prefix_existed and safe_prefix.is_dir():
                try:
                    safe_prefix.rmdir()
                except OSError:
                    pass

            raise ApplyRollbackError(
                f"Apply failed mid-transaction and rolled back completely: {exc}",
                rolled_back=True,
                tx_id=tx_id,
            ) from exc


def install_with_apply(
    feed_path: Path,
    assets_path: Path,
    *,
    extension: str,
    pg_major: int,
    payload_path: Path,
    payload_sha256: str,
    target_dir: Path,
    apply_prefix: Path,
    expected_cli_sha256: str = EXPECTED_CANDIDATE_CLI_SHA256,
    fail_on_file_index: int | None = None,
    fail_on_verify_file: str | None = None,
    fail_on_replace_file: str | None = None,
) -> dict[str, Any]:
    """Install + safely extract candidate ZIP, then transactionally `--apply` into apply_prefix."""
    stage_res = install_and_extract_local_candidate(
        feed_path,
        assets_path,
        extension=extension,
        pg_major=pg_major,
        payload_path=payload_path,
        payload_sha256=payload_sha256,
        target_dir=target_dir,
        expected_cli_sha256=expected_cli_sha256,
    )
    tx_id = stage_res["install"]["txId"]
    extract_dir = Path(stage_res["extraction"]["extractDir"])
    try:
        apply_res = apply_extracted_candidate_tree(
            extract_dir,
            apply_prefix,
            tx_id=tx_id,
            fail_on_file_index=fail_on_file_index,
            fail_on_verify_file=fail_on_verify_file,
            fail_on_replace_file=fail_on_replace_file,
        )
    except Exception as exc:
        if extract_dir.exists():
            shutil.rmtree(extract_dir, ignore_errors=True)
        rollback_candidate_install(target_dir, tx_id)
        if isinstance(exc, ApplyRollbackError):
            raise
        raise ApplyRollbackError(
            f"Apply failed and both apply_prefix and target_dir were rolled back: {exc}",
            rolled_back=True,
            tx_id=tx_id,
        ) from exc

    return {
        "ok": True,
        "txId": tx_id,
        "isCandidateOnly": True,
        "isOfficialRelease": False,
        "signed": False,
        "install": stage_res["install"],
        "extraction": stage_res["extraction"],
        "apply": apply_res,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pgextwin-candidate-apply",
        description="Transactional `install --apply` entry point with automatic full rollback on failure.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_inst = sub.add_parser("install", help="Install, extract, and optionally `--apply` into a prefix.")
    p_inst.add_argument("--feed", type=Path, default=DEFAULT_FEED)
    p_inst.add_argument("--assets", type=Path, default=DEFAULT_ASSETS)
    p_inst.add_argument("--extension", required=True)
    p_inst.add_argument("--pg-major", type=int, required=True)
    p_inst.add_argument("--payload", type=Path, required=True)
    p_inst.add_argument("--payload-sha256", required=True)
    p_inst.add_argument("--target-dir", type=Path, required=True)
    p_inst.add_argument("--apply", action="store_true", required=True)
    p_inst.add_argument("--apply-prefix", type=Path, required=True)
    p_inst.add_argument("--expected-cli-sha256", default=EXPECTED_CANDIDATE_CLI_SHA256)
    p_inst.add_argument("--fail-on-file-index", type=int, default=None)
    p_inst.add_argument("--fail-on-verify-file", default=None)
    p_inst.add_argument("--fail-on-replace-file", default=None)

    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    try:
        res = install_with_apply(
            args.feed,
            args.assets,
            extension=args.extension,
            pg_major=args.pg_major,
            payload_path=args.payload,
            payload_sha256=args.payload_sha256,
            target_dir=args.target_dir,
            apply_prefix=args.apply_prefix,
            expected_cli_sha256=args.expected_cli_sha256,
            fail_on_file_index=args.fail_on_file_index,
            fail_on_verify_file=args.fail_on_verify_file,
            fail_on_replace_file=args.fail_on_replace_file,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    except CandidateConsumerError as exc:
        err = {
            "ok": False,
            "command": args.command,
            "error": str(exc),
            "rolledBack": exc.rolled_back,
            "txId": exc.tx_id,
        }
        print(json.dumps(err, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
