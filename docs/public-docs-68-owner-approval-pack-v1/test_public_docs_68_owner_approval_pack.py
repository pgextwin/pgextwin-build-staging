#!/usr/bin/env python3
"""Regression tests for the public docs 68 / 84 placements owner approval pack."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "public-docs-68-owner-approval-manifest.json"
ONEPAGER_PATH = DIR / "PUBLIC-DOCS-68-OWNER-APPROVAL-ONEPAGER.md"


class PublicDocs68OwnerApprovalPackTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_doc_and_placement_arithmetic(self) -> None:
        b = self.manifest["docBreakdown"]
        self.assertEqual(b["candidateAppliedDocs"] + b["waveADocs"] + b["waveBDocs"], 68)
        self.assertEqual(b["candidateAppliedPlacements"] + b["waveAPlacements"] + b["waveBPlacements"], 84)
        self.assertEqual(b["totalDocs"], 68)
        self.assertEqual(b["totalPlacements"], 84)

    def test_three_phases_unexecuted_and_time_sum(self) -> None:
        phases = self.manifest["phases"]
        self.assertEqual([p["order"] for p in phases], [1, 2, 3])
        for p in phases:
            self.assertFalse(p["executed"])
        total_min = sum(p["estimatedMinutesMin"] for p in phases)
        total_max = sum(p["estimatedMinutesMax"] for p in phases)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["min"], total_min)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["max"], total_max)
        self.assertIn(f"約{total_min}〜{total_max}分", self.onepager)

    def test_metrics_and_references_integrity(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["publicDocs68ApprovalPresentationBefore"], 0)
        self.assertEqual(m["publicDocs68ApprovalPresentationAfter"], 1)
        self.assertEqual(m["publicDocsCandidateApplied"], 60)
        self.assertEqual(m["publicDocsPlacementsApplied"], 74)
        self.assertEqual(m["publicDocsCleanMainApplied"], 0)
        self.assertEqual(m["g1ActualVerification"], 0)
        self.assertEqual(m["phaseBCutoverExecuted"], 0)
        self.assertEqual(m["notIncludedLiveDisplayed"], 8)
        self.assertEqual(m["upstreamOutreachSent"], 0)
        for token in ("#1614", "#1619", "#1574", "#1422", "#1627", "#1629", "#1630"):
            self.assertIn(token, self.onepager)


if __name__ == "__main__":
    main()
