#!/usr/bin/env python3
"""Offline unit tests for post-public external verification direct-input bundle."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_post_public_external_verification as verifier  # noqa: E402


class PostPublicExternalVerificationBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "post-public-external-verification-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_manifest_structure_and_numerators(self) -> None:
        errors = verifier.verify_manifest(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_02_three_tracks_coverage_zero_dupes_zero_missing(self) -> None:
        tracks = self.manifest["tracks"]
        self.assertEqual(len(tracks), 3)
        self.assertEqual(
            [t["id"] for t in tracks],
            ["UNAUTH_SITE_AND_README", "RELEASE_AND_SIGNED_FEED", "WINDOWS_FRESH_INSTALL_E2E"],
        )
        step_ids = [s["stepId"] for t in tracks for s in t["executionSteps"]]
        self.assertEqual(len(step_ids), 15)
        self.assertEqual(len(set(step_ids)), 15)

    def test_03_all_14_null_tokens_strictly_uninjected_null(self) -> None:
        tokens = self.manifest["nullTokensPreservation"]["tokens"]
        self.assertEqual(len(tokens), 14)
        for tok, entry in tokens.items():
            self.assertIsNone(entry["value"], msg=f"{tok} must remain None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL", msg=f"{tok} status mismatch")

    def test_04_negative_fabricated_token_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["nullTokensPreservation"]["tokens"]["{{CLI_VERSION}}"]["value"] = "1.0.0"
        errors = verifier.verify_manifest(mutated, HERE)
        self.assertTrue(any("{{CLI_VERSION}}" in e for e in errors))

    def test_05_negative_governance_violation_and_missing_track_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["governance"]["actualVerificationExecuted"] = True
        mutated["tracks"].pop()
        errors = verifier.verify_manifest(mutated, HERE)
        joined = "\n".join(errors)
        self.assertIn("actualVerificationExecuted", joined)
        self.assertIn("expected 3 tracks", joined)

    def test_06_non_overlap_and_all_prohibitions_enforced(self) -> None:
        refs = self.manifest["nonOverlapWithExistingPRs"]["referencedNotDuplicatedPRs"]
        for pr in (1466, 1468, 1474, 1476, 1493):
            self.assertIn(pr, refs)
        for key, val in self.manifest["governance"].items():
            if key.endswith("Executed"):
                self.assertFalse(val, msg=f"governance.{key} must be False")


if __name__ == "__main__":
    unittest.main()
