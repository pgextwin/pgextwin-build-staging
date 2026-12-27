#!/usr/bin/env python3
"""Regression tests for the 18-slot T2 != cliReceipt SHA mismatch resolution."""

from __future__ import annotations

import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REPORT_PATH = HERE / "sha-mismatch-18-resolution-report.json"
PATCH_PATH = HERE / "candidate.patch"

EXPECTED_COUNTS = {
    "pg_variables": 4,
    "pg_store_plans": 4,
    "pg_cron": 5,
    "pg_ivm": 5,
}


class ShaMismatch18ResolutionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        self.patch = PATCH_PATH.read_text(encoding="utf-8")

    def test_summary_resolves_all_18_slots(self) -> None:
        summary = self.report["summary"]
        self.assertEqual(summary["totalMismatchSlotsBefore"], 18)
        self.assertEqual(summary["resolvedSlots"], 18)
        self.assertEqual(summary["remainingMismatchSlotsAfter"], 0)
        self.assertEqual(len(self.report["slots"]), 18)

    def test_per_extension_slot_counts_match_pr1606(self) -> None:
        for ext, count in EXPECTED_COUNTS.items():
            ext_info = self.report["extensions"][ext]
            self.assertEqual(ext_info["slotCount"], count)
            self.assertEqual(ext_info["resolvedCount"], count)
            self.assertEqual(ext_info["remainingCount"], 0)
            self.assertEqual(ext_info["signingRunConclusion"], "success")

    def test_every_slot_proves_both_zip_chain_and_spdx_root_cause(self) -> None:
        for slot in self.report["slots"]:
            self.assertTrue(slot["zipChainProven"])
            self.assertTrue(slot["spdxRootCauseProven"])
            self.assertTrue(slot["resolved"])
            self.assertEqual(slot["rootCause"], "T2_RECORDED_SPDX_SIDECAR_INSTEAD_OF_ZIP")
            self.assertEqual(len(slot["genuineZipSha256"]), 64)
            self.assertEqual(slot["t0Sha256"], slot["genuineZipSha256"])
            self.assertEqual(slot["t1Sha256"], slot["genuineZipSha256"])
            self.assertEqual(slot["t2PreviousSha256"], slot["genuineZipSha256"])
            self.assertEqual(slot["entrySha256"], slot["genuineZipSha256"])
            self.assertEqual(slot["releaseAssetSha256"], slot["genuineZipSha256"])
            self.assertEqual(slot["cliReceiptSha256"], slot["genuineZipSha256"])
            self.assertTrue(slot["legacyT2FileName"].endswith(".spdx.json"))
            self.assertEqual(slot["legacyT2Sha256"], slot["liveSpdxSha256"])
            self.assertEqual(slot["legacyT2Size"], slot["liveSpdxSize"])
            self.assertNotEqual(slot["legacyT2Sha256"], slot["genuineZipSha256"])

    def test_candidate_patch_covers_all_four_manifests_and_preserves_spdx_sidecar(self) -> None:
        for ext in EXPECTED_COUNTS:
            self.assertIn(
                f"--- a/evidence/central-manifests/{ext}/central-zip-t0-t3-manifest.json",
                self.patch,
            )
            self.assertIn(
                f"+++ b/evidence/central-manifests/{ext}/central-zip-t0-t3-manifest.json",
                self.patch,
            )
        self.assertEqual(self.patch.count('"spdxSidecar": {'), 18)
        for slot in self.report["slots"]:
            self.assertIn(f'+          "sha256": "{slot["genuineZipSha256"]}",', self.patch)
            self.assertIn(f'+            "sha256": "{slot["liveSpdxSha256"]}",', self.patch)


if __name__ == "__main__":
    unittest.main()
