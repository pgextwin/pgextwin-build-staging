#!/usr/bin/env python3
"""Offline unit tests for G1 exact target final-update presentation direct-input bundle."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_g1_final_update_presentation as verifier  # noqa: E402


class G1FinalUpdatePresentationBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "g1-exact-target-final-presentation-final-update-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_manifest_structure_and_numerators(self) -> None:
        errors = verifier.verify_manifest(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_02_remaining_10_items_zero_dupes_zero_missing(self) -> None:
        items = self.manifest["remaining10ItemsOrder"]
        self.assertEqual(len(items), 10)
        self.assertEqual([i["order"] for i in items], list(range(1, 11)))
        self.assertEqual(len({i["id"] for i in items}), 10)

    def test_03_post_1476_direct_input_prs_integrated(self) -> None:
        prs = {d["pr"] for d in self.manifest["deltaFromPriorG1Presentations"]["newCompletedDirectInputsIntegratedSince1476"]}
        self.assertTrue({1493, 1494, 1495, 1496}.issubset(prs))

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

    def test_05_negative_fabricated_value_and_g1_executed_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["nullTokensPreservation"]["documentNullTokens18"]["{{CLI_VERSION}}"]["value"] = "1.0.0"
        mutated["governance"]["g1OwnerConfirmationExecuted"] = True
        errors = verifier.verify_manifest(mutated, HERE)
        joined = "\n".join(errors)
        self.assertIn("{{CLI_VERSION}}", joined)
        self.assertIn("g1OwnerConfirmationExecuted", joined)

    def test_06_no_placeholder12_requestion_and_all_prohibitions_false(self) -> None:
        self.assertTrue(self.manifest["placeholder12AlreadyDecidedNoRequestion"]["reQuestioningForbidden"])
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, msg=f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main()
