#!/usr/bin/env python3
"""Automated tests for signed-feed-candidate-generation-v1.

Covers:
  - Schema validation
  - Hash integrity (canonical payload + asset manifest)
  - Byte-for-byte determinism across independent regenerations
  - Tamper detection (candidate CLI SHA-256 mismatch, payload tamper, non-null official field)
  - 63-extension / 296-slot inventory consistency
  - Dry-run workflow safety (read-only permissions, no signing/release/publish)
"""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from generate_signed_feed_candidate import (
    ASSETS_FILENAME,
    DEFAULT_INPUT,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_SCHEMA,
    EXPECTED_CANDIDATE_CLI_SHA256,
    FEED_FILENAME,
    PACK_DIR,
    generate,
    verify_generated_outputs,
)


class TestSignedFeedCandidateGeneration(unittest.TestCase):
    def test_verify_committed_artifacts_pass(self) -> None:
        result = verify_generated_outputs(DEFAULT_INPUT, DEFAULT_OUTPUT_DIR, DEFAULT_SCHEMA)
        self.assertTrue(result["ok"], msg=f"Verification failed: {result['errors']}")
        self.assertEqual(result["extensionCount"], 63)
        self.assertEqual(result["slotCount"], 296)
        self.assertEqual(result["candidateCliExeSha256"], EXPECTED_CANDIDATE_CLI_SHA256)
        self.assertFalse(result["signed"])
        self.assertFalse(result["isOfficialRelease"])

    def test_determinism_byte_for_byte_identical(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_a = Path(tmpdir) / "run_a"
            out_b = Path(tmpdir) / "run_b"
            generate(DEFAULT_INPUT, out_a)
            generate(DEFAULT_INPUT, out_b)

            for fname in (FEED_FILENAME, ASSETS_FILENAME):
                bytes_committed = (DEFAULT_OUTPUT_DIR / fname).read_bytes()
                bytes_a = (out_a / fname).read_bytes()
                bytes_b = (out_b / fname).read_bytes()
                self.assertEqual(bytes_a, bytes_b, f"Non-deterministic output for {fname}")
                self.assertEqual(bytes_committed, bytes_a, f"Committed {fname} differs from regenerated output")

    def test_tamper_detection_candidate_cli_sha256_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_out = Path(tmpdir) / "tampered"
            shutil.copytree(DEFAULT_OUTPUT_DIR, tmp_out)
            feed_path = tmp_out / FEED_FILENAME
            feed = json.loads(feed_path.read_text(encoding="utf-8"))
            tampered_sha = "0" + EXPECTED_CANDIDATE_CLI_SHA256[1:]
            feed["candidateBuildEvidence"]["candidateCliExeSha256"] = tampered_sha
            feed_path.write_text(json.dumps(feed, indent=2, sort_keys=True) + "\n", encoding="utf-8")

            res = verify_generated_outputs(DEFAULT_INPUT, tmp_out, DEFAULT_SCHEMA)
            self.assertFalse(res["ok"])
            self.assertTrue(any("candidateCliExeSha256" in e for e in res["errors"]))

    def test_tamper_detection_expected_cli_sha_pin_fails_on_wrong_pin(self) -> None:
        wrong_pin = "a" * 64
        res = verify_generated_outputs(
            DEFAULT_INPUT, DEFAULT_OUTPUT_DIR, DEFAULT_SCHEMA, expected_cli_sha256=wrong_pin
        )
        self.assertFalse(res["ok"])
        self.assertTrue(any("candidateCliExeSha256 mismatch" in e for e in res["errors"]))

    def test_tamper_detection_payload_modification_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_out = Path(tmpdir) / "tampered_payload"
            shutil.copytree(DEFAULT_OUTPUT_DIR, tmp_out)
            feed_path = tmp_out / FEED_FILENAME
            feed = json.loads(feed_path.read_text(encoding="utf-8"))
            feed["entries"][0]["pgMajors"] = [15]
            feed["entries"][0]["slotCount"] = 1
            feed_path.write_text(json.dumps(feed, indent=2, sort_keys=True) + "\n", encoding="utf-8")

            res = verify_generated_outputs(DEFAULT_INPUT, tmp_out, DEFAULT_SCHEMA)
            self.assertFalse(res["ok"])
            self.assertTrue(any("canonicalPayloadSha256" in e for e in res["errors"]))

    def test_official_release_fields_must_remain_null(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_out = Path(tmpdir) / "non_null_official"
            shutil.copytree(DEFAULT_OUTPUT_DIR, tmp_out)
            feed_path = tmp_out / FEED_FILENAME
            feed = json.loads(feed_path.read_text(encoding="utf-8"))
            feed["officialReleaseFields"]["releaseTag"] = "v1.0.0-fabricated"
            feed_path.write_text(json.dumps(feed, indent=2, sort_keys=True) + "\n", encoding="utf-8")

            res = verify_generated_outputs(DEFAULT_INPUT, tmp_out, DEFAULT_SCHEMA)
            self.assertFalse(res["ok"])
            self.assertTrue(any("officialReleaseFields.releaseTag must be null" in e for e in res["errors"]))

    def test_workflow_is_dryrun_only_and_read_only(self) -> None:
        wf = (PACK_DIR / "workflows" / "signed-feed-candidate-dryrun.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", wf)
        self.assertIn("contents: read", wf)
        for forbidden in ("id-token: write", "attestations: write", "actions/attest", "gh release create"):
            self.assertNotIn(forbidden, wf)

    def test_candidate_evidence_matches_measured_runs(self) -> None:
        feed = json.loads((DEFAULT_OUTPUT_DIR / FEED_FILENAME).read_text(encoding="utf-8"))
        ev = feed["candidateBuildEvidence"]
        self.assertEqual(ev["sourceHeadShort"], "9db2ef3")
        self.assertEqual(ev["cliV1CandidateBuildRunId"], "52164260529")
        self.assertEqual(ev["signedFeedDryRunId"], "52164260518")
        self.assertEqual(ev["candidateCliExeSha256"], EXPECTED_CANDIDATE_CLI_SHA256)


if __name__ == "__main__":
    unittest.main()
