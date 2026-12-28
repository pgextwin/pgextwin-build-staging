#!/usr/bin/env python3
"""Unit tests for integrated G1 final owner presentation pack v2."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DOC_PATH = PACK_DIR / "G1-FINAL-OWNER-PRESENTATION-INTEGRATED.md"
MANIFEST_PATH = PACK_DIR / "g1-final-presentation-integrated-manifest.json"


class TestG1FinalPresentationIntegrated(unittest.TestCase):
    def setUp(self) -> None:
        self.doc = DOC_PATH.read_text(encoding="utf-8")
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_integrated_sources_and_archive27_present(self) -> None:
        src = self.manifest["integrated_sources"]
        self.assertEqual(src["g1_final_onepager_base"]["pr_number"], 1630)
        self.assertEqual(src["g1_final_onepager_order_fix"]["pr_number"], 1647)
        self.assertEqual(src["g1_batch_decision_16_pack"]["pr_number"], 1651)
        self.assertEqual(src["archive27_pushed_at_join"]["pr_number"], 1650)
        self.assertEqual(src["archive27_pushed_at_join"]["connected_count"], "27/27")

        for token in ("#1630", "#1647", "#1651", "#1650", "58da24f8", "27/27"):
            self.assertIn(token, self.doc)

    def test_16_batch_items_and_1_runtime_observed_item(self) -> None:
        summary = self.manifest["unsupplied_inputs_summary"]
        self.assertEqual(summary["total"], 17)
        self.assertEqual(summary["batch_decision_count"], 16)
        self.assertEqual(summary["runtime_observed_count"], 1)
        self.assertEqual(summary["pre_measurable_count"], 0)

        keys = self.manifest["batch_decision_16_keys"]
        self.assertEqual(len(keys), 16)
        self.assertEqual(len(set(keys)), 16)
        for key in keys:
            self.assertIn(f"`{key}`", self.doc)

        runtime_key = summary["runtime_observed_key"]
        self.assertNotIn(runtime_key, keys)
        self.assertIn(f"`{runtime_key}`", self.doc)
        self.assertIn("`C-2`", self.doc)

    def test_canonical_order_and_maintained_real_numerators(self) -> None:
        self.assertEqual(len(self.manifest["post_approval_9_steps"]), 9)
        self.assertEqual(
            self.manifest["numerator_movement"]["g1_final_presentation_integrated"],
            "0/1 -> 1/1",
        )
        self.assertIn("2026-12-28 10:14 JST", self.doc)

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

    def test_all_8_contradiction_fix_prs_referenced(self) -> None:
        for pr_ref in ("#1639", "#1641", "#1642", "#1643", "#1645", "#1647", "#1648", "#1649"):
            self.assertIn(pr_ref, self.doc)


if __name__ == "__main__":
    unittest.main()
