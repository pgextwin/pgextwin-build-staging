#!/usr/bin/env python3
"""End-to-end tests for the unified single-entry-point CLI (pgextwin_candidate_cli.py)."""

from __future__ import annotations

import http.server
import io
import json
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from candidate_feed_consumer import RECEIPT_FILENAME, sha256_file
from pgextwin_candidate_cli import main
from test_candidate_feed_downloader import ASSET_BYTES, ASSET_SHA256, _FixtureHandler


class TestPgExtWinCandidateCli(unittest.TestCase):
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

    def _run(self, argv: list[str]) -> tuple[int, str, str]:
        so, se = io.StringIO(), io.StringIO()
        with redirect_stdout(so), redirect_stderr(se):
            code = main(argv)
        return code, so.getvalue(), se.getvalue()

    def test_help_and_subcommand_help_exit_zero(self) -> None:
        code, out, err = self._run(["--help"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        for subcmd in ("list", "download", "verify", "install", "rollback"):
            self.assertIn(subcmd, out)
            sub_code, sub_out, _ = self._run([subcmd, "--help"])
            self.assertEqual(sub_code, 0)
            self.assertIn("usage:", sub_out)

    def test_invalid_arguments_return_exit_code_2(self) -> None:
        code, out, err = self._run(["unknown-subcommand"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("invalid choice", err)

        code2, _, err2 = self._run(["install"])
        self.assertEqual(code2, 2)
        self.assertIn("required", err2)

    def test_full_e2e_chain_list_download_verify_install_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dl_dir = root / "downloaded"
            target_dir = root / "candidate-install-target"

            # 1. list (from loopback fixture server)
            code, out, err = self._run([
                "list",
                "--feed-url", f"{self.base}/candidate-unsigned-feed.json",
                "--assets-url", f"{self.base}/candidate-feed-assets.json",
                "--extension", "vector",
                "--allow-loopback-http",
            ])
            self.assertEqual(code, 0, msg=err)
            listed = json.loads(out)
            self.assertEqual(listed["totalFeedExtensions"], 63)
            self.assertEqual(listed["totalFeedSlots"], 296)
            self.assertEqual(listed["matchedExtensions"], 1)
            self.assertIn(18, listed["items"][0]["pgMajors"])

            # 2. download (feed + assets + payload into dl_dir)
            code, out, err = self._run([
                "download",
                "--feed-url", f"{self.base}/candidate-unsigned-feed.json",
                "--assets-url", f"{self.base}/candidate-feed-assets.json",
                "--asset-url", f"{self.base}/assets/vector-pg18.zip",
                "--asset-sha256", ASSET_SHA256,
                "--output-dir", str(dl_dir),
                "--allow-loopback-http",
            ])
            self.assertEqual(code, 0, msg=err)
            dl = json.loads(out)
            self.assertTrue(dl["ok"])
            self.assertFalse(dl["signed"])
            self.assertEqual(dl["assetSha256"], ASSET_SHA256)

            # 3. verify (downloaded feed + assets + payload)
            code, out, err = self._run([
                "verify",
                "--feed", dl["feedPath"],
                "--assets", dl["assetsPath"],
                "--payload", dl["assetPath"],
                "--payload-sha256", ASSET_SHA256,
            ])
            self.assertEqual(code, 0, msg=err)
            ver = json.loads(out)
            self.assertTrue(ver["ok"])
            self.assertTrue(ver["payloadVerified"])
            self.assertEqual(ver["signatureVerificationStatus"], "NOT_APPLICABLE_UNSIGNED_CANDIDATE")

            # 4. install (downloaded verified local payload into target_dir)
            code, out, err = self._run([
                "install",
                "--feed", dl["feedPath"],
                "--assets", dl["assetsPath"],
                "--extension", "vector",
                "--pg-major", "18",
                "--payload", dl["assetPath"],
                "--payload-sha256", ASSET_SHA256,
                "--target-dir", str(target_dir),
            ])
            self.assertEqual(code, 0, msg=err)
            inst = json.loads(out)
            self.assertEqual(inst["status"], "committed")
            placed = target_dir / "pg18" / "vector" / "vector-pg18.zip"
            self.assertTrue(placed.is_file())
            self.assertEqual(placed.read_bytes(), ASSET_BYTES)
            self.assertEqual(sha256_file(placed), ASSET_SHA256)
            receipt = json.loads((target_dir / "pg18" / "vector" / RECEIPT_FILENAME).read_text(encoding="utf-8"))
            self.assertIsNone(receipt["officialReleaseTag"])
            self.assertIsNone(receipt["officialAssetUrl"])
            self.assertIsNone(receipt["officialAssetSha256"])

            # 5. rollback (explicitly restore target_dir to exact pre-install state)
            code, out, err = self._run([
                "rollback",
                "--target-dir", str(target_dir),
                "--tx-id", inst["txId"],
            ])
            self.assertEqual(code, 0, msg=err)
            rb = json.loads(out)
            self.assertEqual(rb["status"], "rolled_back")
            self.assertFalse(placed.exists())
            self.assertFalse((target_dir / "pg18").exists())

    def test_error_exit_code_1_and_structured_stderr_on_tamper_and_auto_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Tampered asset download returns exit code 1 with structured JSON stderr
            code, out, err = self._run([
                "download",
                "--feed-url", f"{self.base}/candidate-unsigned-feed.json",
                "--assets-url", f"{self.base}/candidate-feed-assets.json",
                "--asset-url", f"{self.base}/assets/vector-pg18-tampered.zip",
                "--asset-sha256", ASSET_SHA256,
                "--output-dir", str(root / "bad-dl"),
                "--allow-loopback-http",
            ])
            self.assertEqual(code, 1)
            self.assertEqual(out, "")
            err_doc = json.loads(err)
            self.assertFalse(err_doc["ok"])
            self.assertEqual(err_doc["command"], "download")
            self.assertIn("SHA-256 mismatch", err_doc["error"])

            # Network install failure triggers automatic rollback and restores pre-existing file
            target_dir = root / "auto-rb-target"
            pre = target_dir / "pg18" / "vector" / "vector-pg18.zip"
            pre.parent.mkdir(parents=True, exist_ok=True)
            pre.write_bytes(b"PRE-EXISTING-STATE")
            code, _, err = self._run([
                "install",
                "--feed-url", f"{self.base}/candidate-unsigned-feed.json",
                "--assets-url", f"{self.base}/candidate-feed-assets.json",
                "--asset-url", f"{self.base}/assets/vector-pg18.zip",
                "--extension", "vector",
                "--pg-major", "18",
                "--payload-sha256", ASSET_SHA256,
                "--target-dir", str(target_dir),
                "--allow-loopback-http",
                "--fail-after-write",
            ])
            self.assertEqual(code, 1)
            err_doc = json.loads(err)
            self.assertEqual(err_doc["command"], "install")
            self.assertTrue(err_doc["rolledBack"])
            self.assertEqual(pre.read_bytes(), b"PRE-EXISTING-STATE")


if __name__ == "__main__":
    unittest.main()
