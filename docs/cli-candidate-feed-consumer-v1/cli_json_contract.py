#!/usr/bin/env python3
"""Stable exit-code taxonomy and `--json` stdout/stderr contract for CLI 1.0 candidate.

Wires `list`, `download`, `verify`, `install` (including `--apply`), and `rollback`
onto the existing PR #1579–#1586 modules with:
  - Stable, deterministic exit codes:
      0 : EXIT_OK
      2 : EXIT_USAGE_ERROR
      3 : EXIT_NOT_FOUND
      4 : EXIT_VERIFICATION_FAILED
      5 : EXIT_DOWNLOAD_FAILED
      6 : EXIT_INSTALL_FAILED
  - Strict `--json` stdout/stderr separation:
      When `--json` is passed, `stdout` emits ONLY a single machine-readable JSON object
      (`pgextwin.cli-result/v1`) on BOTH success and failure, with all required fields.
      Diagnostics and progress lines are strictly isolated to `stderr`.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from contextlib import redirect_stderr
from pathlib import Path
from typing import Any

from apply_transaction import ApplyRollbackError, install_with_apply
from candidate_feed_consumer import (
    DEFAULT_ASSETS,
    DEFAULT_FEED,
    EXPECTED_CANDIDATE_CLI_SHA256,
    CandidateConsumerError,
)
from candidate_feed_downloader import (
    DEFAULT_MAX_ASSET_BYTES,
    DEFAULT_MAX_FEED_BYTES,
    DEFAULT_TIMEOUT_SECONDS,
    CandidateDownloadError,
)
from pgextwin_candidate_cli import (
    _add_feed_source_args,
    _cmd_download,
    _cmd_install,
    _cmd_list,
    _cmd_rollback,
    _cmd_verify,
)
from safe_archive_installer import ArchiveSafetyError

CLI_RESULT_SCHEMA_VERSION = "pgextwin.cli-result/v1"

EXIT_OK = 0
EXIT_USAGE_ERROR = 2
EXIT_NOT_FOUND = 3
EXIT_VERIFICATION_FAILED = 4
EXIT_DOWNLOAD_FAILED = 5
EXIT_INSTALL_FAILED = 6

ERROR_CODE_BY_EXIT = {
    EXIT_OK: None,
    EXIT_USAGE_ERROR: "USAGE_ERROR",
    EXIT_NOT_FOUND: "NOT_FOUND",
    EXIT_VERIFICATION_FAILED: "VERIFICATION_FAILED",
    EXIT_DOWNLOAD_FAILED: "DOWNLOAD_FAILED",
    EXIT_INSTALL_FAILED: "INSTALL_FAILED",
}


class _NonExitingArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that raises ValueError on usage errors instead of calling sys.exit."""

    def error(self, message: str) -> None:  # type: ignore[override]
        raise ValueError(message)


def classify_error(exc: Exception) -> tuple[int, str]:
    """Map an exception deterministically to (exitCode, errorCode)."""
    if isinstance(exc, (ApplyRollbackError, ArchiveSafetyError)):
        return EXIT_INSTALL_FAILED, "INSTALL_FAILED"
    if isinstance(exc, CandidateDownloadError):
        return EXIT_DOWNLOAD_FAILED, "DOWNLOAD_FAILED"

    msg = str(exc).lower()
    if any(
        needle in msg
        for needle in (
            "not found",
            "not supported for",
            "journal not found",
            "no files to apply",
        )
    ):
        return EXIT_NOT_FOUND, "NOT_FOUND"

    if any(
        needle in msg
        for needle in (
            "sha-256 mismatch",
            "tamper",
            "schema mismatch",
            "rejected non-null official",
            "must remain null",
            "invalid json",
            "invalid candidate",
            "slot count sum mismatch",
        )
    ):
        return EXIT_VERIFICATION_FAILED, "VERIFICATION_FAILED"

    if any(
        needle in msg
        for needle in (
            "install failed",
            "rolled back",
            "refusing unsafe target directory",
            "path traversal",
            "archive",
        )
    ):
        return EXIT_INSTALL_FAILED, "INSTALL_FAILED"

    return EXIT_INSTALL_FAILED, "INSTALL_FAILED"


def build_contract_parser() -> _NonExitingArgumentParser:
    parser = _NonExitingArgumentParser(
        prog="pgextwin-candidate",
        description="CLI 1.0 candidate entry point with stable exit codes and --json contract.",
    )
    parser.add_argument("--json", dest="json_output", action="store_true", help="Emit machine-readable JSON on stdout.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List extensions and PG majors from a verified candidate feed.")
    p_list.add_argument("--json", dest="json_output", action="store_true")
    _add_feed_source_args(p_list)
    p_list.add_argument("--pg-major", type=int, default=None)
    p_list.add_argument("--extension", default=None)

    p_dl = sub.add_parser("download", help="Download and verify candidate feed, assets, and payload.")
    p_dl.add_argument("--json", dest="json_output", action="store_true")
    p_dl.add_argument("--feed-url", required=True)
    p_dl.add_argument("--assets-url", required=True)
    p_dl.add_argument("--asset-url", required=True)
    p_dl.add_argument("--asset-sha256", required=True)
    p_dl.add_argument("--output-dir", type=Path, required=True)
    p_dl.add_argument("--expected-cli-sha256", default=EXPECTED_CANDIDATE_CLI_SHA256)
    p_dl.add_argument("--max-feed-bytes", type=int, default=DEFAULT_MAX_FEED_BYTES)
    p_dl.add_argument("--max-asset-bytes", type=int, default=DEFAULT_MAX_ASSET_BYTES)
    p_dl.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS)
    p_dl.add_argument("--allow-loopback-http", action="store_true")

    p_verify = sub.add_parser("verify", help="Verify unsigned candidate feed, assets, and optional payload.")
    p_verify.add_argument("--json", dest="json_output", action="store_true")
    _add_feed_source_args(p_verify)
    p_verify.add_argument("--payload", type=Path, default=None)
    p_verify.add_argument("--payload-sha256", default=None)

    p_install = sub.add_parser("install", help="Install a verified candidate payload locally, via download, or with --apply.")
    p_install.add_argument("--json", dest="json_output", action="store_true")
    _add_feed_source_args(p_install)
    p_install.add_argument("--extension", required=True)
    p_install.add_argument("--pg-major", type=int, required=True)
    p_install.add_argument("--payload", type=Path, default=None)
    p_install.add_argument("--asset-url", default=None)
    p_install.add_argument("--payload-sha256", required=True)
    p_install.add_argument("--target-dir", type=Path, required=True)
    p_install.add_argument("--max-asset-bytes", type=int, default=DEFAULT_MAX_ASSET_BYTES)
    p_install.add_argument("--fail-after-write", action="store_true")
    p_install.add_argument("--apply", action="store_true")
    p_install.add_argument("--apply-prefix", type=Path, default=None)
    p_install.add_argument("--fail-on-file-index", type=int, default=None)
    p_install.add_argument("--fail-on-verify-file", default=None)
    p_install.add_argument("--fail-on-replace-file", default=None)

    p_rollback = sub.add_parser("rollback", help="Restore target directory to exact pre-install state.")
    p_rollback.add_argument("--json", dest="json_output", action="store_true")
    p_rollback.add_argument("--target-dir", type=Path, required=True)
    p_rollback.add_argument("--tx-id", required=True)

    return parser


def _make_envelope(
    *,
    ok: bool,
    command: str | None,
    exit_code: int,
    error_code: str | None,
    error: str | None,
    rolled_back: bool,
    result: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "schemaVersion": CLI_RESULT_SCHEMA_VERSION,
        "ok": ok,
        "command": command,
        "exitCode": exit_code,
        "errorCode": error_code,
        "error": error,
        "rolledBack": rolled_back,
        "result": result,
    }


def _dispatch_command(args: argparse.Namespace) -> dict[str, Any]:
    if args.command == "list":
        res = _cmd_list(args)
        if args.extension is not None and res["matchedExtensions"] == 0:
            raise CandidateConsumerError(f"Extension {args.extension!r} not found in candidate feed")
        return res
    if args.command == "download":
        return _cmd_download(args)
    if args.command == "verify":
        return _cmd_verify(args)
    if args.command == "install":
        if args.apply:
            if args.payload is None or args.apply_prefix is None:
                raise ValueError("--apply requires both --payload and --apply-prefix")
            return install_with_apply(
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
        return _cmd_install(args)
    if args.command == "rollback":
        return _cmd_rollback(args)
    raise ValueError(f"Unknown command: {args.command}")


def main(argv: list[str] | None = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    wants_json = "--json" in raw_argv
    parser = build_contract_parser()

    parse_err_buf = io.StringIO()
    try:
        with redirect_stderr(parse_err_buf):
            args = parser.parse_args(raw_argv)
    except SystemExit as exc:
        # e.g., --help exits with 0
        code = int(exc.code) if isinstance(exc.code, int) else EXIT_USAGE_ERROR
        return code
    except ValueError as exc:
        err_msg = str(exc)
        print(f"[diag] usage_error: {err_msg}", file=sys.stderr)
        if wants_json:
            env = _make_envelope(
                ok=False,
                command=None,
                exit_code=EXIT_USAGE_ERROR,
                error_code="USAGE_ERROR",
                error=err_msg,
                rolled_back=False,
                result=None,
            )
            print(json.dumps(env, ensure_ascii=False, indent=2))
        return EXIT_USAGE_ERROR

    use_json = bool(wants_json or getattr(args, "json_output", False))
    print(f"[diag] command={args.command} json={str(use_json).lower()}", file=sys.stderr)

    try:
        res = _dispatch_command(args)
    except ValueError as exc:
        if isinstance(exc, CandidateConsumerError):
            exit_code, error_code = classify_error(exc)
            rolled_back = exc.rolled_back
        else:
            exit_code, error_code = EXIT_USAGE_ERROR, "USAGE_ERROR"
            rolled_back = False

        print(f"[diag] command={args.command} exit={exit_code} code={error_code}: {exc}", file=sys.stderr)
        if use_json:
            env = _make_envelope(
                ok=False,
                command=args.command,
                exit_code=exit_code,
                error_code=error_code,
                error=str(exc),
                rolled_back=rolled_back,
                result=None,
            )
            print(json.dumps(env, ensure_ascii=False, indent=2))
        return exit_code

    print(f"[diag] command={args.command} exit={EXIT_OK} status=ok", file=sys.stderr)
    if use_json:
        env = _make_envelope(
            ok=True,
            command=args.command,
            exit_code=EXIT_OK,
            error_code=None,
            error=None,
            rolled_back=False,
            result=res,
        )
        print(json.dumps(env, ensure_ascii=False, indent=2))
    else:
        print(f"OK ({args.command})")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
