#!/usr/bin/env python3
"""Offline unit test suite for G1 exact target final presentation latest direct-input bundle."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "g1-exact-target-final-presentation-latest-manifest.json"
DOC_PATH = PACK_DIR / "G1-OWNER-FINAL-CONFIRMATION-PRESENTATION-LATEST.md"


class TestG1ExactTargetFinalPresentationLatest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.doc_text = DOC_PATH.read_text(encoding="utf-8")

    def test_01_numerators_no_inflation(self) -> None:
        m = self.manifest
        self.assertEqual(m["schema"], "pgextwin.g1_exact_target_final_presentation_latest_direct_input.v1")
        num = m["numerator"]
        self.assertEqual(num["g1PresentationDirectInput"], {"before": 0, "after": 1, "denominator": 1})
        self.assertEqual(num["g1OwnerFinalConfirmation"], {"actual": 0, "denominator": 1, "inflated": False})
        self.assertEqual(num["noticeFormalClosure"], {"actual": 83, "denominator": 83, "pending": 0})
        self.assertEqual(num["formalCombinationProduction"], {"actual": 296, "denominator": 296})
        self.assertEqual(num["publicDocsRevisedDraftIntegration"]["actual"], 68)
        self.assertEqual(num["publicDocsRevisedDraftIntegration"]["slots"], 84)
        self.assertEqual(num["publicDocsReady14CandidatePatchDirectInput"]["actual"], 14)
        self.assertEqual(num["publicDocsReady14CandidatePatchDirectInput"]["slots"], 16)
        self.assertEqual(num["publicDocsCleanProductionApplied"], {"actual": 0, "denominator": 68, "inflated": False})
        self.assertEqual(num["nonIncludedCandidateReflectionDirectInput"]["actual"], 21)
        self.assertEqual(num["nonIncludedEnJaDisplayVerificationDirectInput"]["actual"], 1)
        self.assertEqual(num["nonIncludedLiveDisplayed"]["actual"], 8)
        self.assertEqual(num["nonIncludedLivePageSwitched"]["actual"], 0)
        self.assertEqual(num["phaseBCleanCutover"], {"prepared": 2, "actual": 0, "denominator": 2})

    def test_02_remaining_10_items_sequence(self) -> None:
        items = self.manifest["remaining10ItemsOrder2109Jst"]
        self.assertEqual(len(items), 10)
        self.assertEqual([it["order"] for it in items], list(range(1, 11)))
        self.assertEqual(len({it["id"] for it in items}), 10)

    def test_03_phase_b_exact_targets_and_archive_27(self) -> None:
        pb = self.manifest["phaseBExactTargets"]
        self.assertEqual(pb["buildLine"]["old"]["id"], 1405931353)
        self.assertEqual(pb["buildLine"]["clean"]["id"], 1512723678)
        self.assertEqual(pb["catalogLine"]["old"]["id"], 1405939279)
        self.assertEqual(pb["catalogLine"]["clean"]["id"], 1512723737)
        self.assertEqual(pb["archive27Handling"]["count"], 27)
        self.assertEqual(
            pb["archive27Handling"]["disposition"],
            "EXCLUDED_FROM_PHASE_B_RENAME_VISIBILITY_AND_DELETION",
        )

    def test_04_placeholder_12_decisions_and_18_null_tokens(self) -> None:
        p12 = self.manifest["placeholder12DecisionsReflection"]
        self.assertTrue(p12["all12RecommendedAdopted"])
        self.assertEqual(len(p12["decisions"]), 12)
        self.assertEqual(p12["sourcePR"], 1437)

        nt = self.manifest["unfinishedNullTokens18Breakdown"]
        self.assertEqual(nt["totalNullTokens"], 18)
        self.assertTrue(nt["allValuesRemainNull"])
        self.assertEqual(len(nt["byConditionGroup"]["cli_1_0_release"]), 7)
        self.assertEqual(len(nt["byConditionGroup"]["signed_feed_v1"]), 2)
        total = sum(len(v) for v in nt["byConditionGroup"].values())
        self.assertEqual(total, 18)

    def test_05_pre_cutover_observations_and_owner_options(self) -> None:
        obs = self.manifest["preCutoverObservationSnapshot"]
        self.assertFalse(obs["pr1464AllFivePointsPassed"])
        self.assertEqual(obs["pr1469Build532Blob"]["classifiedAndOtherCoverage"], 532)
        self.assertEqual(obs["pr1469Build532Blob"]["eligibleTextPaths"], 453)
        self.assertEqual(obs["pr1469Build532Blob"]["notExaminedCount"], 79)
        self.assertFalse(obs["pr1469Build532Blob"]["actualSecretAbsenceProven"])

        opts = self.manifest["ownerDecisionOptionsNumbered"]
        self.assertEqual(len(opts), 5)
        self.assertEqual([o["number"] for o in opts], [1, 2, 3, 4, 5])
        self.assertGreaterEqual(len(self.manifest["rollbackConditions"]), 5)
        self.assertGreaterEqual(len(self.manifest["preG1Prohibitions"]), 5)

    def test_06_governance_non_overlap_and_markdown_consistency(self) -> None:
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, f"Governance flag {k} must be False")
        excluded = self.manifest["nonOverlapWithDotLane"]["excludedDotPRs"]
        for dot_pr in (1458, 1459, 1461, 1463, 1464, 1465, 1467, 1471, 1472, 1473):
            self.assertIn(dot_pr, excluded)
        for must_have in ("83/83", "296/296", "#1462", "#1466", "#1468", "#1470", "#1474", "#1464", "#1469", "1512723678", "1512723737"):
            self.assertIn(must_have, self.doc_text)


if __name__ == "__main__":
    unittest.main()
