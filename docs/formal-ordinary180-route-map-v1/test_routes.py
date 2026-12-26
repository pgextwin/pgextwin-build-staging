import json
import unittest
from collections import Counter
from pathlib import Path

data = json.loads(Path(__file__).with_name("routes.json").read_text(encoding="utf-8"))
groups = data["groups"]
rows = [r for g in groups for r in g["slots"]]


class Routes(unittest.TestCase):
    def test_partition(self):
        excluded = data["excluded"]
        self.assertEqual([len(rows), len(excluded["makeFrame"]), len(excluded["providerRequired"])],
                         [180, 104, 12])
        ids = [r["ordinal"] for r in rows] + excluded["makeFrame"] + excluded["providerRequired"]
        self.assertEqual(sorted(ids), list(range(1, 297)))
        self.assertEqual(len({r["slot"] for r in rows}), 180)
        self.assertEqual(Counter(r["pg"].split(".")[0] for r in rows),
                         {"15": 35, "16": 38, "17": 37, "18": 38, "19": 32})

    def test_sources(self):
        self.assertEqual(len({g["extension"] for g in groups}), 40)
        self.assertEqual(len({g["pr"] for g in groups}), 41)
        for ref in [*groups, *data["packs"].values()]:
            self.assertRegex(ref["head"], "^[a-f0-9]{40}$")
        for g in groups:
            self.assertTrue(g["helper"].endswith("inputs.py"))
            for r in g["slots"]:
                self.assertEqual(r["slot"], g["extension"] + "|" + r["pg"].split(".")[0])
                self.assertIn(str(r["pack"]), data["packs"])
                self.assertTrue(r["sourceMode"].startswith("SAME_RUN_PINNED_"))

    def test_scope(self):
        a, b = [{r["slot"] for r in rows if n in r["selectors"]} for n in (923, 925)]
        self.assertEqual((len(a), len(b), len(a & b), len(a | b)), (146, 108, 74, 180))
        self.assertEqual([r["slot"] for r in rows if r["historicalSlotRow"] is not True],
                         ["pllua|16"])
        self.assertIsNone(data["common"]["formalRoute"])
        self.assertEqual((data["formalRouteKnown"], data["frozenFrameDryRunPass"]), (0, 0))


if __name__ == "__main__":
    unittest.main()
