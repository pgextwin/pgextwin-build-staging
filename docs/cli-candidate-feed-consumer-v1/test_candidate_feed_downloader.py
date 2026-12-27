#!/usr/bin/env python3
"""End-to-end and security policy tests for candidate_feed_downloader.py."""

from __future__ import annotations

import hashlib
import http.server
import io
import json
import threading
import time
import tempfile
import unittest
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from candidate_feed_consumer import (
    DEFAULT_ASSETS,
    DEFAULT_FEED,
    RECEIPT_FILENAME,
    CandidateConsumerError,
    rollback_candidate_install,
    sha256_file,
)
from candidate_feed_downloader import (
    CandidateDownloadError,
    _StrictRedirectHandler,
    download_verify_and_install,
    fetch_candidate_file,
    main,
)


ASSET_BYTES = b"PK\x03\x04pgextwin-candidate-vector-pg18-asset-bytes"
ASSET_SHA256 = hashlib.sha256(ASSET_BYTES).hexdigest()
TAMPERED_ASSET_BYTES = b"PK\x03\x04TAMPERED-ASSET-BYTES-DO-NOT-INSTALL"


class _FixtureHandler(http.server.BaseHTTPRequestHandler):
    feed_bytes = DEFAULT_FEED.read_bytes()
    assets_bytes = DEFAULT_ASSETS.read_bytes()

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def _send(self, code: int, body: bytes, content_type: str = "application/octet-stream", *, send_length: bool = True) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        if send_length:
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/candidate-unsigned-feed.json":
            self._send(200, self.feed_bytes, "application/json")
        elif self.path == "/candidate-feed-assets.json":
            self._send(200, self.assets_bytes, "application/json")
        elif self.path == "/feed-non-null-official.json":
            doc = json.loads(self.feed_bytes.decode("utf-8"))
            doc["officialReleaseFields"]["releaseTag"] = "v1.0.0-fabricated"
            raw = (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode("utf-8")
            self._send(200, raw, "application/json")
        elif self.path == "/assets/vector-pg18.zip":
            self._send(200, ASSET_BYTES)
        elif self.path == "/assets/vector-pg18-tampered.zip":
            self._send(200, TAMPERED_ASSET_BYTES)
        elif self.path == "/assets/oversized-declared.zip":
            self._send(200, b"X" * 4096)
        elif self.path == "/assets/oversized-stream.zip":
            # Omit Content-Length to exercise streaming size cap
            self._send(200, b"Y" * 4096, send_length=False)
        elif self.path == "/assets/slow-timeout.zip":
            time.sleep(0.5)
            try:
                self._send(200, ASSET_BYTES)
            except BrokenPipeError:
                pass
        elif self.path == "/redirect-external":
            self.send_response(302)
            self.send_header("Location", "https://evil.example.invalid/assets/vector-pg18.zip")
            self.end_headers()
        else:
            self._send(404, b"not found")


class TestCandidateFeedDownloader(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _FixtureHandler)
        cls.port = cls.server.server_address[1]
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_e2e_download_verify_install_and_explicit_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "candidate-root"
            res = download_verify_and_install(
                feed_url=f"{self.base}/candidate-unsigned-feed.json",
                assets_url=f"{self.base}/candidate-feed-assets.json",
                asset_url=f"{self.base}/assets/vector-pg18.zip",
                extension="vector",
                pg_major=18,
                expected_asset_sha256=ASSET_SHA256,
                target_dir=target,
                allow_loopback_http=True,
            )
            self.assertTrue(res["ok"])
            self.assertTrue(res["isCandidateOnly"])
            self.assertFalse(res["signed"])
            self.assertEqual(res["signatureVerificationStatus"], "NOT_APPLICABLE_UNSIGNED_CANDIDATE")

            placed = target / "pg18" / "vector" / "vector-pg18.zip"
            receipt_p = target / "pg18" / "vector" / RECEIPT_FILENAME
            self.assertTrue(placed.is_file())
            self.assertEqual(sha256_file(placed), ASSET_SHA256)
            receipt = json.loads(receipt_p.read_text(encoding="utf-8"))
            self.assertIsNone(receipt["officialReleaseTag"])
            self.assertIsNone(receipt["officialAssetUrl"])
            self.assertIsNone(receipt["officialAssetSha256"])

            rb = rollback_candidate_install(target, res["install"]["txId"])
            self.assertEqual(rb["status"], "rolled_back")
            self.assertFalse(placed.exists())
            self.assertFalse((target / "pg18").exists())

    def test_tampered_asset_rejected_and_preexisting_placement_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "candidate-root"
            preexisting = target / "pg18" / "vector" / "vector-pg18-tampered.zip"
            preexisting.parent.mkdir(parents=True, exist_ok=True)
            preexisting.write_bytes(b"EXISTING-VALID-INSTALL")

            with self.assertRaisesRegex(CandidateConsumerError, "Local payload SHA-256 mismatch"):
                download_verify_and_install(
                    feed_url=f"{self.base}/candidate-unsigned-feed.json",
                    assets_url=f"{self.base}/candidate-feed-assets.json",
                    asset_url=f"{self.base}/assets/vector-pg18-tampered.zip",
                    extension="vector",
                    pg_major=18,
                    expected_asset_sha256=ASSET_SHA256,
                    target_dir=target,
                    allow_loopback_http=True,
                )
            # Pre-existing file must remain completely untouched
            self.assertEqual(preexisting.read_bytes(), b"EXISTING-VALID-INSTALL")
            self.assertFalse((target / "pg18" / "vector" / RECEIPT_FILENAME).exists())

    def test_non_null_official_field_in_downloaded_feed_rejected_before_placement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "candidate-root"
            with self.assertRaisesRegex(CandidateConsumerError, "officialReleaseFields.releaseTag"):
                download_verify_and_install(
                    feed_url=f"{self.base}/feed-non-null-official.json",
                    assets_url=f"{self.base}/candidate-feed-assets.json",
                    asset_url=f"{self.base}/assets/vector-pg18.zip",
                    extension="vector",
                    pg_major=18,
                    expected_asset_sha256=ASSET_SHA256,
                    target_dir=target,
                    allow_loopback_http=True,
                )
            self.assertFalse(target.exists())

    def test_https_only_enforced_and_loopback_http_separated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "out.bin"
            # Remote HTTP is ALWAYS rejected even with allow_loopback_http=True
            with self.assertRaisesRegex(CandidateDownloadError, "Refusing insecure HTTP URL"):
                fetch_candidate_file(
                    "http://example.invalid/candidate-unsigned-feed.json",
                    dest,
                    allow_loopback_http=True,
                )
            # Loopback HTTP is rejected by default (allow_loopback_http=False)
            with self.assertRaisesRegex(CandidateDownloadError, "Refusing insecure HTTP URL"):
                fetch_candidate_file(
                    f"{self.base}/candidate-unsigned-feed.json",
                    dest,
                    allow_loopback_http=False,
                )
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_redirect_to_unexpected_host_rejected_and_no_temp_left(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "asset.zip"
            with self.assertRaisesRegex(CandidateDownloadError, "Refusing redirect to unexpected host"):
                fetch_candidate_file(
                    f"{self.base}/redirect-external",
                    dest,
                    allow_loopback_http=True,
                )
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_https_to_http_downgrade_redirect_rejected(self) -> None:
        handler = _StrictRedirectHandler(
            allowed_hosts=frozenset({"candidates.example.invalid"}),
            allow_loopback_http=True,
        )
        req = urllib.request.Request("https://candidates.example.invalid/feed.json")
        with self.assertRaisesRegex(CandidateDownloadError, "Refusing HTTP downgrade redirect"):
            handler.redirect_request(
                req,
                None,
                302,
                "Found",
                {},
                "http://candidates.example.invalid/feed.json",
            )

    def test_size_limit_exceeded_declared_and_streaming_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            with self.assertRaisesRegex(CandidateDownloadError, "Declared Content-Length .* exceeds max_bytes"):
                fetch_candidate_file(
                    f"{self.base}/assets/oversized-declared.zip",
                    d / "a.zip",
                    max_bytes=512,
                    allow_loopback_http=True,
                )
            with self.assertRaisesRegex(CandidateDownloadError, "Downloaded size .* exceeds max_bytes"):
                fetch_candidate_file(
                    f"{self.base}/assets/oversized-stream.zip",
                    d / "b.zip",
                    max_bytes=512,
                    allow_loopback_http=True,
                )
            self.assertEqual(list(d.iterdir()), [])

    def test_timeout_fails_cleanly_and_cleans_temp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            with self.assertRaisesRegex(CandidateDownloadError, "timed out"):
                fetch_candidate_file(
                    f"{self.base}/assets/slow-timeout.zip",
                    d / "slow.zip",
                    timeout_seconds=0.1,
                    allow_loopback_http=True,
                )
            self.assertEqual(list(d.iterdir()), [])

    def test_mid_install_failure_after_download_rolls_back_and_cli_works(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "cli-target"
            pre = target / "pg18" / "vector" / "vector-pg18.zip"
            pre.parent.mkdir(parents=True, exist_ok=True)
            pre.write_bytes(b"KEEP-ME-ON-ROLLBACK")

            so, se = io.StringIO(), io.StringIO()
            with redirect_stdout(so), redirect_stderr(se):
                code = main([
                    "download-install",
                    "--feed-url", f"{self.base}/candidate-unsigned-feed.json",
                    "--assets-url", f"{self.base}/candidate-feed-assets.json",
                    "--asset-url", f"{self.base}/assets/vector-pg18.zip",
                    "--extension", "vector",
                    "--pg-major", "18",
                    "--asset-sha256", ASSET_SHA256,
                    "--target-dir", str(target),
                    "--allow-loopback-http",
                    "--fail-after-write",
                ])
            self.assertEqual(code, 1)
            self.assertTrue(json.loads(se.getvalue())["rolledBack"])
            self.assertEqual(pre.read_bytes(), b"KEEP-ME-ON-ROLLBACK")


if __name__ == "__main__":
    unittest.main()
