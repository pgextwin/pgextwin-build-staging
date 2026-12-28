#!/usr/bin/env python3
"""Unit tests for G1 16-item batch-decision integrated owner presentation pack."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DOC_PATH = PACK_DIR / "G1-BATCH-DECISION-16-OWNER-ONEPAGER.md"
MANIFEST_PATH = PACK_DIR / "g1-batch-decision-16-manifest.json"


class TestG1BatchDecision16Pack(unittest.TestCase):
    def setUp(self) -> None:
        self.doc = DOC_PATH.read_text(encoding="utf-8")
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_16_items_plus_1_runtime_equals_17(self) -> None:
        summary = self.manifest["unsupplied_inputs_summary"]
        self.assertEqual(summary["total"], 17)
        self.assertEqual(summary["batch_decision_count"], 16)
        self.assertEqual(summary["runtime_observed_count"], 1)
        self.assertEqual(summary["pre_measurable_count"], 0)

        items = self.manifest["batch_decision_16_items"]
        self.assertEqual(len(items), 16)
        self.assertEqual([item["index"] for item in items], list(range(1, 17)))

        excluded = self.manifest["runtime_observed_excluded_item"]
        self.assertEqual(excluded["key"], "legacy_catalog.existing_pages_stop_observed")
        self.assertFalse(excluded["included_in_batch_decision"])
        self.assertNotIn(excluded["key"], {item["key"] for item in items})

    def test_each_item_has_options_recommendation_impact_and_is_in_doc(self) -> None:
        for item in self.manifest["batch_decision_16_items"]:
            self.assertGreaterEqual(len(item["options"]), 2)
            self.assertTrue(item["recommended"])
            self.assertTrue(item["impact"])
            self.assertIn(f"`{item['key']}`", self.doc)

        self.assertIn("`legacy_catalog.existing_pages_stop_observed`", self.doc)
        self.assertIn("2026-12-28 10:14 JST", self.doc)

    def test_numerator_movement_and_real_numerators_unchanged(self) -> None:
        mov = self.manifest["numerator_movement"]
        self.assertEqual(mov["g1_batch_decision_16_presentation_pack"], "0/1 -> 1/1")
        self.assertEqual(mov["contradiction_fixes_cumulative_unchanged"], 8)

        real = self.manifest["real_process_numerators_unchanged"]
        self.assertEqual(real["g1_real_check"], "0/1")
        self.assertEqual(real["phase_b_real_cutover"], "0/2")
        self.assertEqual(real["registry_real_generation"], "0/1")
        self.assertEqual(real["signed_feed_real_asset"], "0/1")
        self.assertEqual(real["cli_production_verification"], "0/6")
        self.assertEqual(real["public_docs_candidate_apply_docs"], "60/68")
        self.assertEqual(real["public_docs_candidate_apply_placements"], "74/84")
        self.assertEqual(real["public_docs_clean_main_apply_docs"], "0/68")
        self.assertEqual(real["public_docs_clean_main_apply_placements"], "0/84")
        self.assertEqual(real["not_included_live_display"], "8/29")
        self.assertEqual(real["not_included_live_cutover"], "0/21")
        self.assertEqual(real["external_verification_real"], "0/1")
        self.assertEqual(real["seo_external_measures_real"], "0/6")
        self.assertEqual(real["upstream_approved"], "0/79")
        self.assertEqual(real["upstream_sent"], "0/79")

    def test_cross_references_to_all_8_fix_prs_present(self) -> None:
        for pr_ref in ("#1639", "#1641", "#1642", "#1643", "#1645", "#1647", "#1648", "#1649"):
            self.assertIn(pr_ref, self.doc)


if __name__ == "__main__":
    unittest.main()
