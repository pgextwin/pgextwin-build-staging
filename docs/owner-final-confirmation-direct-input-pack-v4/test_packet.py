"""Run offline with python3 test_packet.py."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent
DOC = (ROOT / "README.md").read_text(encoding="utf-8")
DATA = json.loads((ROOT / "packet.json").read_text(encoding="utf-8"))
METRICS = DATA["metrics"]


class Packet(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(DATA["candidateHead"], "095ebfc6f48b97d6163b190e1e4e95f8feb2608f")
        self.assertIn(DATA["candidateHead"], DOC)
        self.assertIn(DATA["asOfJst"] + " JST", DOC)
        self.assertEqual(DATA["order"], ["publication", "SEO", "upstream"])
        self.assertIn("公開 → SEO → 上流連絡", DOC)

    def test_table(self):
        labels = {"recorded": "記録済み", "verified": "手元で確認", "pending": "未完了"}
        rows = []
        for item in METRICS.values():
            self.assertTrue(item["prs"])
            for pr in item["prs"]:
                self.assertRegex(DATA["stagingHeads"][str(pr)], r"^[0-9a-f]{40}$")
            refs = " ".join(f"#{pr}" for pr in item["prs"])
            rows.append(f"| {item['label']} | {item['n']}/{item['total']} | "
                        f"{labels[item['status']]} | {refs} |")
        self.assertEqual(len(rows), 18)
        self.assertCountEqual(rows, [s for s in DOC.splitlines() if " | #" in s])

    def test_notice_pending(self):
        for key in ("spdx", "closure"):
            row = METRICS[key]
            self.assertEqual((row["n"], row["total"], row["status"]), (0, 83, "pending"))
            self.assertIsNone(DATA["noticeResults"][key])

    def test_no_formal_action_or_decision(self):
        for key in ("formalBindingCount", "formalNoticeCount"):
            self.assertEqual(DATA[key], 0)
            self.assertIn(key + "=0", DOC)
        for key, total in (("combination", 296), ("plpgsql", 5), ("ownerFinal", 1)):
            self.assertEqual((METRICS[key]["n"], METRICS[key]["total"]), (0, total))
        self.assertTrue(all(v is None for v in DATA["ownerAnswers"].values()))


if __name__ == "__main__":
    unittest.main()
