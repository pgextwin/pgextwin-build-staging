#!/usr/bin/env python3
"""Offline unit tests for Phase B pre-execution runbook final direct-input bundle."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_phase_b_pre_execution_runbook as verifier  # noqa: E402


class PhaseBPreExecutionRunbookFinalBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "phase-b-pre-execution-runbook-final-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_manifest_structure_and_numerators(self) -> None:
        errors = verifier.verify_manifest(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_02_build_and_catalog_lines_zero_dupes_zero_missing(self) -> None:
        lines = self.manifest["lines"]
        self.assertEqual([ln["id"] for ln in lines], ["BUILD_LINE", "CATALOG_LINE"])
        self.assertEqual(len(lines[0]["cutoverOrderSteps"]), 7)
        self.assertEqual(len(lines[0]["rollbackSteps"]), 5)
        self.assertEqual(len(lines[1]["cutoverOrderSteps"]), 8)
        self.assertEqual(len(lines[1]["rollbackSteps"]), 6)

    def test_03_references_1417_1495_1497_without_new_gate_or_denominator(self) -> None:
        src = self.manifest["sourceReferencesAndDeltaFrom1417"]
        self.assertEqual(src["basePhaseBDirectInputPR"]["pr"], 1417)
        self.assertEqual(src["preCutoverChecklistPR"]["pr"], 1495)
        self.assertEqual(src["g1FinalUpdatePR"]["pr"], 1497)
        self.assertTrue(self.manifest["noNewFormalGateOrDenominatorAdded"])

    def test_04_all_18_doc_tokens_and_5_admin_items_strictly_null(self) -> None:
        ntp = self.manifest["nullTokensPreservation"]
        self.assertEqual(len(ntp["documentNullTokens18"]), 18)
        for tok, entry in ntp["documentNullTokens18"].items():
            self.assertIsNone(entry["value"], msg=f"{tok} must be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")
        self.assertEqual(len(ntp["adminPreflightNullObservations5"]), 5)
        for name, entry in ntp["adminPreflightNullObservations5"].items():
            self.assertIsNone(entry["value"], msg=f"{name} must be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")

    def test_05_negative_fabricated_value_and_live_cutover_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["nullTokensPreservation"]["documentNullTokens18"]["{{DISCUSSIONS_URL}}"]["value"] = "https://example.com"
        mutated["governance"]["liveCutoverExecuted"] = True
        errors = verifier.verify_manifest(mutated, HERE)
        joined = "\n".join(errors)
        self.assertIn("{{DISCUSSIONS_URL}}", joined)
        self.assertIn("liveCutoverExecuted", joined)

    def test_06_no_placeholder12_requestion_and_dot_non_overlap(self) -> None:
        self.assertTrue(self.manifest["placeholder12AlreadyDecidedNoRequestion"]["reQuestioningForbidden"])
        self.assertFalse(self.manifest["nonOverlapWithDotLane"]["dotLaneCliWorkDuplicated"])
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, msg=f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main()
