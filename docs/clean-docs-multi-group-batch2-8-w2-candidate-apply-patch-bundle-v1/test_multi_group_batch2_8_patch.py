#!/usr/bin/env python3
"""Offline unit tests for blocked multi_group_16 Batch 2 (8 docs / 10 slots) W2 patch bundle."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_multi_group_batch2_8_patch as verifier  # noqa: E402


class MultiGroupBatch2PatchBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "multi-group-batch2-8-w2-candidate-apply-patch-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_manifest_structure_and_numerators(self) -> None:
        errors = verifier.verify_manifest_structure(self.manifest)
        self.assertEqual(errors, [])

    def test_02_patch_integrity_and_no_mailto(self) -> None:
        errors = verifier.verify_patches(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_03_cross_repo_link_adjusted_slots_match_pr1460(self) -> None:
        adjusted = [s for s in self.manifest["writeSlots"] if s.get("crossRepoLinkAdjusted") is True]
        self.assertEqual(len(adjusted), 2)
        ids = {s["slotId"] for s in adjusted}
        self.assertEqual(
            ids,
            {
                "pgextwin/catalog-clean-candidate:CHANGELOG.md",
                "pgextwin/catalog-clean-candidate:CHANGELOG_ja.md",
            },
        )
        for slot in adjusted:
            self.assertEqual(slot["postimage"]["sourcePR"], 1460)
            self.assertEqual(slot["baseDraftPRBeforeLinkAdjust"], 1453)
            self.assertGreaterEqual(len(slot["verification"]["crossRepoAbsoluteUrls"]), 1)

    def test_04_temp_apply_verify_and_reverse_clean_restore(self) -> None:
        errors = verifier.self_test_apply_in_temp(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_05_negative_token_drift_and_mailto_detection(self) -> None:
        slot = copy.deepcopy(self.manifest["writeSlots"][0])
        with tempfile.TemporaryDirectory(prefix="neg_mg_b2_") as td:
            p = Path(td) / "CHANGELOG.md"
            p.write_text("# Fake\nContact mailto:test@example.com\n1.0.0\n", encoding="utf-8")
            errors = verifier.verify_slot_content(p, slot)
            joined = "\n".join(errors)
            self.assertIn("mailto:", joined)
            self.assertIn("null token mismatch", joined)

    def test_06_full_68_ledger_all_uninjected_null_and_governance_safe(self) -> None:
        ledger = self.manifest["nullTokensPreservation"]["full68DocsNullTokensLedger"]
        self.assertEqual(len(ledger), 18)
        for token, entry in ledger.items():
            self.assertIsNone(entry["value"], msg=f"{token} should be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL", msg=f"{token} status mismatch")
        gov = self.manifest["governance"]
        for key, val in gov.items():
            if key.endswith("Executed"):
                self.assertFalse(val, msg=f"governance.{key} must be False")


if __name__ == "__main__":
    unittest.main()
