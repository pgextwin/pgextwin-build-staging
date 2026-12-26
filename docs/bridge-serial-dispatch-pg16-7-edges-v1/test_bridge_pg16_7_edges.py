#!/usr/bin/env python3
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDGES_PATH = ROOT / "pg16-7-edges.jsonl"
SUMMARY_PATH = ROOT / "pg16-operations-summary.json"
README_PATH = ROOT / "README.md"

EXPECTED_PG16_EDGES = [
    "pgfr_record|16<-provider:pg_cron|16",
    "pgfr_record|16<-sdk:16",
    "pgfr_analyze|16<-provider:pg_cron|16",
    "pgfr_analyze|16<-provider:pgfr_record|16",
    "pgfr_analyze|16<-sdk:16",
    "timeseries|16<-provider:pg_cron|16",
    "timeseries|16<-provider:pg_partman|16",
]

PR856_MAJORS = {15, 17, 18}


class TestBridgePg16SevenEdges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edges = [
            json.loads(line)
            for line in EDGES_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_exact_seven_pg16_edges_no_overlap(self):
        self.assertEqual(len(self.edges), 7)
        self.assertEqual([e["edge"] for e in self.edges], EXPECTED_PG16_EDGES)
        for e in self.edges:
            self.assertEqual(e["major"], 16)
            self.assertNotIn(e["major"], PR856_MAJORS)
            self.assertTrue(e["ready"])

    def test_02_three_unique_dispatch_owners(self):
        owners = [e for e in self.edges if e["dispatchThisRow"]]
        non_owners = [e for e in self.edges if not e["dispatchThisRow"]]
        self.assertEqual(len(owners), 3)
        self.assertEqual(len(non_owners), 4)
        owner_ids = {e["edge"] for e in owners}
        for e in non_owners:
            self.assertIn(e["dispatchOwnerEdge"], owner_ids)

    def test_03_six_workflow_inputs_and_zero_fabrication(self):
        required_keys = {
            "expected_commit",
            "allow_pinned_get",
            "slot",
            "mode",
            "sdk_preflight",
            "private_input_envelope",
        }
        for e in self.edges:
            inp = e["inputs"]
            self.assertTrue(required_keys.issubset(inp.keys()))
            self.assertIs(inp["allow_pinned_get"], True)
            self.assertEqual(inp["mode"], "runtime_witness")
            self.assertEqual(inp["expected_commit"]["source"], "actualCandidateHead")
            self.assertEqual(inp["sdk_preflight"]["source"], "dispatchInputFile.sdk_preflight")
            self.assertEqual(inp["private_input_envelope"]["source"], "dispatchInputFile.private_input_envelope")
            self.assertEqual(e["approvalFileBinding"], "independentNewApprovalFile")
            self.assertEqual(e["priorVerifiedRuntime"]["formalBindingCount"], 0)
            self.assertTrue(e["priorVerifiedRuntime"]["outerCrcOk"])

    def test_04_producers_and_governance_and_readme_sync(self):
        prods = self.summary["producerOperations"]
        self.assertEqual(len(prods), 3)
        for p in prods:
            loc = p["oldVerifiedLocator"]
            self.assertEqual(loc["formalBindingCount"], 0)
            self.assertFalse(loc["hasGuardObservedEpoch"])
            self.assertFalse(loc["hasSdkPreflight"])
            self.assertTrue(p["rolloverRequired"])

        g = self.summary["governance"]
        self.assertEqual(g["formalBridgeClosure"], "0/28")
        self.assertEqual(g["formalBindingCount"], 0)
        self.assertEqual(g["formalBindingRatio"], "0/296")
        for k in ("published", "signed", "merged", "workflowDispatched"):
            self.assertFalse(g[k])

        self.assertEqual(self.summary["thisPrScope"]["combinedSerialDispatchReadyEdges"], 28)
        self.assertIn("0/28 → +7件分ready入力", self.readme)
        for edge_id in EXPECTED_PG16_EDGES:
            self.assertIn(edge_id, self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
