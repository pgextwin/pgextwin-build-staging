#!/usr/bin/env python3
"""Unified single-entry-point CLI for pgextwin CLI 1.0 unsigned candidate feed workflow.

Wires `list`, `download`, `verify`, `install`, and `rollback` directly onto the existing
PR #1579 (`candidate_feed_consumer.py`) and PR #1580 (`candidate_feed_downloader.py`)
implementations with zero duplicated verification, download, placement, or rollback logic.

Exit codes:
  0 : Success
  1 : Candidate verification, download policy, placement, or rollback error
  2 : Invalid CLI arguments / usage error
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

from candidate_feed_consumer import (
    DEFAULT_ASSETS,
    DEFAULT_FEED,
    EXPECTED_CANDIDATE_CLI_SHA256,
    CandidateConsumerError,
    install_local_candidate,
    list_candidate_entries,
    rollback_candidate_install,
    sha256_file,
    verify_candidate_feed,
)
from candidate_feed_downloader import (
    DEFAULT_MAX_ASSET_BYTES,
    DEFAULT_MAX_FEED_BYTES,
    DEFAULT_TIMEOUT_SECONDS,
    CandidateDownloadError,
    _safe_asset_filename,
    download_verify_and_install,
    fetch_candidate_file,
)


def _add_feed_source_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--feed", type=Path, default=DEFAULT_FEED, help="Local candidate feed JSON path.")
    parser.add_argument("--assets", type=Path, default=DEFAULT_ASSETS, help="Local candidate assets JSON path.")
    parser.add_argument("--feed-url", default=None, help="Optional remote HTTPS candidate feed URL.")
    parser.add_argument("--assets-url", default=None, help="Optional remote HTTPS candidate assets URL.")
    parser.add_argument("--expected-cli-sha256", default=EXPECTED_CANDIDATE_CLI_SHA256)
    parser.add_argument("--max-feed-bytes", type=int, default=DEFAULT_MAX_FEED_BYTES)
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument(
        "--allow-loopback-http",
        action="store_true",
        help="Test-only flag permitting HTTP strictly on loopback hosts (127.0.0.1/localhost/::1).",
    )


def _resolve_feed_paths(args: argparse.Namespace, stage_dir: Path) -> tuple[Path, Path]:
    if args.feed_url or args.assets_url:
        if not (args.feed_url and args.assets_url):
            raise CandidateDownloadError("Both --feed-url and --assets-url must be provided together.")
        staged_feed = stage_dir / "candidate-unsigned-feed.json"
        staged_assets = stage_dir / "candidate-feed-assets.json"
        fetch_candidate_file(
            args.feed_url,
            staged_feed,
            max_bytes=args.max_feed_bytes,
            timeout_seconds=args.timeout,
            allow_loopback_http=args.allow_loopback_http,
        )
        fetch_candidate_file(
            args.assets_url,
            staged_assets,
            max_bytes=args.max_feed_bytes,
            timeout_seconds=args.timeout,
            allow_loopback_http=args.allow_loopback_http,
        )
        return staged_feed, staged_assets
    return args.feed, args.assets


def _cmd_list(args: argparse.Namespace) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="pgextwin-cli-list-") as tmp:
        feed_p, assets_p = _resolve_feed_paths(args, Path(tmp))
        return list_candidate_entries(
            feed_p,
            assets_p,
            pg_major=args.pg_major,
            extension=args.extension,
            expected_cli_sha256=args.expected_cli_sha256,
        )


def _cmd_verify(args: argparse.Namespace) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="pgextwin-cli-verify-") as tmp:
        feed_p, assets_p = _resolve_feed_paths(args, Path(tmp))
        res = verify_candidate_feed(feed_p, assets_p, args.expected_cli_sha256)
        out = {k: v for k, v in res.items() if k != "feed"}
        if args.payload is not None:
            if not args.payload_sha256:
                raise CandidateConsumerError("--payload-sha256 is required when --payload is specified.")
            if not args.payload.is_file():
                raise CandidateConsumerError(f"Payload file not found: {args.payload}")
            actual = sha256_file(args.payload)
            if actual != args.payload_sha256:
                raise CandidateConsumerError(
                    f"Payload SHA-256 mismatch: actual={actual}, expected={args.payload_sha256}"
                )
            out["payloadVerified"] = True
            out["payloadSha256"] = actual
        return out


def _cmd_download(args: argparse.Namespace) -> dict[str, Any]:
    out_dir: Path = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_name = _safe_asset_filename(args.asset_url)

    feed_dest = out_dir / "candidate-unsigned-feed.json"
    assets_dest = out_dir / "candidate-feed-assets.json"
    asset_dest = out_dir / asset_name

    with tempfile.TemporaryDirectory(prefix="pgextwin-cli-dl-") as tmp:
        stage = Path(tmp)
        s_feed = stage / "candidate-unsigned-feed.json"
        s_assets = stage / "candidate-feed-assets.json"
        s_asset = stage / asset_name

        feed_dl = fetch_candidate_file(
            args.feed_url,
            s_feed,
            max_bytes=args.max_feed_bytes,
            timeout_seconds=args.timeout,
            allow_loopback_http=args.allow_loopback_http,
        )
        assets_dl = fetch_candidate_file(
            args.assets_url,
            s_assets,
            max_bytes=args.max_feed_bytes,
            timeout_seconds=args.timeout,
            allow_loopback_http=args.allow_loopback_http,
        )
        verified = verify_candidate_feed(s_feed, s_assets, args.expected_cli_sha256)

        asset_dl = fetch_candidate_file(
            args.asset_url,
            s_asset,
            max_bytes=args.max_asset_bytes,
            timeout_seconds=args.timeout,
            allow_loopback_http=args.allow_loopback_http,
        )
        if asset_dl["sha256"] != args.asset_sha256:
            raise CandidateConsumerError(
                f"Downloaded asset SHA-256 mismatch: actual={asset_dl['sha256']}, expected={args.asset_sha256}"
            )

        feed_dest.write_bytes(s_feed.read_bytes())
        assets_dest.write_bytes(s_assets.read_bytes())
        asset_dest.write_bytes(s_asset.read_bytes())

    return {
        "ok": True,
        "isCandidateOnly": True,
        "isOfficialRelease": False,
        "signed": False,
        "signatureVerificationStatus": verified["signatureVerificationStatus"],
        "outputDir": str(out_dir),
        "feedPath": str(feed_dest),
        "assetsPath": str(assets_dest),
        "assetPath": str(asset_dest),
        "feedSha256": feed_dl["sha256"],
        "assetsSha256": assets_dl["sha256"],
        "assetSha256": asset_dl["sha256"],
    }


def _cmd_install(args: argparse.Namespace) -> dict[str, Any]:
    if args.asset_url:
        if not (args.feed_url and args.assets_url):
            raise CandidateDownloadError(
                "Network install requires --feed-url, --assets-url, and --asset-url together."
            )
        return download_verify_and_install(
            feed_url=args.feed_url,
            assets_url=args.assets_url,
            asset_url=args.asset_url,
            extension=args.extension,
            pg_major=args.pg_major,
            expected_asset_sha256=args.payload_sha256,
            target_dir=args.target_dir,
            expected_cli_sha256=args.expected_cli_sha256,
            max_feed_bytes=args.max_feed_bytes,
            max_asset_bytes=args.max_asset_bytes,
            timeout_seconds=args.timeout,
            allow_loopback_http=args.allow_loopback_http,
            fail_after_write=args.fail_after_write,
        )
    if args.payload is None:
        raise CandidateConsumerError("Provide either --payload (local file) or --asset-url (remote download).")
    return install_local_candidate(
        args.feed,
        args.assets,
        extension=args.extension,
        pg_major=args.pg_major,
        payload_path=args.payload,
        payload_sha256=args.payload_sha256,
        target_dir=args.target_dir,
        expected_cli_sha256=args.expected_cli_sha256,
        fail_after_write=args.fail_after_write,
    )


def _cmd_rollback(args: argparse.Namespace) -> dict[str, Any]:
    return rollback_candidate_install(args.target_dir, args.tx_id)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pgextwin-candidate",
        description=(
            "Unified CLI 1.0 unsigned candidate entry point (list / download / verify / install / rollback). "
            "Candidate-only; never claims real signature verification and keeps official Release values null."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List extensions and PG majors from a verified candidate feed.")
    _add_feed_source_args(p_list)
    p_list.add_argument("--pg-major", type=int, default=None)
    p_list.add_argument("--extension", default=None)

    p_dl = sub.add_parser("download", help="Download and verify candidate feed, assets manifest, and payload.")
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

    p_verify = sub.add_parser("verify", help="Verify unsigned candidate feed, assets manifest, and optional payload.")
    _add_feed_source_args(p_verify)
    p_verify.add_argument("--payload", type=Path, default=None)
    p_verify.add_argument("--payload-sha256", default=None)

    p_install = sub.add_parser("install", help="Install a verified candidate payload locally or via download.")
    _add_feed_source_args(p_install)
    p_install.add_argument("--extension", required=True)
    p_install.add_argument("--pg-major", type=int, required=True)
    p_install.add_argument("--payload", type=Path, default=None)
    p_install.add_argument("--asset-url", default=None)
    p_install.add_argument("--payload-sha256", required=True)
    p_install.add_argument("--target-dir", type=Path, required=True)
    p_install.add_argument("--max-asset-bytes", type=int, default=DEFAULT_MAX_ASSET_BYTES)
    p_install.add_argument("--fail-after-write", action="store_true")

    p_rollback = sub.add_parser("rollback", help="Restore target directory to exact pre-install state.")
    p_rollback.add_argument("--target-dir", type=Path, required=True)
    p_rollback.add_argument("--tx-id", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    handlers = {
        "list": _cmd_list,
        "download": _cmd_download,
        "verify": _cmd_verify,
        "install": _cmd_install,
        "rollback": _cmd_rollback,
    }
    try:
        result = handlers[args.command](args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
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
