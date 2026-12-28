import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MD_PATH = PACK_DIR / "UPSTREAM-79-OWNER-APPROVAL-PLAIN-JA-SUMMARY.md"
JSON_PATH = PACK_DIR / "upstream-79-owner-approval-plain-ja-summary.json"


class TestUpstream79OwnerApprovalPlainJaSummary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_counts_sum_to_79_and_zero_sent(self):
        c = self.data["counts"]
        self.assertEqual(c["ready"], 24)
        self.assertEqual(c["defer"], 1)
        self.assertEqual(c["watch"], 6)
        self.assertEqual(c["hold"], 48)
        self.assertEqual(c["ready"] + c["defer"] + c["watch"] + c["hold"], 79)
        self.assertEqual(c["total"], 79)
        self.assertEqual(c["approved"], 0)
        self.assertEqual(c["sent"], 0)
        self.assertEqual(len(self.data["ready24"]), 24)
        self.assertEqual(len(self.data["watch6"]), 6)

    def test_required_sections_and_references_present(self):
        for marker in (
            "承認判断の前に確認する注意点",
            "貢献・報告型 `ready` 24件",
            "貢献・報告型 `defer` 1件",
            "許可取得型 `watch` 6件",
            "許可取得型 `hold` 48件",
            "PR `#1666`",
            "PR `#1667`",
            "pgextwin/private-prep",
            "CONTRIBUTION-04",
        ):
            self.assertIn(marker, self.md)

        for r in self.data["ready24"]:
            self.assertIn(r["id"], self.md)
            self.assertIn(r["subjectEn"], self.md)

    def test_hold48_private_details_not_leaked(self):
        # Ensure hold48 individual IDs/private draft strings are NOT listed in public summary
        for forbidden in (
            "PERMISSION-01",
            "PERMISSION-02",
            "PERMISSION-06",
            "PERMISSION-12",
            "PERMISSION-25",
            "PERMISSION-35",
            "PERMISSION-54",
            "HypoPG/hypopg",
            "pgmq/pgmq",
            "eulerto/wal2json",
            "Shuten Oishi (pgextwin)",
        ):
            self.assertNotIn(forbidden, self.md)
            self.assertNotIn(forbidden, JSON_PATH.read_text(encoding="utf-8"))

    def test_numerator_impact(self):
        num = self.data["numeratorImpact"]
        self.assertEqual(num["ownerApprovalSummaryBefore"], "0/1")
        self.assertEqual(num["ownerApprovalSummaryAfter"], "1/1")
        self.assertEqual(num["upstreamApprovedMaintained"], "0/79")
        self.assertEqual(num["upstreamSentMaintained"], "0/79")


    def test_approval_units_integrated_section(self):
        units = self.data["approvalUnits"]
        self.assertEqual([u["unit"] for u in units], ["ready24", "defer1", "watch6", "hold48"])
        self.assertEqual(sum(u["count"] for u in units), 79)
        for marker in (
            "承認単位の選択肢と、承認後に起きること",
            "単位 A：`ready` 24件",
            "単位 B：`defer` 1件",
            "単位 C：`watch` 6件",
            "単位 D：`hold` 48件",
            "24 時間あたり最大 3 件",
            "送信間隔 60 分以上",
        ):
            self.assertIn(marker, self.md)

if __name__ == "__main__":
    unittest.main()
