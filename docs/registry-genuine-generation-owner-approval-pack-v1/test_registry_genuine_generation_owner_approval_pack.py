#!/usr/bin/env python3
"""Regression tests for the registry/current.json genuine generation owner approval pack."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "registry-genuine-generation-owner-approval-manifest.json"
ONEPAGER_PATH = DIR / "REGISTRY-GENUINE-GENERATION-OWNER-APPROVAL-ONEPAGER.md"


class RegistryGenuineGenerationOwnerApprovalPackTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_four_steps_in_order_and_unexecuted(self) -> None:
        steps = self.manifest["steps"]
        self.assertEqual([s["order"] for s in steps], [1, 2, 3, 4])
        self.assertEqual([s["id"] for s in steps], ["REG-1", "REG-2", "REG-3", "REG-4"])
        for s in steps:
            self.assertFalse(s["executed"])
        total_min = sum(s["estimatedMinutesMin"] for s in steps)
        total_max = sum(s["estimatedMinutesMax"] for s in steps)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["min"], total_min)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["max"], total_max)
        self.assertIn(f"約{total_min}〜{total_max}分", self.onepager)

    def test_dedup_and_pr_references(self) -> None:
        dedup = self.manifest["priorityDeduplicationCheck"]
        self.assertEqual(dedup["candidate1PhaseBCutover"]["existingPr"], 1574)
        self.assertEqual(dedup["candidate2RegistryGenuineGeneration"]["status"], "SELECTED_NEW")
        for pr_ref in ("#1574", "#1585", "#1628", "#1630"):
            self.assertIn(pr_ref, self.onepager)

    def test_metrics_integrity_and_maintained_zeroes(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["registryGenuineGenerationApprovalPresentationBefore"], 0)
        self.assertEqual(m["registryGenuineGenerationApprovalPresentationAfter"], 1)
        self.assertEqual(m["registryGenuineGenerationExecuted"], 0)
        self.assertEqual(m["phaseBCutoverExecuted"], 0)
        self.assertEqual(m["signedFeedAndRealAssetExecuted"], 0)
        self.assertEqual(m["cliProductionVerificationExecuted"], 0)
        self.assertEqual(m["g1ActualVerification"], 0)
        self.assertEqual(m["cliEvidenceClosedSlots"], 296)


if __name__ == "__main__":
    main()
