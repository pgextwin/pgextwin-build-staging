#!/usr/bin/env python3
"""Offline unit tests for post-public launch announcements direct-input bundle."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_post_public_launch_announcements as verifier  # noqa: E402


class PostPublicLaunchAnnouncementsBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "post-public-launch-announcements-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_bundle_integrity_and_numerators(self) -> None:
        errors = verifier.verify_bundle(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_02_three_channels_en_ja_zero_dupes_zero_missing(self) -> None:
        channels = self.manifest["channels"]
        self.assertEqual(len(channels), 3)
        self.assertEqual(
            [c["channelId"] for c in channels],
            ["GITHUB_RELEASE_DISCUSSIONS", "X_SHORT_AND_THREAD", "WEBSITE_NEWS"],
        )
        for ch in channels:
            self.assertEqual(ch["languages"], ["en", "ja"])

    def test_03_x_posts_within_280_char_limit(self) -> None:
        x_ch = next(c for c in self.manifest["channels"] if c["channelId"] == "X_SHORT_AND_THREAD")
        self.assertEqual(x_ch["xPostBlockCount"], 8)
        self.assertTrue(all(length <= 280 for length in x_ch["xPostCharLengths"]))

    def test_04_all_10_null_tokens_strictly_uninjected_null(self) -> None:
        ledger = self.manifest["nullTokensPreservation"]["ledger"]
        self.assertEqual(len(ledger), 10)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], msg=f"{tok} must be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")

    def test_05_negative_fabricated_value_and_posted_flag_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["nullTokensPreservation"]["ledger"]["{{RELEASE_DATE}}"]["value"] = "2026-12-28"
        mutated["governance"]["actualAnnouncementPosted"] = True
        errors = verifier.verify_bundle(mutated, HERE)
        joined = "\n".join(errors)
        self.assertIn("{{RELEASE_DATE}}", joined)
        self.assertIn("actualAnnouncementPosted", joined)

    def test_06_non_overlap_with_seo_prs_and_governance_enforced(self) -> None:
        checked = self.manifest["nonOverlapWithExistingPRs"]["checkedPRs"]
        for pr in (1103, 1419, 1493, 1494, 1495):
            self.assertIn(pr, checked)
        for key, val in self.manifest["governance"].items():
            if key.endswith(("Executed", "Posted")):
                self.assertFalse(val, msg=f"governance.{key} must be False")


if __name__ == "__main__":
    unittest.main()
