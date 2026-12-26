#!/usr/bin/env python3
"""Offline integrity test for bridge unified 28-edge direct dispatch input bundle (v1)."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent
HEAD_856 = "6308bab262b078c973672f74f39b8564f7270927"
HEAD_877 = "fe59e95a5e9ba867ad00a14a27448b1219caffa8"


class TestBridgeUnified28EdgesBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edges = [
            json.loads(line)
            for line in (BASE / "edges-28.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.ops = json.loads((BASE / "operations-24.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_28_unique_edges_21_plus_7_zero_overlap(self):
        self.assertEqual(len(self.edges), 28)
        names = [e["edge"] for e in self.edges]
        self.assertEqual(len(set(names)), 28)
        from_856 = [e for e in self.edges if e["sourcePr"] == 856]
        from_877 = [e for e in self.edges if e["sourcePr"] == 877]
        self.assertEqual(len(from_856), 21)
        self.assertEqual(len(from_877), 7)
        self.assertTrue(all(e["sourcePrHead"] == HEAD_856 for e in from_856))
        self.assertTrue(all(e["sourcePrHead"] == HEAD_877 for e in from_877))
        self.assertTrue(all(e["ready"] is True for e in self.edges))
        self.assertEqual([e["unifiedOrder"] for e in self.edges], list(range(1, 29)))

    def test_02_twelve_unique_runtime_owners_and_sixteen_shared(self):
        owners = [e for e in self.edges if e["dispatchThisRow"] is True]
        shared = [e for e in self.edges if e["dispatchThisRow"] is False]
        self.assertEqual(len(owners), 12)
        self.assertEqual(len(shared), 16)
        owner_ops = {e["sharedOperation"] for e in owners}
        self.assertEqual(len(owner_ops), 12)
        for e in self.edges:
            self.assertIn(e["sharedOperation"], owner_ops)
            self.assertIs(e["inputs"]["allow_pinned_get"], True)

    def test_03_operations_24_counts_and_stage_coverage(self):
        self.assertEqual(len(self.ops["runtimeOperations"]), 12)
        self.assertEqual(len(self.ops["producerOperations"]), 12)
        stages = {s: sum(1 for e in self.edges if e["stage"] == s) for s in ("record", "analyze", "timeseries")}
        self.assertEqual(stages, {"record": 8, "analyze": 12, "timeseries": 8})
        majors = {m: sum(1 for e in self.edges if e["major"] == m) for m in (15, 16, 17, 18)}
        self.assertEqual(majors, {15: 7, 16: 7, 17: 7, 18: 7})
        self.assertEqual(self.ops["counts"]["missingEdges"], 0)
        self.assertEqual(self.ops["counts"]["overlapEdges"], 0)

    def test_04_governance_and_readme_sync(self):
        self.assertEqual(self.ops["counts"]["formalBridgeClosedCount"], 0)
        self.assertEqual(self.ops["counts"]["formalBindingCount"], 0)
        for k, v in self.ops["governance"].items():
            self.assertIs(v, True, f"governance.{k} must be True")
        self.assertIn(HEAD_856, self.readme)
        self.assertIn(HEAD_877, self.readme)
        for e in self.edges:
            self.assertIn(f"`{e['edge']}`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
