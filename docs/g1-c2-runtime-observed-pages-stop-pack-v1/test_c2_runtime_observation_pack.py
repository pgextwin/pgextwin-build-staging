#!/usr/bin/env python3
"""Unit tests for Phase B step C-2 runtime observation direct-input pack."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DOC_PATH = PACK_DIR / "C2-LEGACY-CATALOG-PAGES-STOP-OBSERVATION-PACK.md"
TEMPLATE_PATH = PACK_DIR / "c2-runtime-observation-record-template.json"


class TestC2RuntimeObservationPack(unittest.TestCase):
    def setUp(self) -> None:
        self.doc = DOC_PATH.read_text(encoding="utf-8")
        self.data = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))

    def test_required_sections_present_in_japanese_doc(self) -> None:
        for heading in (
            "## 1. 観測対象",
            "## 2. 観測タイミング",
            "## 3. 観測方法",
            "## 4. 停止と判定する条件",
            "## 5. 判定が付かない場合の扱い",
            "## 6. 判定記録テンプレート",
        ):
            self.assertIn(heading, self.doc)

        for token in (
            "`legacy_catalog.existing_pages_stop_observed`",
            "`C-2`",
            "`C-4`",
            "`CR-1..6`",
            "#1652",
            "#1651",
            "#1650",
        ):
            self.assertIn(token, self.doc)

    def test_record_template_has_zero_fabricated_values(self) -> None:
        record = self.data["observation_record_template"]
        self.assertGreaterEqual(len(record), 10)
        for field, value in record.items():
            self.assertIsNone(
                value, f"Template field {field!r} must remain null prior to C-2 execution"
            )

    def test_fail_closed_policy_and_pass_criteria(self) -> None:
        self.assertEqual(len(self.data["pass_criteria_all_required"]), 3)
        policy = self.data["unresolved_policy"]
        self.assertTrue(policy["fail_closed"])
        self.assertTrue(policy["forbid_guessed_true"])
        self.assertEqual(policy["halt_before_step"], "C-4")

    def test_numerator_movement_and_real_numerators_unchanged(self) -> None:
        self.assertEqual(
            self.data["numerator_movement"]["runtime_observed_1_direct_input_pack"],
            "0/1 -> 1/1",
        )
        summary = self.data["unsupplied_inputs_summary_unchanged"]
        self.assertEqual(summary["total"], 17)
        self.assertEqual(summary["batch_decision_count"], 16)
        self.assertEqual(summary["runtime_observed_count"], 1)
        self.assertEqual(summary["pre_measurable_count"], 0)

        real = self.data["real_process_numerators_unchanged"]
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


if __name__ == "__main__":
    unittest.main()
