#!/usr/bin/env python3
"""Offline integrity check for bridge 28 + plpgsql_check 5 reference-closed 33-item apply bundle."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent


class TestApply33Bundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = [
            json.loads(l)
            for l in (BASE / "apply-33-index.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        cls.manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_33_unique_items_28_bridge_plus_5_plpgsql(self):
        self.assertEqual(len(self.items), 33)
        self.assertEqual(len({i["itemId"] for i in self.items}), 33)
        self.assertEqual([i["unifiedOrder"] for i in self.items], list(range(1, 34)))
        bridge = [i for i in self.items if i["cohort"] == "BRIDGE_28"]
        plpgsql = [i for i in self.items if i["cohort"] == "PLPGSQL_CHECK_5"]
        self.assertEqual(len(bridge), 28)
        self.assertEqual(len(plpgsql), 5)
        self.assertTrue(all(i["verdict"] == "READY" for i in self.items))

    def test_02_dispatch_owner_counts_and_zero_fabrication(self):
        bridge_owners = [i for i in self.items if i["cohort"] == "BRIDGE_28" and i["dispatch"]["dispatchThisRow"]]
        bridge_shared = [i for i in self.items if i["cohort"] == "BRIDGE_28" and not i["dispatch"]["dispatchThisRow"]]
        plpgsql_owners = [i for i in self.items if i["cohort"] == "PLPGSQL_CHECK_5" and i["dispatch"]["dispatchThisRow"]]
        self.assertEqual(len(bridge_owners), 12)
        self.assertEqual(len(bridge_shared), 16)
        self.assertEqual(len(plpgsql_owners), 5)
        for i in self.items:
            self.assertIs(i["dispatch"]["allow_pinned_get"], True)
            op = i["operatorSuppliedAtDispatch"]
            self.assertIs(op["fabricated"], False)
            self.assertIsNone(op["sdk_preflight"])
            self.assertIsNone(op["private_input_envelope"])

    def test_03_reference_closed_digests_valid(self):
        for pr_key in ("pr876", "pr880", "pr881", "pr883"):
            entry = self.manifest["referencedPrArtifacts"][pr_key]
            self.assertEqual(len(entry["head"]), 40)
            for f in entry["files"]:
                self.assertEqual(len(f["sha256"]), 64)
                self.assertGreater(f["bytes"], 0)
        for i in self.items:
            for ref in i["sourceRefs"].values():
                self.assertEqual(len(ref["head"]), 40)
                self.assertEqual(len(ref["fileSha256"]), 64)

    def test_04_governance_and_readme_sync(self):
        c = self.manifest["counts"]
        self.assertEqual(c["formalBridgeClosedCount"], 0)
        self.assertEqual(c["formalPlpgsqlCheckCount"], 0)
        self.assertEqual(c["formalBindingCount"], 0)
        self.assertEqual(c["missingItems"], 0)
        self.assertEqual(c["overlapItems"], 0)
        for k, v in self.manifest["governance"].items():
            self.assertIs(v, True, f"governance.{k} must be True")
        for i in self.items:
            self.assertIn(f"`{i['itemId']}`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
