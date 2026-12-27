#!/usr/bin/env python3
"""Offline unit tests for pre-cutover human checklist and null token ledger bundle."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_pre_cutover_human_checklist as verifier  # noqa: E402


class PreCutoverHumanChecklistBundleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_path = HERE / "pre-cutover-human-checklist-and-null-ledger-manifest.json"
        cls.manifest = json.loads(cls.manifest_path.read_text(encoding="utf-8"))

    def test_01_manifest_structure_and_numerators(self) -> None:
        errors = verifier.verify_manifest(self.manifest, HERE)
        self.assertEqual(errors, [])

    def test_02_five_points_coverage_zero_dupes_zero_missing(self) -> None:
        points = self.manifest["points"]
        self.assertEqual(len(points), 5)
        ids = [p["id"] for p in points]
        self.assertEqual(len(set(ids)), 5)
        self.assertEqual(
            ids,
            [
                "LICENSE_NOTICE",
                "SECRETS_HISTORY_INTERNAL_MEMO",
                "ORG_APPEARANCE_AND_SETTING_INHERITANCE",
                "PAGES_ACTIONS_BRANCH_PROTECTION",
                "ROLLBACK_PROCEDURE",
            ],
        )

    def test_03_all_18_doc_tokens_and_5_admin_items_strictly_null(self) -> None:
        doc_tokens = self.manifest["nullTokensLedger"]["documentNullTokens18"]["tokens"]
        self.assertEqual(len(doc_tokens), 18)
        for tok, entry in doc_tokens.items():
            self.assertIsNone(entry["value"], msg=f"{tok} must be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")
        admin_items = self.manifest["nullTokensLedger"]["adminPreflightNullObservations5"]["items"]
        self.assertEqual(len(admin_items), 5)
        for name, entry in admin_items.items():
            self.assertIsNone(entry["value"], msg=f"{name} must be None")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")

    def test_04_negative_fabricated_ga_id_or_date_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["nullTokensLedger"]["documentNullTokens18"]["tokens"]["{{GA_ID}}"]["value"] = "G-TEST123456"
        mutated["nullTokensLedger"]["documentNullTokens18"]["tokens"]["{{RELEASE_DATE}}"]["value"] = "2026-12-28"
        errors = verifier.verify_manifest(mutated, HERE)
        joined = "\n".join(errors)
        self.assertIn("{{GA_ID}}", joined)
        self.assertIn("{{RELEASE_DATE}}", joined)

    def test_05_negative_governance_and_reimplementation_detected(self) -> None:
        mutated = copy.deepcopy(self.manifest)
        mutated["governance"]["mechanicalChecksReimplemented"] = True
        mutated["governance"]["actualPreCutoverInspectionExecuted"] = True
        errors = verifier.verify_manifest(mutated, HERE)
        joined = "\n".join(errors)
        self.assertIn("mechanicalChecksReimplemented", joined)
        self.assertIn("actualPreCutoverInspectionExecuted", joined)

    def test_06_existing_6_mechanical_prs_referenced_without_reimplementation(self) -> None:
        prs = [r["pr"] for r in self.manifest["existingMechanicalReferencesNotDuplicated"]]
        self.assertEqual(prs, [1444, 1459, 1464, 1469, 1472, 1477])
        self.assertFalse(self.manifest["governance"]["mechanicalChecksReimplemented"])


if __name__ == "__main__":
    unittest.main()
