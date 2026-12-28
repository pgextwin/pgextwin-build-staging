#!/usr/bin/env python3
"""Unit tests for Phase B step C-4 Pages enablement observation & rollback direct-input pack."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DOC_PATH = PACK_DIR / "C4-CLEAN-CATALOG-PAGES-ENABLE-OBSERVATION-PACK.md"
TEMPLATE_PATH = PACK_DIR / "c4-runtime-observation-record-template.json"


class TestC4RuntimeObservationPack(unittest.TestCase):
    def setUp(self) -> None:
        self.doc = DOC_PATH.read_text(encoding="utf-8")
        self.data = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))

    def test_required_sections_present_in_japanese_doc(self) -> None:
        for heading in (
            "## 1. 観測対象",
            "## 2. 観測タイミング",
            "## 3. 観測方法",
            "## 4. 合格判定条件",
            "## 5. 判定が付かない場合のフェイルクローズ扱い",
            "## 6. 切り戻し判定条件",
            "## 7. 判定記録テンプレート",
        ):
            self.assertIn(heading, self.doc)

        for token in (
            "`C-4`",
            "`C-2`",
            "`#1653`",
            "`CR-1..6`",
            "`#1519`",
            "`#1632`",
            "https://pgextwin.github.io/catalog/",
        ):
            self.assertIn(token, self.doc)

    def test_record_template_has_zero_fabricated_values(self) -> None:
        record = self.data["observation_record_template"]
        self.assertGreaterEqual(len(record), 15)
        for field, value in record.items():
            self.assertIsNone(
                value, f"Template field {field!r} must remain null prior to C-4 execution"
            )

    def test_fail_closed_and_rollback_policies(self) -> None:
        self.assertEqual(len(self.data["pass_criteria_all_required"]), 4)
        self.assertEqual(len(self.data["rollback_triggers_any_one"]), 3)
        policy = self.data["unresolved_policy"]
        self.assertTrue(policy["fail_closed"])
        self.assertTrue(policy["forbid_guessed_pass"])
        self.assertEqual(policy["max_retries"], 3)

    def test_numerator_movement_and_real_numerators_unchanged(self) -> None:
        self.assertEqual(
            self.data["numerator_movement"]["phase_b_c4_runtime_observation_rollback_pack"],
            "0/1 -> 1/1",
        )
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
