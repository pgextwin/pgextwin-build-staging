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
        labels = {"recorded": "記録済み", "verified": "手元で確認", "pending": "未完了", "HOLD": "HOLD"}
        rows = []
        for key, item in METRICS.items():
            self.assertEqual(bool(item["prs"]), key != "inventory")
            for pr in item["prs"]:
                self.assertRegex(DATA["stagingHeads"][str(pr)], r"^[0-9a-f]{40}$")
            refs = " ".join(f"#{pr}" for pr in item["prs"]) or "RESULT-9.md"
            rows.append(f"| {item['label']} | {item['n']}/{item['total']} | "
                        f"{labels[item['status']]} | {refs} |")
        self.assertEqual(len(rows), 30)
        self.assertCountEqual(rows, [s for s in DOC.splitlines() if s.startswith("| ") and "/" in s])

    def test_notice(self):
        for key in ("spdx", "validation", "componentMatched", "inventory", "producer", "closure"):
            row = METRICS[key]
            count = {"producer": 6, "closure": 0}.get(key, 83)
            self.assertEqual((row["n"], row["total"]), (count, 83))
        self.assertEqual(METRICS["closure"]["status"], "HOLD")
        self.assertEqual(DATA["noticeResults"], {
            "status": "FINAL_PRODUCER_HOLD", "pending": ["producerBinding", "ownerFinal"]})

    def test_local_inventory(self):
        correction = DATA["inventoryCorrection"]
        digest = "3402040e0159abe6854d132a3cae6f48e964b752f70ebcb7ecd682ec2ae5c645"
        self.assertEqual(correction["manifestSha256"], digest)
        self.assertIn(digest, DOC)
        self.assertEqual((correction["originalRecords"], correction["correctedRecords"]), (93, 2484))
        self.assertTrue(correction["localOnly"])
        self.assertFalse(correction["adopted"])
        self.assertIsNone(DATA["ownerAnswers"]["adoptCorrectedInventory"])

    def test_inputs(self):
        self.assertEqual(DATA["partition"], ["recipes", "plpgsqlReady", "ordinary", "remaining"])
        self.assertEqual([METRICS[k]["n"] for k in DATA["partition"]], [83, 5, 180, 28])
        for key, total in (("ready", 296), ("sequence", 296), ("bridgeReady", 28),
                           ("technical", 6), ("display", 29), ("prepared", 79)):
            self.assertEqual((METRICS[key]["n"], METRICS[key]["total"]),
                             (5 if key == "technical" else total, total))
        self.assertIs(DATA["dispatchReady"], False)

    def test_no_formal_action_or_decision(self):
        for key in ("formalBindingCount", "formalNoticeCount"):
            self.assertEqual(DATA[key], 0)
            self.assertIn(key + "=0", DOC)
        for key, total in (("combination", 296), ("plpgsql", 5), ("ownerFinal", 1),
                           ("policyA", 1), ("realIds", 2), ("bridgeFormal", 28),
                           ("seo", 6), ("approval", 79), ("send", 79)):
            self.assertEqual((METRICS[key]["n"], METRICS[key]["total"]), (0, total))
        self.assertTrue(all(v is None for v in DATA["ownerAnswers"].values()))


if __name__ == "__main__":
    unittest.main()
