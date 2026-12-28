#!/usr/bin/env python3
"""Regression tests for the CLI production 6-item owner approval presentation pack."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "cli-production-6-owner-approval-manifest.json"
ONEPAGER_PATH = DIR / "CLI-PRODUCTION-6-OWNER-APPROVAL-ONEPAGER.md"


class CliProduction6OwnerApprovalPackTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_six_checks_in_order_and_unexecuted(self) -> None:
        checks = self.manifest["checks"]
        self.assertEqual([c["order"] for c in checks], [1, 2, 3, 4, 5, 6])
        self.assertEqual([c["id"] for c in checks], [f"CLI-{i}" for i in range(1, 7)])
        for c in checks:
            self.assertFalse(c["executed"])
            self.assertIn(c["id"], self.onepager)
        total_min = sum(c["estimatedMinutesMin"] for c in checks)
        total_max = sum(c["estimatedMinutesMax"] for c in checks)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["min"], total_min)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["max"], total_max)
        self.assertIn(f"約{total_min}〜{total_max}分", self.onepager)

    def test_dedup_and_pr_references(self) -> None:
        dedup = self.manifest["priorityDeduplicationCheck"]
        self.assertEqual(dedup["candidate1SignedFeedAndRealAsset"]["existingPr"], 1633)
        self.assertEqual(dedup["candidate2CliProduction6"]["status"], "SELECTED_NEW")
        for token in ("#1633", "#1582", "#1588", "#1592", "#1627", "#1629", "#1630", "52199960358", "52199992931"):
            self.assertIn(token, self.onepager)

    def test_metrics_integrity_and_maintained_zeroes(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["cliProduction6ApprovalPresentationBefore"], 0)
        self.assertEqual(m["cliProduction6ApprovalPresentationAfter"], 1)
        self.assertEqual(m["cliProductionVerificationExecuted"], 0)
        self.assertEqual(m["signedFeedAndRealAssetExecuted"], 0)
        self.assertEqual(m["registryGenuineGenerationExecuted"], 0)
        self.assertEqual(m["phaseBCutoverExecuted"], 0)
        self.assertEqual(m["g1ActualVerification"], 0)


if __name__ == "__main__":
    main()
