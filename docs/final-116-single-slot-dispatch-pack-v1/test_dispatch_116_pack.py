#!/usr/bin/env python3
"""Offline integrity check for final 116-item single-slot direct dispatch pack (v1)."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent
HEAD_888 = "02004f335488172203d457cbbd4b1d224769f537"
HEAD_889 = "6bbe38d7724e5a9697b126990bf377828b95db6a"


class TestDispatch116Pack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(l)
            for l in (BASE / "dispatch-116.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        cls.manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_116_ordered_items_and_cohort_counts(self):
        self.assertEqual(len(self.rows), 116)
        self.assertEqual([r["executionOrder"] for r in self.rows], list(range(1, 117)))
        self.assertEqual(len({(r["cohort"], r["itemId"]) for r in self.rows}), 116)
        self.assertEqual(sum(1 for r in self.rows if r["cohort"] == "PLPGSQL_CHECK_5"), 5)
        self.assertEqual(sum(1 for r in self.rows if r["cohort"] == "NOTICE_83"), 83)
        self.assertEqual(sum(1 for r in self.rows if r["cohort"] == "BRIDGE_28"), 28)
        self.assertTrue(all(r["verdict"] == "READY" for r in self.rows))

    def test_02_double_dispatch_prevention_100_owners_16_shared(self):
        owners = [r for r in self.rows if r["dispatchOwnership"]["dispatchThisRow"]]
        shared = [r for r in self.rows if not r["dispatchOwnership"]["dispatchThisRow"]]
        self.assertEqual(len(owners), 100)
        self.assertEqual(len(shared), 16)
        self.assertTrue(all(r["dispatchOwnership"]["role"] == "owner" for r in owners))
        self.assertTrue(all(r["dispatchOwnership"]["role"] == "shared" for r in shared))
        self.assertTrue(all(r["cohort"] == "BRIDGE_28" for r in shared))
        bridge_owner_ids = {r["itemId"] for r in owners if r["cohort"] == "BRIDGE_28"}
        for s in shared:
            self.assertIn(s["dispatchOwnership"]["dispatchOwnerId"], bridge_owner_ids)

    def test_03_reference_closed_parent_digests_and_required_fields(self):
        for r in self.rows:
            sr = r["sourceRef"]
            self.assertIn(sr["pr"], (888, 889))
            self.assertEqual(len(sr["head"]), 40)
            self.assertEqual(len(sr["fileSha256"]), 64)
            dc = r["dispatchConditions"]
            self.assertIs(dc["allow_pinned_get"], True)
            self.assertTrue(dc["scope"])
            self.assertTrue(r["prerequisites"])
            self.assertEqual(r["expectedVerdict"]["formalBindingCount"], 0)

    def test_04_governance_and_readme_sync(self):
        c = self.manifest["counts"]
        self.assertEqual(c["totalItems"], 116)
        self.assertEqual(c["notice83Ready"], 83)
        self.assertEqual(c["bridge28Ready"], 28)
        self.assertEqual(c["plpgsqlCheck5Ready"], 5)
        self.assertEqual(c["formalNoticeCount"], 0)
        self.assertEqual(c["formalBridgeClosedCount"], 0)
        self.assertEqual(c["formalPlpgsqlCheckCount"], 0)
        self.assertEqual(c["formalBindingCount"], 0)
        for k, v in self.manifest["governance"].items():
            self.assertIs(v, True, f"governance.{k} must be True")
        self.assertIn(HEAD_888, self.readme)
        self.assertIn(HEAD_889, self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
