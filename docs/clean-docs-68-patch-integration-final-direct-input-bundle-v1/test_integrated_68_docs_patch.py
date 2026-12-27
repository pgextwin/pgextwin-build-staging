#!/usr/bin/env python3
"""Offline unit tests for integrated 68-doc (84-slot) clean-apply final direct-input bundle."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_integrated_68_docs_patch as verifier  # noqa: E402


class Integrated68DocsPatchBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "integrated-68-docs-84-slots-final-direct-input-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_manifest_structure_zero_dupes_zero_missing_unique_paths(self) -> None:
        errors = verifier.verify_manifest_structure(self.manifest)
        self.assertEqual(errors, [])

    def test_02_integrated_patches_integrity_and_zero_mailto(self) -> None:
        errors = verifier.verify_patches(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_03_all_9_source_bundles_reconciled_to_68_docs_84_slots(self) -> None:
        bundles = self.manifest["sourceReferences"]["integratedPatchBundles"]
        self.assertEqual(len(bundles), 9)
        self.assertEqual(sum(b["slotCount"] for b in bundles), 84)
        self.assertEqual([b["pr"] for b in bundles], [1470, 1478, 1480, 1483, 1484, 1486, 1487, 1489, 1491])
        phases = self.manifest["applyOrderPhases"]
        self.assertEqual(sum(p["slotCount"] for p in phases), 84)

    def test_04_catalog_60_slots_temp_apply_verify_and_reverse_clean_restore(self) -> None:
        errors = verifier.self_test_catalog_apply_in_temp(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_05_negative_token_drift_and_mailto_detection(self) -> None:
        slot = copy.deepcopy(self.manifest["writeSlots"][-1])
        with tempfile.TemporaryDirectory(prefix="neg_int68_") as td:
            p = Path(td) / "troubleshooting.md"
            p.write_text("# Fake\nmailto:leak@example.com\nhttps://example.com\n", encoding="utf-8")
            errors = verifier.verify_slot_content(p, slot)
            joined = "\n".join(errors)
            self.assertIn("mailto:", joined)
            self.assertIn("null token mismatch", joined)

    def test_06_all_18_null_tokens_preserved_and_dot_lane_non_overlap(self) -> None:
        ledger = self.manifest["nullTokensPreservation"]["full68DocsNullTokensLedger"]
        self.assertEqual(len(ledger), 18)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], msg=f"{tok} must be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")
        self.assertIn(1490, self.manifest["nonOverlapWithDotLane"]["excludedDotPRs"])
        for k, v in self.manifest["governance"].items():
            if k.endswith("Executed"):
                self.assertFalse(v, msg=f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main()
