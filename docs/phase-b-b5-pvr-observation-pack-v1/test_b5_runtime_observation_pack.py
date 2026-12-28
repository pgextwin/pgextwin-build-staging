import json
from pathlib import Path
import unittest


PACK_DIR = Path(__file__).resolve().parent
DOC_PATH = PACK_DIR / "B5-BUILD-PVR-OBSERVATION-PACK.md"
TEMPLATE_PATH = PACK_DIR / "b5-runtime-observation-record-template.json"


class TestB5RuntimeObservationPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.doc_text = DOC_PATH.read_text(encoding="utf-8")
        cls.template = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))

    def test_required_sections_exact_ids_and_b5_scope(self) -> None:
        required_headings = [
            "## 1. 観測対象",
            "## 2. 観測タイミング",
            "## 3. 観測方法（3点リードバック）",
            "## 4. 合格判定条件（4条件すべて必須）",
            "## 5. 判定が付かない場合のフェイルクローズ扱い",
            "## 6. 切り戻し判定条件（`BR-1..5`・`#1519` 接続）",
            "## 7. 判定記録テンプレート（記録項目のみ・実値はすべて空欄）",
        ]
        for heading in required_headings:
            self.assertIn(heading, self.doc_text)

        for token in (
            "1512723678",
            "1405931353",
            "enable_pvr",
            "/repos/pgextwin/build/private-vulnerability-reporting",
            "https://github.com/pgextwin/build/security",
            "B-6",
            "B-7",
        ):
            self.assertIn(token, self.doc_text)

        self.assertEqual(self.template["step_id"], "B-5")
        self.assertEqual(self.template["line"], "BUILD_LINE")
        self.assertEqual(
            self.template["exact_targets"]["pvr_target_clean_build"]["repository_id"],
            1512723678,
        )
        self.assertEqual(
            self.template["exact_targets"]["retired_legacy_build_maintained"]["repository_id"],
            1405931353,
        )
        self.assertTrue(
            self.template["exact_targets"]["pvr_target_clean_build"]["expected_pvr_enabled"]
        )
        self.assertEqual(self.template["next_step_gate"]["next_step"], "B-6")

    def test_record_template_has_zero_fabricated_values(self) -> None:
        self.assertFalse(self.template["executed"])
        record = self.template["runtime_observation_record"]
        self.assertGreaterEqual(len(record), 20)
        for key, value in record.items():
            self.assertIsNone(value, f"Field {key} must remain null before real B-5 execution")

        table_lines = [
            line for line in self.doc_text.splitlines()
            if line.startswith("| ") and not line.startswith("| 記録項目 |")
        ]
        self.assertGreaterEqual(len(table_lines), 10)
        for line in table_lines:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            self.assertEqual(len(cells), 2)
            self.assertEqual(cells[1], "", f"Markdown template cell must be blank: {line}")

    def test_fail_closed_rollback_and_non_duplication_policies(self) -> None:
        retry = self.template["retry_policy"]
        self.assertEqual(retry["interval_seconds"], 30)
        self.assertEqual(retry["max_retries"], 2)
        self.assertTrue(retry["fail_closed_on_unresolved"])
        self.assertEqual(retry["allowed_verdicts"], ["PASS", "UNRESOLVED", "ROLLBACK_REQUIRED"])

        rb = self.template["rollback_reference"]
        self.assertEqual(rb["line_rollback_range"], "BR-1..5")
        self.assertEqual(rb["decision_sheet_pr"], "#1519")

        for ref in ("#1660", "#1659", "#1657", "#1653", "#1656", "#1655", "#1654", "#1658", "#1595"):
            self.assertIn(ref, self.doc_text)

    def test_numerator_movement_and_real_numerators_unchanged(self) -> None:
        mv = self.template["numerator_movement"]
        self.assertEqual(mv["before"], "0/1")
        self.assertEqual(mv["after"], "1/1")

        unchanged = self.template["real_process_numerators_unchanged"]
        self.assertEqual(unchanged["g1_exact_target_final_confirmation"], "0/1")
        self.assertEqual(unchanged["unsupplied_inputs_total"], 17)
        self.assertEqual(unchanged["unsupplied_inputs_batch_decision"], 16)
        self.assertEqual(unchanged["unsupplied_inputs_runtime_observed"], 1)
        self.assertEqual(unchanged["unsupplied_inputs_pre_measurable"], 0)
        self.assertEqual(unchanged["phase_b_repos"], "0/2")
        self.assertEqual(unchanged["registry_genuine_generation"], "0/1")
        self.assertEqual(unchanged["signed_feed_real_asset"], "0/1")
        self.assertEqual(unchanged["cli_production_6"], "0/6")
        self.assertEqual(unchanged["public_docs_candidate_applied"], "60/68文書・74/84配置")
        self.assertEqual(unchanged["public_docs_clean_applied"], "0/68文書・0/84配置")
        self.assertEqual(unchanged["not_included_live_display"], "8/29")
        self.assertEqual(unchanged["not_included_live_switch"], "0/21")
        self.assertEqual(unchanged["external_verification"], "0/1")
        self.assertEqual(unchanged["seo"], "0/6")
        self.assertEqual(unchanged["upstream_approval"], "0/79")
        self.assertEqual(unchanged["upstream_sent"], "0/79")


if __name__ == "__main__":
    unittest.main()
