#!/usr/bin/env python3
"""Automated unit & end-to-end CLI tests for cli-candidate-feed-consumer-v1."""

from __future__ import annotations

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from candidate_feed_consumer import (
    DEFAULT_ASSETS,
    DEFAULT_FEED,
    EXPECTED_CANDIDATE_CLI_SHA256,
    RECEIPT_FILENAME,
    CandidateConsumerError,
    install_local_candidate,
    list_candidate_entries,
    main,
    rollback_candidate_install,
    sha256_file,
    verify_candidate_feed,
)


class TestCandidateFeedConsumer(unittest.TestCase):
    def test_verify_passes_and_does_not_claim_real_signature(self) -> None:
        res = verify_candidate_feed(DEFAULT_FEED, DEFAULT_ASSETS)
        self.assertTrue(res["ok"])
        self.assertTrue(res["isCandidateOnly"])
        self.assertFalse(res["isOfficialRelease"])
        self.assertFalse(res["signed"])
        self.assertEqual(res["signatureVerificationStatus"], "NOT_APPLICABLE_UNSIGNED_CANDIDATE")
        self.assertEqual(res["extensionCount"], 63)
        self.assertEqual(res["slotCount"], 296)
        self.assertEqual(res["candidateCliExeSha256"], EXPECTED_CANDIDATE_CLI_SHA256)

    def test_verify_rejects_non_null_official_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            feed_p = Path(tmp) / "feed.json"
            assets_p = Path(tmp) / "assets.json"
            shutil.copy2(DEFAULT_FEED, feed_p)
            shutil.copy2(DEFAULT_ASSETS, assets_p)

            # Top-level officialReleaseFields non-null
            data = json.loads(feed_p.read_text(encoding="utf-8"))
            data["officialReleaseFields"]["releaseTag"] = "v1.0.0-fake"
            feed_p.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(CandidateConsumerError, "officialReleaseFields.releaseTag"):
                verify_candidate_feed(feed_p, assets_p)

            # Entry-level officialAssetSha256 non-null
            shutil.copy2(DEFAULT_FEED, feed_p)
            data = json.loads(feed_p.read_text(encoding="utf-8"))
            data["entries"][0]["officialAssetSha256"] = "0" * 64
            feed_p.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(CandidateConsumerError, "officialAssetSha256"):
                verify_candidate_feed(feed_p, assets_p)

    def test_verify_fails_on_hash_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            feed_p = Path(tmp) / "feed.json"
            assets_p = Path(tmp) / "assets.json"
            shutil.copy2(DEFAULT_FEED, feed_p)
            shutil.copy2(DEFAULT_ASSETS, assets_p)

            # Tamper payload entry
            data = json.loads(feed_p.read_text(encoding="utf-8"))
            data["entries"][0]["pgMajors"] = [15]
            data["entries"][0]["slotCount"] = 1
            data["slotCount"] = 292
            feed_p.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(CandidateConsumerError, "canonicalPayloadSha256"):
                verify_candidate_feed(feed_p, assets_p)

            # Tamper candidate CLI SHA-256 pin
            with self.assertRaisesRegex(CandidateConsumerError, "Candidate CLI SHA-256 mismatch"):
                verify_candidate_feed(DEFAULT_FEED, DEFAULT_ASSETS, expected_cli_sha256="b" * 64)

            # Tamper asset manifest feed sha256
            assets = json.loads(assets_p.read_text(encoding="utf-8"))
            assets["generatedAssets"][0]["sha256"] = "c" * 64
            assets_p.write_text(json.dumps(assets, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(CandidateConsumerError, "Feed file hash tamper"):
                verify_candidate_feed(DEFAULT_FEED, assets_p)

    def test_list_all_and_filtered_and_refuses_tampered_feed(self) -> None:
        full = list_candidate_entries(DEFAULT_FEED, DEFAULT_ASSETS)
        self.assertEqual(full["matchedExtensions"], 63)
        self.assertEqual(full["matchedSlots"], 296)

        pg19 = list_candidate_entries(DEFAULT_FEED, DEFAULT_ASSETS, pg_major=19)
        self.assertEqual(pg19["matchedExtensions"], 53)
        self.assertEqual(pg19["matchedSlots"], 53)

        vec = list_candidate_entries(DEFAULT_FEED, DEFAULT_ASSETS, extension="vector")
        self.assertEqual(vec["matchedExtensions"], 1)
        self.assertEqual(vec["items"][0]["pgMajors"], [15, 16, 17, 18, 19])

        with self.assertRaises(CandidateConsumerError):
            list_candidate_entries(DEFAULT_FEED, DEFAULT_ASSETS, expected_cli_sha256="d" * 64)

    def test_install_local_candidate_and_explicit_rollback_fresh_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = root / "vector-candidate-pg18.zip"
            payload.write_bytes(b"PK\x03\x04local-candidate-payload-v1")
            payload_sha = sha256_file(payload)
            target = root / "candidate-install-root"

            res = install_local_candidate(
                DEFAULT_FEED,
                DEFAULT_ASSETS,
                extension="vector",
                pg_major=18,
                payload_path=payload,
                payload_sha256=payload_sha,
                target_dir=target,
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["status"], "committed")
            placed = target / "pg18" / "vector" / payload.name
            receipt_p = target / "pg18" / "vector" / RECEIPT_FILENAME
            self.assertTrue(placed.is_file())
            self.assertEqual(sha256_file(placed), payload_sha)
            receipt = json.loads(receipt_p.read_text(encoding="utf-8"))
            self.assertTrue(receipt["isCandidateOnly"])
            self.assertFalse(receipt["signed"])
            self.assertIsNone(receipt["officialReleaseTag"])
            self.assertIsNone(receipt["officialAssetUrl"])
            self.assertIsNone(receipt["officialAssetSha256"])

            # Explicit rollback restores exact pre-install state (no pg18 dir left)
            rb = rollback_candidate_install(target, res["txId"])
            self.assertTrue(rb["ok"])
            self.assertEqual(rb["status"], "rolled_back")
            self.assertFalse(placed.exists())
            self.assertFalse(receipt_p.exists())
            self.assertFalse((target / "pg18").exists())

    def test_install_automatic_rollback_on_failure_restores_preexisting_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = root / "vector-candidate-pg18.zip"
            payload.write_bytes(b"NEW-CANDIDATE-BYTES")
            payload_sha = sha256_file(payload)

            target = root / "candidate-install-root"
            preexisting = target / "pg18" / "vector" / payload.name
            preexisting.parent.mkdir(parents=True, exist_ok=True)
            preexisting.write_bytes(b"ORIGINAL-PREEXISTING-BYTES")
            original_sha = sha256_file(preexisting)

            with self.assertRaises(CandidateConsumerError) as ctx:
                install_local_candidate(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=payload,
                    payload_sha256=payload_sha,
                    target_dir=target,
                    fail_after_write=True,
                )
            self.assertTrue(ctx.exception.rolled_back)
            # Pre-existing file must be restored byte-for-byte; no receipt left behind
            self.assertTrue(preexisting.is_file())
            self.assertEqual(sha256_file(preexisting), original_sha)
            self.assertEqual(preexisting.read_bytes(), b"ORIGINAL-PREEXISTING-BYTES")
            self.assertFalse((target / "pg18" / "vector" / RECEIPT_FILENAME).exists())

    def test_explicit_rollback_restores_overwritten_preexisting_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = root / "vector-candidate-pg18.zip"
            payload.write_bytes(b"UPDATED-CANDIDATE-BYTES")
            payload_sha = sha256_file(payload)

            target = root / "candidate-install-root"
            preexisting = target / "pg18" / "vector" / payload.name
            preexisting.parent.mkdir(parents=True, exist_ok=True)
            preexisting.write_bytes(b"PRE-EXISTING-CONTENT")

            res = install_local_candidate(
                DEFAULT_FEED,
                DEFAULT_ASSETS,
                extension="vector",
                pg_major=18,
                payload_path=payload,
                payload_sha256=payload_sha,
                target_dir=target,
            )
            self.assertEqual(preexisting.read_bytes(), b"UPDATED-CANDIDATE-BYTES")

            rb = rollback_candidate_install(target, res["txId"])
            self.assertTrue(rb["ok"])
            self.assertEqual(preexisting.read_bytes(), b"PRE-EXISTING-CONTENT")
            self.assertFalse((target / "pg18" / "vector" / RECEIPT_FILENAME).exists())

    def test_install_rejects_unsupported_slot_payload_mismatch_and_unsafe_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = root / "pkg.zip"
            payload.write_bytes(b"abc")
            payload_sha = sha256_file(payload)
            target = root / "candidate-root"

            # pg_bulkload supports only PG 18, not PG 19
            with self.assertRaisesRegex(CandidateConsumerError, "PG major 19 not supported"):
                install_local_candidate(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="pg_bulkload",
                    pg_major=19,
                    payload_path=payload,
                    payload_sha256=payload_sha,
                    target_dir=target,
                )

            # Payload SHA-256 mismatch
            with self.assertRaisesRegex(CandidateConsumerError, "Local payload SHA-256 mismatch"):
                install_local_candidate(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=payload,
                    payload_sha256="e" * 64,
                    target_dir=target,
                )

            # Unsafe system target directory
            with self.assertRaisesRegex(CandidateConsumerError, "Refusing unsafe target directory"):
                install_local_candidate(
                    DEFAULT_FEED,
                    DEFAULT_ASSETS,
                    extension="vector",
                    pg_major=18,
                    payload_path=payload,
                    payload_sha256=payload_sha,
                    target_dir=Path("/etc/pgextwin-test"),
                )

    def test_cli_end_to_end_verify_list_install_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = root / "hypopg-pg17.zip"
            payload.write_bytes(b"HYPOPG-LOCAL-CANDIDATE")
            payload_sha = sha256_file(payload)
            target = root / "cli-e2e-target"

            def run_cli(argv: list[str]) -> tuple[int, str, str]:
                so, se = io.StringIO(), io.StringIO()
                with redirect_stdout(so), redirect_stderr(se):
                    code = main(argv)
                return code, so.getvalue(), se.getvalue()

            code, out, _ = run_cli(["verify"])
            self.assertEqual(code, 0)
            self.assertTrue(json.loads(out)["ok"])

            code, out, _ = run_cli(["list", "--extension", "hypopg"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["matchedExtensions"], 1)

            code, out, _ = run_cli([
                "install",
                "--extension", "hypopg",
                "--pg-major", "17",
                "--payload", str(payload),
                "--payload-sha256", payload_sha,
                "--target-dir", str(target),
            ])
            self.assertEqual(code, 0)
            tx_id = json.loads(out)["txId"]
            self.assertTrue((target / "pg17" / "hypopg" / payload.name).is_file())

            code, out, _ = run_cli(["rollback", "--target-dir", str(target), "--tx-id", tx_id])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["status"], "rolled_back")
            self.assertFalse((target / "pg17" / "hypopg" / payload.name).exists())

            # Failure path returns exit code 1 with rolledBack=true
            code, _, err = run_cli([
                "install",
                "--extension", "hypopg",
                "--pg-major", "17",
                "--payload", str(payload),
                "--payload-sha256", payload_sha,
                "--target-dir", str(target),
                "--fail-after-write",
            ])
            self.assertEqual(code, 1)
            self.assertTrue(json.loads(err)["rolledBack"])


if __name__ == "__main__":
    unittest.main()
