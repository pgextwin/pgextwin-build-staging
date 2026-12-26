import json
from pathlib import Path
import unittest

root = Path(__file__).parent
data = json.loads((root / "handoff.json").read_text())
steps = data["steps"]


def row(s):
    n = s["numerator"] if s["numerator"] is not None else "不明"
    gate = "要" if s["owner_gate"] else "不要"
    refs = " ".join(f"#{p}" for p in s["evidence_pr"])
    return f'|{s["order"]}|{s["lane"]}|{n}/{s["denominator"]}|{gate}|{refs}|{s["next_action"]}|'


class Handoff(unittest.TestCase):
    def test_sequence(self):
        self.assertEqual(data["frozen"], "095ebfc6f48b97d6163b190e1e4e95f8feb2608f")
        keys = "admin register owner policy ids ordinary priority producer bridge grant envelope formal plpgsql notice catalog excluded sign swap publish links seo approve send orafce"
        self.assertEqual([s["id"] for s in steps], keys.split())
        for i, s in enumerate(steps, 1):
            self.assertEqual(s["order"], i)
            self.assertIs(s["owner_gate"], i > 2)
            self.assertTrue(s["lane"] and s["next_action"] and s["evidence_pr"])

    def test_snapshot(self):
        self.assertEqual([s["denominator"] for s in steps],
                         [2,79,1,1,2,180,12,83,28,296,296,296,5,83,296,29,1,2,1,1,6,79,79,5])
        for s in steps:
            unknown = "admin catalog sign swap publish links orafce".split()
            expected = dict(register=68, excluded=8).get(s["id"], 0)
            self.assertEqual(s["numerator"], None if s["id"] in unknown else expected)

    def test_readme(self):
        lines = (root / "README.md").read_text().splitlines()
        self.assertEqual([l for l in lines if l.startswith("|")][2:], list(map(row, steps)))


if __name__ == "__main__":
    unittest.main()
