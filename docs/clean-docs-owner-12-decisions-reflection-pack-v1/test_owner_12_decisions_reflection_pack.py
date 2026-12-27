#!/usr/bin/env python3
"""Offline mechanical tests for owner 12-placeholder decision reflection pack."""

import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "owner-12-decisions-reflection-manifest.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")


class TestOwner12DecisionsReflectionPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_all_12_placeholders_covered_no_duplicates_or_missing(self):
        items = self.data["placeholders"]
        self.assertEqual(len(items), 12)
        indices = [p["decisionIndex"] for p in items]
        self.assertEqual(indices, list(range(1, 13)))
        tokens = [p["token"] for p in items]
        self.assertEqual(len(set(tokens)), 12)
        self.assertEqual(self.data["directInput"]["before"], "0/12")
        self.assertEqual(self.data["directInput"]["after"], "12/12")
        for p in items:
            self.assertTrue(p["ownerDecision"])
            self.assertTrue(p["injectionTiming"])
            self.assertTrue(p["injectionProcedure"])
            self.assertGreaterEqual(len(p["affectedDocs"]), 2)

    def test_2_classification_integrity_and_null_rules(self):
        items = self.data["placeholders"]
        counts = self.data["classificationCounts"]
        fixed = [p for p in items if p["classification"] == "decided_fixed_value"]
        runtime = [p for p in items if p["classification"] == "cutover_runtime_value"]
        phase_b = [p for p in items if p["classification"] == "phase_b_execution_item"]

        self.assertEqual(len(fixed), counts["decided_fixed_value"])
        self.assertEqual(len(runtime), counts["cutover_runtime_value"])
        self.assertEqual(len(phase_b), counts["phase_b_execution_item"])
        self.assertEqual(len(fixed), 6)
        self.assertEqual(len(runtime), 4)
        self.assertEqual(len(phase_b), 2)

        for p in fixed:
            self.assertIsNotNone(p["fixedValueEn"])
            self.assertIsNotNone(p["fixedValueJa"])
            self.assertIsNone(p["nullReason"])
            self.assertNotIn("@", p["fixedValueEn"], "Personal email must not be published")
            self.assertNotIn("@", p["fixedValueJa"], "Personal email must not be published")

        for p in runtime + phase_b:
            self.assertIsNone(p["fixedValueEn"])
            self.assertIsNone(p["fixedValueJa"])
            self.assertIsNone(p["runtimeValue"])
            self.assertTrue(p["nullReason"], f"{p['token']} must document nullReason")

    def test_3_affected_22_docs_reconciliation_and_ready_projection(self):
        impact = self.data["affected22DocsImpact"]
        bd = impact["breakdown"]
        buckets = [
            bd["readyEligibleImmediatelyByFixedValues_6"],
            bd["blockedWaitingCutoverRuntimeValuesOnly_4"],
            bd["blockedWaitingPhaseBExecutionItemsOnly_4"],
            bd["blockedWaitingCli10OrFeedPlusRuntimeOrPhaseB_8"],
        ]
        all_docs = [d["docId"] for b in buckets for d in b]
        self.assertEqual(len(all_docs), 22)
        self.assertEqual(len(set(all_docs)), 22)

        # Must match union of affectedDocs across the 12 placeholders
        union_from_12 = {doc for p in self.data["placeholders"] for doc in p["affectedDocs"]}
        self.assertEqual(set(all_docs), union_from_12)

        self.assertEqual(len(buckets[0]), 6)
        self.assertEqual(impact["readyEligibleAfterFixedDecisionsCount"], 6)
        self.assertEqual(impact["remainingBlockedCount"], 16)
        self.assertEqual(impact["actualReadyMaintained"], "14/68")
        self.assertEqual(impact["projectedReadyAfterFixedDecisions"], "20/68")
        self.assertEqual(self.data["actual"]["ready"], "14/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")

    def test_4_single_shot_cutover_covers_all_7_required_prs(self):
        stages = self.data["singleShotCutoverMapping"]
        self.assertEqual([s["stage"] for s in stages], [1, 2, 3, 4, 5, 6])
        self.assertEqual(self.data["newGatesAdded"], 0)
        linked = {pr for s in stages for pr in s["linkedPrs"]}
        required_prs = {1415, 1416, 1417, 1418, 1419, 1420, 1433}
        self.assertTrue(required_prs.issubset(linked))

    def test_5_source_refs_valid_shas(self):
        refs = self.data["sourceRefs"]
        for k, v in refs.items():
            if k.endswith("Head"):
                self.assertRegex(v, HEX40, f"{k} must be 40-char SHA")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        for flag in (
            "actualApply",
            "formalInclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "repoCreateRenamePublishDelete",
            "upstreamSend",
            "externalRegistration",
            "newGatesAdded",
        ):
            self.assertFalse(gov[flag], f"governance.{flag} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
