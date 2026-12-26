#!/usr/bin/env python3
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACK_PATH = ROOT / "owner-final-confirmation-direct-input-pack.json"
README_PATH = ROOT / "README.md"


class TestOwnerFinalConfirmationDirectInputPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_counts_and_governance(self):
        c = self.pack["counts"]
        self.assertEqual(c["ownerConfirmationDirectInputPackReady"], 1)
        self.assertEqual(c["ownerConfirmationDirectInputPackTotal"], 1)
        self.assertEqual(c["ownerDecisionActual"], 0)
        self.assertEqual(c["ownerDecisionTotal"], 1)
        self.assertEqual(c["trueBlockersClosed"], 2)
        self.assertEqual(c["trueBlockersTotal"], 6)
        self.assertEqual(c["technicalBlockersClosed"], 2)
        self.assertEqual(c["technicalBlockersTotal"], 5)
        self.assertEqual(c["formalBindingCount"], 0)

        g = self.pack["governance"]
        for key in (
            "ownerDecisionDelegated",
            "actualFormalClosureExecuted",
            "published",
            "signed",
            "merged",
            "workflowDispatched",
            "repoOperationsExecuted",
            "externalSubmissionExecuted",
        ):
            self.assertFalse(g[key], f"{key} must be False")

    def test_02_technical_5_of_6_exact_status(self):
        t = self.pack["technical5Of6Status"]
        self.assertFalse(t["technical5Of6Reached"])
        self.assertEqual(t["closedCount"], 2)
        self.assertEqual(t["openCount"], 3)
        by_id = {x["id"]: x["status"] for x in t["items"]}
        self.assertEqual(
            by_id,
            {
                "HOLD-DATA-01": "CLOSED_TECHNICAL",
                "HOLD-LIVE-02": "CLOSED_TECHNICAL",
                "HOLD-DATA-02": "HOLD_OPEN",
                "HOLD-IMPL-03": "HOLD_OPEN",
                "HOLD-LIVE-01": "HOLD_OPEN",
            },
        )
        self.assertEqual(t["ownerHold"]["id"], "HOLD-OWN-01")
        self.assertFalse(t["ownerHold"]["actualApproved"])

    def test_03_options_and_recommendation(self):
        opts = self.pack["ownerDecisionOptions"]
        self.assertEqual([o["optionId"] for o in opts], ["A", "B", "C"])
        for o in opts:
            self.assertGreaterEqual(len(o["preconditions"]), 1)
            self.assertGreaterEqual(len(o["impacts"]), 1)
            self.assertGreaterEqual(len(o["risks"]), 1)
            self.assertTrue(o["rollbackPosture"])
        rec = self.pack["recommendation"]
        self.assertEqual(rec["immediateChoice"], "C")
        self.assertEqual(rec["postTechnical5Of6Choice"], "A")
        self.assertEqual(rec["fallbackChoiceIfPartialBlockerRemains"], "B")

    def test_04_owner_decision_form_unfilled(self):
        f = self.pack["ownerDecisionInputForm"]
        self.assertIsNone(f["selectedOption"])
        self.assertFalse(f["approvedByOwner"])
        self.assertIsNone(f["approvedAtJst"])
        for k, v in f["cleanReposApproval"].items():
            self.assertIsNone(v, f"cleanReposApproval.{k} must be null")
        for k, v in f["seoChannelApprovals"].items():
            self.assertIsNone(v, f"seoChannelApprovals.{k} must be null")
        self.assertFalse(f["upstreamOutreachApproval"]["approved"])
        self.assertFalse(f["deletionApproval"]["permitted"])
        self.assertEqual(f["deletionApproval"]["explicitTargets"], [])

    def test_05_post_decision_sequence_complete(self):
        seq = self.pack["postDecisionExecutionSequence"]
        self.assertEqual(len(seq), 7)
        for idx, step in enumerate(seq, 1):
            self.assertTrue(step["stageId"].startswith(f"S{idx}_"))
            self.assertGreaterEqual(len(step["requiredInputs"]), 2)
            self.assertGreaterEqual(len(step["expectedEvidence"]), 1)
            self.assertTrue(step["failureTriageAndRollback"])

    def test_06_no_private_master_leak_and_readme_sync(self):
        raw = PACK_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in ("OWNER_PRIVATE_EVIDENCE_STORE", "bbcb6e440e", "9cad39bc0e"):
            self.assertNotIn(forbidden, raw)
        self.assertIn("0/1 → 1/1", self.readme)
        self.assertIn("オーナー決裁 `0/1`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
