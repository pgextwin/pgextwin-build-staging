#!/usr/bin/env python3
"""Automated tests for real_feed_connector (list / verify / download)."""

from __future__ import annotations

import hashlib
import http.server
import io
import json
import tempfile
import threading
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from real_feed_connector import (
    EXIT_DOWNLOAD_ERROR,
    EXIT_NOT_FOUND,
    EXIT_OK,
    EXIT_VERIFICATION_ERROR,
    RealFeedError,
    download_from_real_feed,
    list_real_feed,
    main,
    verify_real_feed,
)

REPO_CANDIDATE_FEED = Path(__file__).resolve().parent / "fixtures" / "candidate-unsigned-feed.json"


def _make_sample_zip(path: Path, content: bytes = b"comment = 'real feed test'\r\n") -> tuple[str, int]:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("share/extension/credcheck.control", content)
    raw = path.read_bytes()
    return hashlib.sha256(raw).hexdigest(), len(raw)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


class TestRealFeedConnector(unittest.TestCase):
    def test_repo_candidate_unsigned_feed_lists_63_ext_296_slots_and_preserves_nulls(self) -> None:
        self.assertTrue(REPO_CANDIDATE_FEED.is_file())

        verified = verify_real_feed(REPO_CANDIDATE_FEED)
        self.assertTrue(verified["ok"])
        self.assertEqual(verified["schemaVersion"], "pgextwin.signed-feed-candidate/v1")
        self.assertEqual(verified["extensionCount"], 63)
        self.assertEqual(verified["packageCount"], 296)
        self.assertEqual(verified["determinedHashCount"], 0)
        self.assertEqual(verified["determinedUrlCount"], 0)
        self.assertFalse(verified["signatureVerified"])
        self.assertEqual(verified["verificationMode"], "non_signature_integrity_only")

        listed = list_real_feed(REPO_CANDIDATE_FEED, extension="anon", pg_major=18)
        self.assertEqual(listed["packageCount"], 1)
        pkg = listed["packages"][0]
        self.assertEqual(pkg["extension"], "anon")
        self.assertEqual(pkg["pgMajor"], 18)
        self.assertIsNone(pkg["downloadUrl"])
        self.assertIsNone(pkg["sha256"])
        self.assertIsNone(pkg["bytes"])
        self.assertIsNone(pkg["releaseTag"])

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RealFeedError) as ctx:
                download_from_real_feed(
                    REPO_CANDIDATE_FEED,
                    extension="anon",
                    pg_major=18,
                    dest_dir=Path(tmp) / "dl",
                )
            self.assertEqual(ctx.exception.code, "UNDETERMINED_RELEASE_ASSET")
            self.assertEqual(ctx.exception.exit_code, EXIT_DOWNLOAD_ERROR)

    def test_catalog_feed_v4_shared_list_verify_download_preserves_null_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            serve_dir = root / "serve"
            serve_dir.mkdir()
            zip_name = "credcheck-v6.0-pg18-windows-x64.zip"
            zip_sha, zip_len = _make_sample_zip(serve_dir / zip_name)

            # Verbatim pgextwin/catalog catalog-feed-v4 schema (no bytes field in v4).
            feed_v4 = {
                "schemaVersion": "pgextwin-signed-catalog-feed/v4",
                "repository": "pgextwin/catalog",
                "catalogCommit": "40d8e5a8a9ae3251a5ad8bf7fb77445048e4c6e1",
                "postgresqlMajors": ["15", "16", "17", "18"],
                "optionalPostgresqlMajor": "19",
                "verificationLevel": "CATALOG_FEED_SIGNED_CLAIM_ONLY",
                "extensionSignatureVerified": False,
                "publicationAuthorized": False,
                "installAuthorized": False,
                "extensions": [
                    {
                        "extension": "credcheck",
                        "latestReleaseTag": "credcheck/v6.0-windows.1",
                        "origin": "central",
                        "repositoryId": 1405931353,
                        "releases": [
                            {
                                "origin": "central",
                                "releaseTag": "credcheck/v6.0-windows.1",
                                "releaseId": 478690141,
                                "repository": "pgextwin/build",
                                "repositoryId": 1405931353,
                                "packages": [
                                    {
                                        "asset": zip_name,
                                        "assetId": 866757080,
                                        "downloadUrl": f"https://github.com/pgextwin/build/releases/download/credcheck/v6.0-windows.1/{zip_name}",
                                        "license": {"name": "PostgreSQL"},
                                        "origin": "central",
                                        "pgMajor": "18",
                                        "sha256": zip_sha,
                                        "version": "6.0",
                                        "zipProfile": "standard",
                                    }
                                ],
                            }
                        ],
                    }
                ],
            }
            feed_path = root / "catalog-latest.json"
            feed_path.write_text(json.dumps(feed_v4), encoding="utf-8")

            listed = list_real_feed(feed_path, extension="credcheck", pg_major=18)
            self.assertEqual(listed["packageCount"], 1)
            self.assertIsNone(listed["packages"][0]["bytes"])
            self.assertEqual(listed["packages"][0]["sha256"], zip_sha)

            verified = verify_real_feed(
                feed_path,
                asset_path=serve_dir / zip_name,
                extension="credcheck",
                pg_major=18,
            )
            self.assertTrue(verified["ok"])
            self.assertTrue(verified["assetVerification"]["matched"])
            self.assertIsNone(verified["assetVerification"]["expectedBytes"])
            self.assertEqual(verified["assetVerification"]["actualBytes"], zip_len)

            handler = lambda *a, **kw: _QuietHandler(*a, directory=str(serve_dir), **kw)
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                dl = download_from_real_feed(
                    feed_path,
                    extension="credcheck",
                    pg_major=18,
                    dest_dir=root / "dest",
                    url_override=f"http://127.0.0.1:{port}/{zip_name}",
                    allow_loopback_http=True,
                )
            finally:
                server.shutdown()
                server.server_close()

            self.assertTrue(dl["ok"])
            self.assertEqual(dl["actualSha256"], zip_sha)
            self.assertIsNone(dl["expectedBytes"])
            self.assertTrue(Path(dl["destPath"]).is_file())

    def test_catalog_feed_v1_validates_bytes_and_cleans_up_on_hash_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            serve_dir = root / "serve"
            serve_dir.mkdir()
            zip_name = "h3-v4.2.3-pg18-windows-x64.zip"
            zip_sha, zip_len = _make_sample_zip(serve_dir / zip_name, b"h3 payload\r\n")

            feed_v1 = {
                "schemaVersion": "pgextwin.catalog.feed/v1",
                "catalogCommit": "40d8e5a8a9ae3251a5ad8bf7fb77445048e4c6e1",
                "repository": "pgextwin/catalog",
                "catalogRepositoryId": 1512723737,
                "buildRepositoryId": 1512723678,
                "releaseTag": "feed-v1-test",
                "supportedPgMajors": [15, 16, 17, 18, 19],
                "verificationLevel": "CATALOG_FEED_SIGNED_CLAIM_ONLY",
                "extensionSignatureVerified": False,
                "publicationAuthorized": False,
                "installAuthorized": False,
                "items": [
                    {
                        "name": "h3",
                        "displayName": "h3",
                        "summary": "H3 geospatial indexing",
                        "category": "spatial",
                        "pgMajor": 18,
                        "releaseTag": "h3/v4.2.3-windows.2",
                        "assetName": zip_name,
                        "downloadUrl": f"https://github.com/pgextwin/build/releases/download/h3/v4.2.3-windows.2/{zip_name}",
                        "sha256": zip_sha,
                        "bytes": zip_len,
                        "zipProfile": "standard",
                        "origin": "central",
                        "version": "4.2.3",
                        "license": "Apache-2.0",
                        "githubRepository": "pgextwin/build",
                    }
                ],
            }
            feed_path = root / "feed-v1.json"
            feed_path.write_text(json.dumps(feed_v1), encoding="utf-8")

            verified = verify_real_feed(feed_path, asset_path=serve_dir / zip_name, extension="h3", pg_major=18)
            self.assertTrue(verified["ok"])
            self.assertEqual(verified["assetVerification"]["expectedBytes"], zip_len)

            # Tamper the served file (same length, different byte) and verify download cleans up.
            tampered_name = "tampered.zip"
            (serve_dir / tampered_name).write_bytes(b"X" * zip_len)
            handler = lambda *a, **kw: _QuietHandler(*a, directory=str(serve_dir), **kw)
            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            dest_dir = root / "dl_tampered"
            try:
                with self.assertRaises(RealFeedError) as ctx:
                    download_from_real_feed(
                        feed_path,
                        extension="h3",
                        pg_major=18,
                        dest_dir=dest_dir,
                        url_override=f"http://127.0.0.1:{port}/{tampered_name}",
                        allow_loopback_http=True,
                    )
                self.assertEqual(ctx.exception.code, "ASSET_HASH_MISMATCH")
                self.assertEqual(ctx.exception.exit_code, EXIT_VERIFICATION_ERROR)
            finally:
                server.shutdown()
                server.server_close()

            self.assertEqual(list(dest_dir.glob("*")), [])

    def test_registry_preparation_v1_preserves_null_release_asset_and_blocks_verify_asset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pending = {
                "schemaVersion": "pgextwin.registry-preparation/v1",
                "status": "PENDING_GENUINE_RELEASE_ASSETS",
                "publicationAuthorized": False,
                "realSignature": False,
                "registryV1Ready": False,
                "source": {"buildHead": "7c0402135dfc4930f88bd1c49566ca4c1f482d02"},
                "packages": [
                    {
                        "name": "vector",
                        "slots": [
                            {"architecture": "x64", "noticeRequired": False, "pgMajor": 18, "releaseAsset": None, "slot": "vector|18"}
                        ],
                    }
                ],
            }
            feed_path = root / "current.pending.json"
            feed_path.write_text(json.dumps(pending), encoding="utf-8")
            dummy_asset = root / "vector.zip"
            dummy_asset.write_bytes(b"dummy")

            listed = list_real_feed(feed_path, extension="vector", pg_major=18)
            self.assertEqual(listed["packageCount"], 1)
            self.assertIsNone(listed["packages"][0]["sha256"])
            self.assertIsNone(listed["packages"][0]["downloadUrl"])

            with self.assertRaises(RealFeedError) as ctx:
                verify_real_feed(feed_path, asset_path=dummy_asset, extension="vector", pg_major=18)
            self.assertEqual(ctx.exception.code, "UNDETERMINED_ASSET_HASH")
            self.assertEqual(ctx.exception.exit_code, EXIT_VERIFICATION_ERROR)

    def test_cli_json_contract_stdout_stderr_and_error_exit_codes(self) -> None:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            rc = main(["list", "--feed", str(REPO_CANDIDATE_FEED), "--extension", "vector", "--pg-major", "18", "--json"])
        self.assertEqual(rc, EXIT_OK)
        parsed = json.loads(out_buf.getvalue())
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["result"]["packageCount"], 1)
        self.assertEqual(err_buf.getvalue(), "")

        # Missing feed file -> EXIT_NOT_FOUND (3), pure JSON on stdout, diagnostic on stderr.
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            rc = main(["verify", "--feed", "/nonexistent/real-feed.json", "--json"])
        self.assertEqual(rc, EXIT_NOT_FOUND)
        parsed = json.loads(out_buf.getvalue())
        self.assertFalse(parsed["ok"])
        self.assertEqual(parsed["error"]["code"], "FEED_NOT_FOUND")
        self.assertIn("FEED_NOT_FOUND", err_buf.getvalue())

        # Invalid schema -> EXIT_VERIFICATION_ERROR (4).
        with tempfile.TemporaryDirectory() as tmp:
            bad_feed = Path(tmp) / "bad.json"
            bad_feed.write_text(json.dumps({"schemaVersion": "unknown/v99"}), encoding="utf-8")
            out_buf = io.StringIO()
            err_buf = io.StringIO()
            with redirect_stdout(out_buf), redirect_stderr(err_buf):
                rc = main(["verify", "--feed", str(bad_feed), "--json"])
            self.assertEqual(rc, EXIT_VERIFICATION_ERROR)
            parsed = json.loads(out_buf.getvalue())
            self.assertEqual(parsed["error"]["code"], "UNSUPPORTED_FEED_SCHEMA")
            self.assertIn("UNSUPPORTED_FEED_SCHEMA", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
